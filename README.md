
# KnowledgeHub – RAG Knowledge Assistant

KnowledgeHub is a Retrieval-Augmented Generation (RAG) knowledge assistant that processes Markdown documents created by AI coding tools and answers questions using semantic and structured retrieval.

## Main Features

- Loads and processes Markdown documents using LlamaIndex.
- Generates multilingual embeddings using Cohere.
- Stores and retrieves vectors using Pinecone.
- Uses Cohere Chat for question classification and answer generation.
- Extracts structured knowledge into decisions, rules, and warnings.
- Uses an event-driven workflow with validation and error handling.
- Provides an interactive Gradio web interface.

## Technologies

- Python
- LlamaIndex
- Cohere
- Pinecone
- Gradio
- Pydantic
- JSON

## Project Structure

```text
KnowledgeHub/
    prepare.py
    embeddings.py
    vector_store.py
    workflow.py
    extraction.py
    schemas.py
    router.py
    app.py
    main.py
    requirements.txt
    README.md
    workflow_diagram.md
    extracted_knowledge.json

LibraryProject/
    CursorDocs/
    KiroDocs/
```

## Setup

1. Clone the repository:

```bash
git clone https://github.com/TzipporaCharach/KnowledgeHub.git
cd KnowledgeHub
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```bash
pip install -r KnowledgeHub/requirements.txt
```

4. Create a `.env` file inside the `KnowledgeHub` folder:

```text
COHERE_API_KEY=your_cohere_api_key
PINECONE_API_KEY=your_pinecone_api_key
```

Never commit API keys or the `.env` file.

## Running the Application

Build the vector knowledge base:

```powershell
python .\KnowledgeHub\embeddings.py
```

Run the Gradio application:

```powershell
python .\KnowledgeHub\app.py
```

Open the local URL displayed in the terminal.

Run the event-driven workflow:

```powershell
python .\KnowledgeHub\workflow.py
```

Run the query router:

```powershell
python .\KnowledgeHub\router.py
```

## Example Questions

- Which technology is used for the backend?
- List all decisions.
- What rules are defined in the documents?
- What warnings are mentioned?

## Workflow Diagram

The complete RAG workflow is documented in:

`KnowledgeHub/workflow_diagram.md`

## Project Goal

The goal of KnowledgeHub is to demonstrate how Retrieval-Augmented Generation can combine document processing, vector databases, structured knowledge extraction, intelligent query routing, and LLM-generated answers.
