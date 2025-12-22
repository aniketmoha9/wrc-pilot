import os
import ibm_watsonx_orchestrate.run.connections as connections
from ibm_watsonx_orchestrate.agent_builder.connections import (
    KeyValueConnectionCredentials,
)
from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv(filename=".env.test"))


def mocked_key_value(key):
    if key == "milvus":
        return KeyValueConnectionCredentials(
            MILVUS_HOST=os.environ.get("MILVUS_HOST", ""),
            MILVUS_PORT=os.environ.get("MILVUS_PORT", ""),
            MILVUS_USER=os.environ.get("MILVUS_USER", ""),
            MILVUS_PASSWORD=os.environ.get("MILVUS_PASSWORD", ""),
            MILVUS_COLLECTION_NAME=os.environ.get("MILVUS_COLLECTION_NAME", ""),
        )
    elif key == "watsonxai":
        return KeyValueConnectionCredentials(
            WATSONX_URL=os.environ.get("WATSONX_URL", ""),
            WATSONX_API_KEY=os.environ.get("WATSONX_API_KEY", ""),
            WATSONX_PROJECT_ID=os.environ.get("WATSONX_PROJECT_ID", ""),
        )
    else:
        print(f"Key {key} not found in mocked_key_value")
    return connections.key_value(key)