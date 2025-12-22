import httpx
from app.core.config import settings


THREAD_ENDPOINT = settings.THREAD_ENDPOINT
TOKEN_ENDPOINT = settings.TOKEN_ENDPOINT
WXO_API_KEY = settings.WXO_API_KEY
WATSONX_URL = settings.WATSONX_URL
WATSONX_API_KEY = settings.WATSONX_API_KEY
WATSONX_PROJECT_ID = settings.WATSONX_PROJECT_ID


async def get_token():
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            TOKEN_ENDPOINT,
            data={
                "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                "apikey": WXO_API_KEY
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json"
            }
        )
        response.raise_for_status()
        return response.json()["access_token"]


async def get_or_create_thread(query: str, token: str, thread_id: str | None = None):
    if thread_id:
        return thread_id
    headers = {"Authorization": f"Bearer {token}"}
    body = {
        "message": {
            "role": "user",
            "content": query
        },
        "stream": True
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(THREAD_ENDPOINT, headers=headers, json=body)
        response.raise_for_status()
        return response.json()["thread_id"]
