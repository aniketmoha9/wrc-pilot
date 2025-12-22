from unittest.mock import Mock, patch
from tools.glossary_search import query_knowledgebase as query_knowledgebase_tool
from tests.mock_connection import mocked_key_value


def test_query_knowledgebase_tool():
    with (
        patch(
            "ibm_watsonx_orchestrate.run.connections.key_value",
            side_effect=mocked_key_value,
        )
    ):

        result = query_knowledgebase_tool(
            query="what is pace note"
        )
        print(result)