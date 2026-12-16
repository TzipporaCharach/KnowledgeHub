
from prepare import load_documents, split_documents
from vector_store import upsert_documents


def build_knowledge_base():
    """Load Markdown documents, split them and upload them to Pinecone."""

    print("Loading Markdown documents...")
    documents = load_documents()

    if not documents:
        raise ValueError("No Markdown documents were found.")

    print("Splitting documents into chunks...")
    nodes = split_documents(documents)

    if not nodes:
        raise ValueError("No document chunks were created.")

    print("Creating Cohere embeddings and uploading to Pinecone...")
    upsert_documents(nodes)

    print("Knowledge base created successfully!")
    return nodes


if __name__ == "__main__":
    build_knowledge_base()
