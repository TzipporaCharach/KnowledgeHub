
import os
import truststore

from pathlib import Path
from dotenv import load_dotenv

# Use Windows certificate store for NetFree
truststore.inject_into_ssl()

# Load API keys
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

import cohere
from pinecone import Pinecone


COHERE_API_KEY = os.getenv("COHERE_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")

INDEX_NAME = "knowledgehub-v2"
EMBEDDING_MODEL = "embed-multilingual-v3.0"
CHAT_MODEL = "command-a-03-2025"

if not COHERE_API_KEY:
    raise ValueError("COHERE_API_KEY is missing.")

if not PINECONE_API_KEY:
    raise ValueError("PINECONE_API_KEY is missing.")


# Initialize Cohere
co = cohere.ClientV2(api_key=COHERE_API_KEY)

# Initialize Pinecone
pc = Pinecone(
    api_key=PINECONE_API_KEY,
    ssl_ca_certs=r"C:\ProgramData\NetFree\CA\netfree-ca-bundle-curl.crt"
)

index = pc.Index(INDEX_NAME)


def create_embeddings(texts, input_type):
    """Create embeddings using Cohere."""

    if not texts:
        return []

    response = co.embed(
        model=EMBEDDING_MODEL,
        texts=texts,
        input_type=input_type,
        embedding_types=["float"]
    )

    return response.embeddings.float


def upsert_documents(nodes):
    """Store document chunks in Pinecone."""

    if not nodes:
        print("No document chunks to upload.")
        return

    texts = [node.text for node in nodes]
    vectors = create_embeddings(texts, "search_document")

    records = []

    for i, (node, vector) in enumerate(zip(nodes, vectors)):
        source = node.metadata.get("file_name", "unknown")

        records.append({
            "id": f"knowledgehub-{i}",
            "values": vector,
            "metadata": {
                "text": node.text,
                "source": source
            }
        })

    batch_size = 50

    for start in range(0, len(records), batch_size):
        index.upsert(vectors=records[start:start + batch_size])

    print(f"Uploaded {len(records)} chunks to Pinecone.")


def search_documents(query, top_k=3):
    """Search Pinecone using Cohere embeddings."""

    if not query or not query.strip():
        return []

    query_vector = create_embeddings(
        [query],
        "search_query"
    )[0]

    response = index.query(
        vector=query_vector,
        top_k=top_k,
        include_metadata=True
    )

    results = []

    for match in response.matches:
        metadata = match.metadata or {}

        results.append({
            "text": metadata.get("text", ""),
            "source": metadata.get("source", "unknown"),
            "score": float(match.score)
        })

    return results


def generate_answer(question, search_results):
    """Generate an answer using Cohere Chat and retrieved context."""

    if not search_results:
        return "No relevant information was found in the documents."

    context = "\n\n".join(
        f"Source: {item['source']}\n{item['text']}"
        for item in search_results
    )

    response = co.chat(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are KnowledgeHub, a helpful assistant. "
                    "Answer questions using only the supplied context. "
                    "Do not invent information. "
                    "If the context does not contain the answer, "
                    "say that the information was not found. "
                    "Answer clearly and concisely."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Context:\n{context}\n\n"
                    f"Question: {question}"
                )
            }
        ]
    )

    return response.message.content[0].text
