import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from crewai.tools import tool, BaseTool
from langchain_community.tools.tavily_search import TavilySearchResults 
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import Embeddings 
from ibm_watsonx_ai.metanames import EmbedTextParamsMetaNames as EmbedParams
from pymilvus import Collection, connections as milvus_connections
from dotenv import load_dotenv
load_dotenv()


TAVILY_API_KEY = os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY")


class CurrentDateTool(BaseTool):
    name: str = "Get Current Date"
    description: str = "Returns the current date in a friendly format, e.g., '25 October 2025'."
    
    def _run(self) -> str:
        try:
            current_date = datetime.now()
            formatted_date = current_date.strftime("%d %B %Y")  
            return formatted_date
        except Exception as e:
            return f"Error getting current date: {str(e)}"
        

class TavilyTool(BaseTool):
    name: str = "Search Internet with Tavily Tool"
    description: str = "Search the web for rally-related information, including events, rules, history, and general rally topics."
    search: TavilySearchResults = Field(default_factory=TavilySearchResults)
    
    def _run(self, query: str) -> str:
        try:
            return self.search.invoke(query)
        except Exception as e:
            return f"Error performing search: {str(e)}"
        

class MilvusTool(BaseTool):
    name: str = "Rally Knowledgebase Search"
    description: str = (
        "Given a user query, performs a semantic search in the Rally Knowledge Base "
        "and retrieves the top relevant documents."
    )

    milvus_collection_name: str
    milvus_connection_args: dict
    watsonx_url: str
    watsonx_apikey: str
    watsonx_projectId: str
    top_n: int = 6

    _milvus_collection: Optional[Collection] = None
    _embedding_model: Optional[Embeddings] = None

    def _run(self, query: str) -> List[Dict]:
        try:
            return self._search_milvus(query)
        except Exception as e:
            print(f"[MilvusTool] Search failed: {e}")
            return []

    def _get_embedding_model(self) -> Embeddings:
        """Lazy-load IBM watsonx.ai embeddings model."""
        if self._embedding_model is None:
            print("[MilvusTool] Initializing WatsonX Embeddings model...")
            credentials = Credentials(
                url=self.watsonx_url,
                api_key=self.watsonx_apikey,
                verify=False
            )
            model_id = "intfloat/multilingual-e5-large"
            embed_params = {
                EmbedParams.TRUNCATE_INPUT_TOKENS: 512,
                EmbedParams.RETURN_OPTIONS: {"input_text": True},
            }
            self._embedding_model = Embeddings(
                model_id=model_id,
                credentials=credentials,
                params=embed_params,
                project_id=self.watsonx_projectId,
            )
        return self._embedding_model

    def _get_text_embedding(self, query: str) -> List[float]:
        """Generate embeddings for a query using lazy-loaded model."""
        model = self._get_embedding_model()
        return model.embed_query(query)

    def _get_milvus_collection(self) -> Collection:
        """Lazy-load Milvus collection."""
        if self._milvus_collection is None:
            print("[MilvusTool] Connecting to Milvus...")
            milvus_connections.connect(**self.milvus_connection_args)
            self._milvus_collection = Collection(self.milvus_collection_name)
            self._milvus_collection.load()
        return self._milvus_collection

    def _search_milvus(self, query: str) -> List[Dict]:
        """Perform Milvus vector search for the given query."""
        collection = self._get_milvus_collection()
        query_embeddings = self._get_text_embedding(query)
        output_fields = ["chunk", "metadata", "title", "source_url"]
        search_params = {"metric_type": "COSINE"}

        raw_results = collection.search(
            data=[query_embeddings],
            anns_field="chunk_embeddings",
            param=search_params,
            limit=self.top_n,
            output_fields=output_fields,
            timeout=10,
        )
        results = [
            {
                "title": hit.entity.get("title"),
                "chunk": hit.entity.get("chunk"),
                "source_url": hit.entity.get("source_url", ""),
            }
            for hit in raw_results[0]
        ]
        return results