
from pathlib import Path
from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter

# נתיב לתיקיית המסמכים
DOCUMENTS_PATH = Path(__file__).parent.parent / "LibraryProject"

def load_documents():
    """Load all Markdown documents from CursorDocs and KiroDocs."""
    documents = SimpleDirectoryReader(
        input_dir=str(DOCUMENTS_PATH),
        recursive=True,
        required_exts=[".md"]
    ).load_data()

    print(f"Loaded {len(documents)} documents")
    return documents


def split_documents(documents):
    """Split documents into smaller chunks."""
    splitter = SentenceSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    nodes = splitter.get_nodes_from_documents(documents)

    print(f"Created {len(nodes)} chunks")
    return nodes


if __name__ == "__main__":
    documents = load_documents()
    nodes = split_documents(documents)

    for i, node in enumerate(nodes, start=1):
        print(f"\n--- Chunk {i} ---")
        print(node.text)
