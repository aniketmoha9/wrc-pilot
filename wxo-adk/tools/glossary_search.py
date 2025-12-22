from pydantic import BaseModel
from ibm_watsonx_orchestrate.run import connections
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import Embeddings 
from ibm_watsonx_ai.metanames import EmbedTextParamsMetaNames as EmbedParams
from pymilvus import Collection, connections as milvus_connections
from ibm_watsonx_orchestrate.agent_builder.tools import (
    tool,
    ToolPermission,
)
from ibm_watsonx_orchestrate.agent_builder.connections import (
    ConnectionType,
    ExpectedCredentials,
)



class RetrievedData(BaseModel):
    title: str
    chunk: str
    source_url: str

class SearchResponse(BaseModel):
    results: list[RetrievedData]




def get_text_embedding(query: str, watsonx_url: str, watsonx_apikey: str, watsonx_projectId: str) -> list[float]:
    """Generate text embeddings using IBM watsonx.ai Embeddings model."""

    credentials = Credentials(
        url=watsonx_url,
        api_key=watsonx_apikey,
        verify=False  
    )
    model_id = "intfloat/multilingual-e5-large"
    embed_params = {
        EmbedParams.TRUNCATE_INPUT_TOKENS: 512,
        EmbedParams.RETURN_OPTIONS: {
            'input_text': True
        }
    }
    embedding = Embeddings(
        model_id = model_id,
        credentials = credentials,
        params = embed_params,
        project_id = watsonx_projectId
    )
    return embedding.embed_query(query)



def search_milvus(query: str, milvus_collection_name: str, milvus_connection_args: dict, watsonx_url: str, watsonx_apikey: str, watsonx_projectId: str, top_n: int=3) -> list[RetrievedData]:
    """Search Milvus collection for relevant documents based on the query."""

    try:
        milvus_connections.connect(**milvus_connection_args)
        collection = Collection(milvus_collection_name)
        collection.load()
        query_embeddings = get_text_embedding(query=query, watsonx_url=watsonx_url, watsonx_apikey=watsonx_apikey, watsonx_projectId=watsonx_projectId)
        output_fields = ["chunk", "metadata", "title", "source_url"]
        search_params = {"metric_type": "COSINE"}
        raw_results = collection.search(
            data=[query_embeddings],
            anns_field="chunk_embeddings",
            param=search_params,
            limit=top_n,
            output_fields=output_fields,
            timeout=10
        )
        results = []
        for hit in raw_results[0]:
            title = hit.entity.get("title")
            chunk = hit.entity.get("chunk")
            source_url = hit.entity.get("source_url", "")
            results.append(RetrievedData(title=title, chunk=chunk, source_url=source_url))
        return results[:top_n]
    except Exception as e:
        print(f"Search failed: {e}")
        return []


    
@tool(
        name = "rally_knowledgebase_search", 
        description = "Given a user query, performs search in the Rally Knowledge Base and retrieves relevant search results.", 
        permission = ToolPermission.ADMIN,
        expected_credentials = [
            ExpectedCredentials(app_id="milvus", type=ConnectionType.KEY_VALUE),
            ExpectedCredentials(app_id="watsonxai", type=ConnectionType.KEY_VALUE)
    ],  
)
def query_knowledgebase(
    query: str
) -> SearchResponse:
    """Search the Rally Knowledge Base for relevant documents based on the query."""

    watsonxai_details = connections.key_value("watsonxai")
    watsonx_url = watsonxai_details.get("WATSONX_URL")
    watsonx_apikey = watsonxai_details.get("WATSONX_API_KEY")
    watsonx_projectId = watsonxai_details.get("WATSONX_PROJECT_ID")


    milvus_details = connections.key_value("milvus")
    milvus_connection_args = {
        "host": milvus_details.get("MILVUS_HOST"),
        "port": int(milvus_details.get("MILVUS_PORT", 32728)),
        "secure": True,
        "user": milvus_details.get("MILVUS_USER"),
        "password": milvus_details.get("MILVUS_PASSWORD")
    }
    milvus_collection_name = milvus_details.get("MILVUS_COLLECTION_NAME")

    
    try:
        results = search_milvus(query=query, milvus_collection_name=milvus_collection_name, milvus_connection_args=milvus_connection_args, watsonx_url=watsonx_url, watsonx_apikey=watsonx_apikey, watsonx_projectId=watsonx_projectId)
        return SearchResponse(results=results)

    except Exception as e:
        print(f"Search failed: {e}")
        return SearchResponse(results=[]) 