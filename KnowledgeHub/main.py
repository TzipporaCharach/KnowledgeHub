
import os
import truststore

from pathlib import Path
from dotenv import load_dotenv

# Use Windows certificate store (NetFree)
truststore.inject_into_ssl()

# Load environment variables from KnowledgeHub/.env
BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(ENV_PATH, override=True)

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "knowledgehub-v2"

if not PINECONE_API_KEY:
    raise ValueError("PINECONE_API_KEY is missing from KnowledgeHub/.env")

from pinecone import Pinecone, ServerlessSpec

print("NetFree certificate configured")
print("Connecting to Pinecone...")

pc = Pinecone(
    api_key=PINECONE_API_KEY,
    ssl_ca_certs=r"C:\ProgramData\NetFree\CA\netfree-ca-bundle-curl.crt"
)

existing_indexes = pc.list_indexes().names()

if INDEX_NAME not in existing_indexes:
    pc.create_index(
        name=INDEX_NAME,
        dimension=1024,
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )
    print("Index created successfully!")
else:
    print("Index already exists!")

index = pc.Index(INDEX_NAME)

print("Connected to Pinecone successfully!")
print("Index name:", INDEX_NAME)
print("Index statistics:", index.describe_index_stats())
