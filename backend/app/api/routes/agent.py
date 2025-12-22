import os
import time
import json
import httpx
import asyncio
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.utils.rally_coach_utils import get_token, get_or_create_thread
from app.models import ChatRequest
from app.core.config import settings
THREAD_ENDPOINT = settings.THREAD_ENDPOINT
TOKEN_ENDPOINT = settings.TOKEN_ENDPOINT
WXO_API_KEY = settings.WXO_API_KEY


router = APIRouter()


# Response streaming Endpoint
@router.post("/chat", response_class=StreamingResponse,
            openapi_extra={
                "responses": {
                    "200": {
                        "description": "Successful Response",
                        "content": {
                            "text/event-stream": {}
                        }
					}
				}
          })
async def chat_with_agent(payload: ChatRequest):
    query = payload.query
    agent_id = payload.agent_id
    thread_id = payload.thread_id

    try:
        token = await get_token()
        thread_id = await get_or_create_thread(query, token, thread_id)
        print("Thread ID", thread_id)

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        body = {
            "message": {
                "role": "user",
                "content": query
            },
            "agent_id": agent_id,
            "thread_id": thread_id
        }

        params = {
            "stream": "true",
            "stream_timeout": "120000",
            "multiple_content": "true"
        }

        async def stream_response():
            async with httpx.AsyncClient(timeout=None) as client:
                async with client.stream("POST", THREAD_ENDPOINT, headers=headers, params=params, json=body) as response:
                    if response.status_code != 200:
                        error_text = await response.aread()
                        raise HTTPException(status_code=response.status_code, detail=error_text.decode())

                    async for chunk in response.aiter_text():
                        chunk = chunk.strip()
                        if not chunk:
                            continue
                        try:
                            event = json.loads(chunk)
                            if event["event"] == "message.delta":
                                contents = event["data"]["delta"].get("content", [])
                                for part in contents:
                                    if part.get("response_type") == "text":
                                        response_json = {
                                            "error_message": False,
                                            "response": part["text"],
                                            "thread_id": thread_id
                                        }
                                        yield f"data: {json.dumps(response_json)}\n\n"
                        except json.JSONDecodeError:
                            continue

        return StreamingResponse(stream_response(), media_type="text/event-stream")

    except httpx.HTTPStatusError as http_err:
        raise HTTPException(status_code=http_err.response.status_code, detail=f"HTTP error: {http_err}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")