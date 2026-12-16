
# KnowledgeHub – Workflow Diagram

The diagram below illustrates the complete KnowledgeHub RAG pipeline.

```mermaid
flowchart TD
    A["Markdown Documents<br/>Cursor and Kiro"] --> B["Load Documents<br/>prepare.py"]
    B --> C["Split into Chunks<br/>LlamaIndex"]
    C --> D["Generate Embeddings<br/>Cohere"]
    D --> E["Store Vectors<br/>Pinecone"]

    F["User Question"] --> G["Validate Question"]
    G --> H["Classify Question<br/>Cohere Chat"]
    H --> I{"Choose Retrieval Route"}

    I -->|Structured| J["Structured Retrieval<br/>extracted_knowledge.json"]
    I -->|Semantic| K["Semantic Search<br/>Pinecone"]

    J --> L["Retrieve Relevant Context"]
    K --> L
    L --> M["Generate Answer<br/>Cohere Chat"]
    M --> N["Display Answer<br/>Gradio"]

    G -->|Invalid| O["Validation Error"]
    K -->|No Results / Low Confidence| P["No Relevant Information"]
```
