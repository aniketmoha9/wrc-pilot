from tools.web_search import perform_websearch as web_search_tool

def test_web_search_tool():
    result = web_search_tool(
        query="World Rally Championship winners"
    )
    print(result)