# Import required libraries
import os
import yaml
import time
import uuid
import json
import queue
import threading
import asyncio
import uvicorn
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from fastapi import FastAPI, Request, Response, Header, Body, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, RedirectResponse

from models import ChatRequest 
from tools import CurrentDateTool, TavilyTool, MilvusTool

from crewai import LLM
from crewai_tools import ScrapeWebsiteTool, WebsiteSearchTool
from crewai.tools import tool, BaseTool
from crewai import Agent, Task, Crew, Process 
from crewai.events import (
    CrewKickoffStartedEvent,
    CrewKickoffCompletedEvent,
    AgentExecutionStartedEvent,
    AgentExecutionCompletedEvent,
    ToolUsageStartedEvent,
    ToolUsageFinishedEvent
)
from crewai.utilities.events.base_event_listener import BaseEventListener
from dotenv import load_dotenv
load_dotenv()


# Create watsonx LLM
WATSONX_URL = os.environ["WATSONX_URL"] = os.getenv("WATSONX_URL")  
WATSONX_API_KEY = WATSONX_APIKEY = os.environ["WATSONX_APIKEY"] = os.environ["WATSONX_API_KEY"] = os.getenv("WATSONX_API_KEY") 
WATSONX_PROJECT_ID = os.environ["WATSONX_PROJECT_ID"] = os.getenv("WATSONX_PROJECT_ID")
WATSONX_MODEL_ID = os.environ["WATSONX_MODEL_ID"] = os.getenv("WATSONX_MODEL_ID", "watsonx/meta-llama/llama-4-maverick-17b-128e-instruct-fp8")   
llm = LLM(
    model = WATSONX_MODEL_ID,
    base_url = WATSONX_URL,
    project_id = WATSONX_PROJECT_ID,
	api_key = WATSONX_API_KEY,
    max_tokens = 16000,
    temperature = 0.1
)


# Load milvus creds
MILVUS_COLLECTION_NAME = os.getenv("MILVUS_COLLECTION_NAME", "wrc_az_collection")
milvus_connection_args = {
        "host": os.getenv("MILVUS_HOST"),
        "port": int(os.getenv("MILVUS_PORT", 32728)),
        "secure": True,
        "user": os.getenv("MILVUS_USER", "ibmlhapikey"),
        "password": os.getenv("MILVUS_PASSWORD")
    }


# Load agents and tasks
files = {
    'agents': 'config/agents.yaml',
    'tasks': 'config/tasks.yaml'
}
configs = {}
for config_type, file_path in files.items():
    with open(file_path, 'r') as file:
        configs[config_type] = yaml.safe_load(file)
agents_config = configs['agents']
tasks_config = configs['tasks']


# Create tools
web_scrape_tool = ScrapeWebsiteTool()
current_date_tool = CurrentDateTool()
tavily_search_tool = TavilyTool()
milvus_search_tool = MilvusTool(
    milvus_collection_name=MILVUS_COLLECTION_NAME,
    milvus_connection_args=milvus_connection_args,
    watsonx_url=WATSONX_URL,
    watsonx_apikey=WATSONX_API_KEY,
    watsonx_projectId=WATSONX_PROJECT_ID
)


# Helper function to create a new agent instance per request
def create_rally_agent():
    """Create a new agent instance to avoid shared state between concurrent requests"""
    return Agent(
        config = agents_config['rally_expert_agent'],
        tools = [current_date_tool, milvus_search_tool, tavily_search_tool, web_scrape_tool],
        verbose = True,
        llm = llm,
        allow_delegation = False
    )


# Create a function to process requests with CrewAI
def process_with_crew(query):
    # Create a new agent instance for this request to avoid concurrency issues
    rally_coach_agent = create_rally_agent()
    
    # Create tasks
    rally_question_task = Task(
        config = tasks_config['rally_question_task'],
        agent = rally_coach_agent
    )
    
    # Create the crew
    crew = Crew(
        agents=[rally_coach_agent],
        tasks=[rally_question_task],
        process=Process.sequential,
        verbose = True
    )
    
    # Run the crew
    result = crew.kickoff(
        inputs = {"query": query}
    )
    return result


# Initialize FastAPI app
app = FastAPI(
    title = "CrewAI Agent Connect",
    description = "CrewAI Agent Connect Implementation for Rally Coach Agent",
    version = "0.1.0",
    docs_url="/docs",
)
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Main Route
@app.get("/", include_in_schema=False)
def root_redirect():
    return RedirectResponse(url="/docs")


# Agent discovery endpoint
@app.get("/v1/agents")
async def discover_agents():
    return {
        "agents": [
            {
                "name": "Rally Coach Agent",
                "description": "An expert WRC rally coach that answers questions about rallies, drivers, events, and standings using official WRC sources.",
                "provider": {
                    "organization": "WRC Insights",
                    "url": "https://www.motorsport.com/wrc/"
                },
                "version": "1.0.0",
                "documentation_url": "https://docs.example.com/rally-coach-agent",
                "capabilities": {
                    "streaming": True
                }
            }
        ]
    }


# Chat completion endpoint
@app.post("/v1/chat")
async def chat_completion(request: ChatRequest, x_thread_id: str = Header(None)):
    thread_id = x_thread_id or str(uuid.uuid4())
    
    # Extract the user query from the messages
    user_messages = [msg for msg in request.messages if msg["role"] == "user"]
    if not user_messages:
        return {"error": "No user message found"}
    
    query = user_messages[-1]["content"]
    print("Query", query)

    # chat_history = request.messages[:-1]
    # print("History", chat_history)

    chat_history = []
    for msg in request.messages:
        if msg.get("role") in ["user", "assistant"]:
            if not any(
                key in msg.get("content", "").lower()
                for key in ["using tools", "tool_calls", "function"]
            ):
                chat_history.append({
                    "role": msg["role"],
                    "content": msg["content"].strip()
                })
    if chat_history and chat_history[-1]["role"] == "user" and chat_history[-1]["content"] == query:
        chat_history.pop()
    print("History", chat_history)
    
    # Handle streaming
    if request.stream:
        return StreamingResponse(
            stream_crew_response(query, chat_history, thread_id),
            media_type="text/event-stream"
        )
    else:
        # Process with CrewAI
        result = process_with_crew(query)
        
        # Format the response
        response = {
            "id": f"chatcmpl-{uuid.uuid4()}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": result
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0
            }
        }
        
        return response


# Create a custom event listener for streaming CrewAI events
class CrewAIStreamingListener(BaseEventListener):
    def __init__(self, thread_id):
        super().__init__()
        self.thread_id = thread_id
        # Use a thread-safe queue for communication between threads
        self.thread_queue = queue.Queue()
        # Track events to prevent duplicates
        self.processed_events = set()
        # Track the crew instance ID to filter events
        self.crew_id = None
        # Track agent IDs belonging to this crew
        self.agent_ids = set()
        print(f"CrewAIStreamingListener initialized with thread_id: {thread_id}")
    
    def set_crew_context(self, crew, agents):
        """Set the crew and agent context to filter events"""
        self.crew_id = id(crew)
        self.agent_ids = {id(agent) for agent in agents}
        print(f"Crew context set - crew_id: {self.crew_id}, agent_ids: {self.agent_ids}")
        
    def setup_listeners(self, crewai_event_bus):
        print("Setting up event listeners")
        
        @crewai_event_bus.on(CrewKickoffStartedEvent)
        def on_crew_kickoff_started(source, event):
            # Filter: Only process events from our crew instance
            if self.crew_id is not None and id(source) != self.crew_id:
                return
            
            # Generate a unique event ID
            event_id = f"kickoff-{id(event)}-{self.thread_id}"
            
            # Check if we've already processed this event
            if event_id in self.processed_events:
                print(f"[{self.thread_id}] Skipping duplicate event: {event_id}")
                return
                
            # Mark this event as processed
            self.processed_events.add(event_id)
            
            print(f"[{self.thread_id}] Event: CrewKickoffStartedEvent {event_id}")
            thinking_step = {
                "id": f"step-{uuid.uuid4()}",
                "object": "thread.run.step.delta",
                "thread_id": self.thread_id,
                "model": "crewai-team",
                "created": int(time.time()),
                "choices": [
                    {
                        "delta": {
                            "role": "assistant",
                            "step_details": {
                                "type": "thinking",
                                "content": f"Assembling a team of agents to work on your request..."
                            }
                        }
                    }
                ]
            }
            # Use thread-safe queue.put() instead of asyncio.Queue
            print(f"[{self.thread_id}] Putting CrewKickoffStartedEvent {event_id} in queue")
            self.thread_queue.put((f"event: thread.run.step.delta\n", f"data: {json.dumps(thinking_step)}\n\n"))
        
        @crewai_event_bus.on(AgentExecutionStartedEvent)
        def on_agent_execution_started(source, event):
            # Filter: Only process events from our agents
            if self.agent_ids and id(event.agent) not in self.agent_ids:
                return
            
            # Generate a unique event ID
            event_id = f"agent-start-{id(event)}-{self.thread_id}"
            
            # Check if we've already processed this event
            if event_id in self.processed_events:
                print(f"[{self.thread_id}] Skipping duplicate event: {event_id}")
                return
                
            # Mark this event as processed
            self.processed_events.add(event_id)
            
            print(f"[{self.thread_id}] Event: AgentExecutionStartedEvent {event_id}")
            agent_step = {
                "id": f"step-{uuid.uuid4()}",
                "object": "thread.run.step.delta",
                "thread_id": self.thread_id,
                "model": "crewai-team",
                "created": int(time.time()),
                "choices": [
                    {
                        "delta": {
                            "role": "assistant",
                            "step_details": {
                                "type": "thinking",
                                "content": f"{event.agent.role} is working on: {event.task.description}"
                            }
                        }
                    }
                ]
            }
            self.thread_queue.put((f"event: thread.run.step.delta\n", f"data: {json.dumps(agent_step)}\n\n"))
        
        @crewai_event_bus.on(ToolUsageStartedEvent)
        def on_tool_usage_started(source, event):
            # Filter: Only process events from our agents
            if self.agent_ids and hasattr(event, 'agent') and id(event.agent) not in self.agent_ids:
                return
            
            # Generate a unique event ID
            event_id = f"tool-start-{id(event)}-{self.thread_id}"
            
            # Check if we've already processed this event
            if event_id in self.processed_events:
                print(f"[{self.thread_id}] Skipping duplicate event: {event_id}")
                return
                
            # Mark this event as processed
            self.processed_events.add(event_id)
            
            print(f"[{self.thread_id}] Event: ToolUsageStartedEvent {event_id}")
            tool_step = {
                "id": f"step-{uuid.uuid4()}",
                "object": "thread.run.step.delta",
                "thread_id": self.thread_id,
                "model": "crewai-team",
                "created": int(time.time()),
                "choices": [
                    {
                        "delta": {
                            "role": "assistant",
                            "step_details": {
                                "type": "tool_calls",
                                "tool_calls": [
                                    {
                                        "id": f"call-{uuid.uuid4()}",
                                        "name": event.tool_name,
                                        "args": event.tool_input
                                    }
                                ]
                            }
                        }
                    }
                ]
            }
            self.thread_queue.put((f"event: thread.run.step.delta\n", f"data: {json.dumps(tool_step)}\n\n"))
        
        @crewai_event_bus.on(ToolUsageFinishedEvent)
        def on_tool_usage_finished(source, event):
            # Filter: Only process events from our agents
            if self.agent_ids and hasattr(event, 'agent') and id(event.agent) not in self.agent_ids:
                return
            
            # Generate a unique event ID
            event_id = f"tool-finish-{id(event)}-{self.thread_id}"
            
            # Check if we've already processed this event
            if event_id in self.processed_events:
                print(f"[{self.thread_id}] Skipping duplicate event: {event_id}")
                return
                
            # Mark this event as processed
            self.processed_events.add(event_id)
            
            print(f"[{self.thread_id}] Event: ToolUsageFinishedEvent {event_id}")
            tool_response_step = {
                "id": f"step-{uuid.uuid4()}",
                "object": "thread.run.step.delta",
                "thread_id": self.thread_id,
                "model": "crewai-team",
                "created": int(time.time()),
                "choices": [
                    {
                        "delta": {
                            "role": "assistant",
                            "step_details": {
                                "type": "tool_response",
                                "content": str(event.output),
                                "name": event.tool_name,
                                "tool_call_id": f"call-{uuid.uuid4()}"
                            }
                        }
                    }
                ]
            }
            self.thread_queue.put((f"event: thread.run.step.delta\n", f"data: {json.dumps(tool_response_step)}\n\n"))
        
        @crewai_event_bus.on(AgentExecutionCompletedEvent)
        def on_agent_execution_completed(source, event):
            # Filter: Only process events from our agents
            if self.agent_ids and id(event.agent) not in self.agent_ids:
                return
            
            # Generate a unique event ID
            event_id = f"agent-complete-{id(event)}-{self.thread_id}"
            
            # Check if we've already processed this event
            if event_id in self.processed_events:
                print(f"[{self.thread_id}] Skipping duplicate event: {event_id}")
                return
                
            # Mark this event as processed
            self.processed_events.add(event_id)
            
            print(f"[{self.thread_id}] Event: AgentExecutionCompletedEvent {event_id}")
            # Stream the agent's output as a message
            message_chunks = split_into_chunks(event.output)
            
            for i, chunk in enumerate(message_chunks):
                message_delta = {
                    "id": f"msg-{uuid.uuid4()}",
                    "object": "thread.message.delta",
                    "thread_id": self.thread_id,
                    "model": "crewai-team",
                    "created": int(time.time()),
                    "choices": [
                        {
                            "delta": {
                                "role": "assistant",
                                "content": chunk
                            }
                        }
                    ]
                }
                self.thread_queue.put((f"event: thread.message.delta\n", f"data: {json.dumps(message_delta)}\n\n"))
        
        @crewai_event_bus.on(CrewKickoffCompletedEvent)
        def on_crew_kickoff_completed(source, event):
            # Filter: Only process events from our crew instance
            if self.crew_id is not None and id(source) != self.crew_id:
                return
            
            # Generate a unique event ID
            event_id = f"kickoff-complete-{id(event)}-{self.thread_id}"
            
            # Check if we've already processed this event
            if event_id in self.processed_events:
                print(f"[{self.thread_id}] Skipping duplicate event: {event_id}")
                return
                
            # Mark this event as processed
            self.processed_events.add(event_id)
            
            print(f"[{self.thread_id}] Event: CrewKickoffCompletedEvent {event_id}")
            # Signal that the streaming is complete
            self.thread_queue.put(None)

# Stream response function for CrewAI
async def stream_crew_response(query, chat_history, thread_id):
    # Create the event listener
    listener = CrewAIStreamingListener(thread_id)
    
    # Start the crew execution in a separate thread
    thread = threading.Thread(
        target=process_with_crew_thread,
        args=(query, chat_history, listener)
    )
    thread.daemon = True
    thread.start()
    
    # Create an asyncio queue for the FastAPI streaming response
    async_queue = asyncio.Queue()
    
    # Start a background task to transfer items from thread queue to async queue
    asyncio.create_task(transfer_queue_items(listener.thread_queue, async_queue))
    
    # Stream events from the async queue
    while True:
        event_data = await async_queue.get()
        if event_data is None:
            break
        
        event_type, event_content = event_data
        yield event_type
        yield event_content

# Function to transfer items from thread queue to async queue
async def transfer_queue_items(thread_queue, async_queue):
    print("Starting queue transfer task")
    while True:
        try:
            # Use blocking get with timeout to be more responsive
            # but not consume too much CPU
            item = thread_queue.get(block=True, timeout=0.1)
            # Only log the first 100 chars to avoid verbose output
            item_preview = str(item)[:100] if item is not None else None
            print(f"Received item from thread queue: {item_preview}...")
            
            # If we got None, it means we're done
            if item is None:
                print("Received None, signaling end of streaming")
                await async_queue.put(None)
                break
                
            # Otherwise, put the item in the async queue
            await async_queue.put(item)
            print(f"Put item in async queue")
            
        except queue.Empty:
            # If timeout occurs, just continue the loop
            await asyncio.sleep(0.01)  # Short sleep to prevent CPU spinning

# Function to run CrewAI in a separate thread
def process_with_crew_thread(query, chat_history, listener):
    try:
        print(f"Starting CrewAI execution in thread for thread_id: {listener.thread_id}")
        
        # Import the event bus to register the listener
        from crewai.events import crewai_event_bus
        
        # Register the listener with the event bus
        print(f"Registering event listener for thread_id: {listener.thread_id}")
        listener.setup_listeners(crewai_event_bus)
        print(f"Event listener registered for thread_id: {listener.thread_id}")
        
        # Create a new agent instance for this request to avoid concurrency issues
        print(f"Creating new agent instance for thread_id: {listener.thread_id}")
        rally_coach_agent = create_rally_agent()
        
        # Create tasks
        print(f"Creating tasks for thread_id: {listener.thread_id}")
        rally_question_task = Task(
            config = tasks_config['rally_question_task'],
            agent = rally_coach_agent
        )
        
        # Create the crew
        print(f"Creating crew for thread_id: {listener.thread_id}")
        crew = Crew(
            agents=[rally_coach_agent],
            tasks=[rally_question_task],
            process=Process.sequential,
            verbose = True
        )
        
        # Set the crew context in the listener to filter events
        print(f"Setting crew context for thread_id: {listener.thread_id}")
        listener.set_crew_context(crew, [rally_coach_agent])
        
        # Run the crew directly in this thread
        print(f"Starting crew.kickoff() for thread_id: {listener.thread_id}")
        result = crew.kickoff(
            inputs = {
                "query": query,
                "chat_history": chat_history
            }
        )
        print(f"Crew execution completed for thread_id: {listener.thread_id}")  
        return result
    
    except Exception as e:
        # In case of error, put a None in the queue to signal the end of streaming
        print(f"Error in crew execution for thread_id {listener.thread_id}: {str(e)}")
        listener.thread_queue.put(None)

# Helper function to split text into chunks
def split_into_chunks(text, chunk_size=10):
    words = text.split()
    chunks = []
    current_chunk = []
    
    for word in words:
        current_chunk.append(word)
        if len(current_chunk) >= chunk_size:
            # Add a trailing space to ensure proper word separation when chunks are concatenated
            chunks.append(" ".join(current_chunk) + " ")
            current_chunk = []
    
    if current_chunk:
        # Add trailing space to the last chunk as well
        chunks.append(" ".join(current_chunk) + " ")
    
    return chunks

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)