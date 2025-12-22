# Concurrency Fix for Agent.py

## Problem
When multiple users hit the `/v1/chat` endpoint simultaneously with different questions, the answer to the first executed question was being sent as the response to all questions.

## Root Causes

### 1. **Shared Global Agent Instance**
- The `rally_coach_agent` was created once globally at module load time
- All concurrent requests shared the same agent instance
- Agent state was not isolated between requests

### 2. **Global Event Bus**
- CrewAI uses a global `crewai_event_bus` that all requests register listeners to
- Events from different concurrent requests were mixed up
- Listeners from Request A could receive events from Request B

### 3. **No Event Filtering**
- Event listeners didn't filter which events belonged to their specific request
- All listeners received all events from all concurrent crews

## Solution

### 1. **Per-Request Agent Instances**
Created a factory function `create_rally_agent()` that creates a new agent instance for each request:
```python
def create_rally_agent():
    """Create a new agent instance to avoid shared state between concurrent requests"""
    return Agent(
        config = agents_config['rally_expert_agent'],
        tools = [current_date_tool, milvus_search_tool, tavily_search_tool, web_scrape_tool],
        verbose = True,
        llm = llm,
        allow_delegation = False
    )
```

### 2. **Event Filtering by Crew and Agent IDs**
Enhanced `CrewAIStreamingListener` to track and filter events:
- Added `crew_id` to track the specific crew instance
- Added `agent_ids` set to track agents belonging to this crew
- Added `set_crew_context(crew, agents)` method to register the crew context
- Each event handler now filters events by checking:
  - For crew events: `id(source) == self.crew_id`
  - For agent events: `id(event.agent) in self.agent_ids`

### 3. **Thread-Safe Event ID Generation**
Updated event IDs to include thread_id for uniqueness:
```python
event_id = f"agent-start-{id(event)}-{self.thread_id}"
```

### 4. **Enhanced Logging**
Added thread_id prefixes to all log messages for debugging:
```python
print(f"[{self.thread_id}] Event: AgentExecutionStartedEvent {event_id}")
```

## Changes Made

### Modified Functions:
1. **`create_rally_agent()`** - New factory function for creating agent instances
2. **`process_with_crew(query)`** - Now creates a new agent per request
3. **`process_with_crew_thread(query, chat_history, listener)`** - Creates new agent and sets crew context
4. **`CrewAIStreamingListener.__init__()`** - Added crew_id and agent_ids tracking
5. **`CrewAIStreamingListener.set_crew_context()`** - New method to register crew context
6. **All event handlers** - Added event filtering logic

### Event Handlers Updated:
- `on_crew_kickoff_started` - Filters by crew_id
- `on_agent_execution_started` - Filters by agent_ids
- `on_tool_usage_started` - Filters by agent_ids
- `on_tool_usage_finished` - Filters by agent_ids
- `on_agent_execution_completed` - Filters by agent_ids
- `on_crew_kickoff_completed` - Filters by crew_id

## Testing

To test concurrent requests, run multiple curl commands simultaneously:

```bash
# Terminal 1
curl -X 'POST' \
  'http://localhost:8000/v1/chat' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "model": "",
  "messages": [{"role": "user", "content": "What is a flying finish?"}],
  "stream": true
}'

# Terminal 2 (run at the same time)
curl -X 'POST' \
  'http://localhost:8000/v1/chat' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "model": "",
  "messages": [{"role": "user", "content": "When is the next rally?"}],
  "stream": true
}'
```

Each request should now receive its own correct response, with thread_id logging showing proper isolation.

## Benefits

1. **Thread Safety** - Each request has its own agent and crew instance
2. **Event Isolation** - Events are filtered by crew/agent IDs
3. **Scalability** - Multiple concurrent users can use the API without interference
4. **Debugging** - Thread-specific logging makes it easy to trace requests
5. **No Shared State** - Eliminates race conditions from shared global state

<br>

### References:

1. https://connect.watson-orchestrate.ibm.com/examples#crewai-example
2. https://www.ibm.com/docs/en/watsonx/watson-orchestrate/base?topic=agents-adding-orchestration#agents-third-party-platforms
3. https://docs.crewai.com/en/concepts/event-listener
4. https://github.com/crewAIInc/crewAI/issues/2991 

