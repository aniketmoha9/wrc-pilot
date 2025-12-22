from ddgs import DDGS 
from ibm_watsonx_orchestrate.agent_builder.tools import (
    tool,
    ToolPermission,
)


    
@tool(
        name = "search_internet", 
        description = "Search the web for rally-related information, including events, rules, history, and general rally topics.", 
        permission = ToolPermission.ADMIN 
)
def perform_websearch(query: str) -> list:
    """Use DuckDuckGo to search the web and return the top results for a given query string."""
    
    try:
        with DDGS() as ddgs:
            results = ddgs.text(query, backend='google,brave,bing,wikipedia', max_results=10)
            return results
    except Exception as e:
        print(f"Search failed: {e}")
        return []