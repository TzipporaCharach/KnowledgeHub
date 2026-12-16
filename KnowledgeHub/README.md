
# KnowledgeHub – RAG Knowledge Assistant

## 1. Project Overview

KnowledgeHub is a Retrieval-Augmented Generation (RAG) knowledge assistant.

The system reads Markdown documents created by AI coding tools, processes their content, and allows users to retrieve relevant information through a simple Gradio interface.

The project demonstrates document ingestion, text chunking, vector-based retrieval, event-driven workflows, structured knowledge extraction, and query routing.

## 2. Project Structure

```text
KnowledgeHub/
│
├── prepare.py
├── embeddings.py
├── retrieval.py
├── workflow.py
├── extraction.py
├── schemas.py
├── router.py
├── app.py
├── main.py
├── agent.py
├── requirements.txt
├── README.md
├── .env
└── extracted_knowledge.json
```

The Markdown source documents are stored in the LibraryProject folder.

## 3. Technologies

- Python
- LlamaIndex
- Gradio
- Pydantic
- Cohere
- Pinecone
- JSON

## 4. Main Components

### Document Preparation
`prepare.py` loads Markdown documents and splits them into smaller chunks.

### Embeddings
`embeddings.py` creates local demonstration vectors for document retrieval.

### Retrieval
`retrieval.py` searches the document chunks and ranks results by similarity.

### Event-Driven Workflow
`workflow.py` manages the processing steps and emits events such as:
- LOAD_STARTED
- DOCUMENTS_LOADED
- CHUNKS_CREATED
- QUESTION_RECEIVED
- VALIDATION_PASSED
- SEARCH_STARTED
- SEARCH_COMPLETED
- ANSWER_GENERATED
- WORKFLOW_COMPLETED

It also handles empty questions, missing documents, and low-confidence results.

### Structured Extraction
`extraction.py` extracts structured information from documents.

The extracted information is organized into three categories:
- Decisions
- Rules
- Warnings

The Pydantic models are defined in `schemas.py`.

The extracted information is saved in `extracted_knowledge.json`.

### Query Router
`router.py` decides whether a question should use structured knowledge or document retrieval.

### Gradio Interface
`app.py` provides a simple web interface for asking questions.

## 5. Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 6. Running the Project

Run the Gradio application:

```bash
python app.py
```

Open the local address displayed in the terminal.

To test the workflow:

```bash
python workflow.py
```

To test the router:

```bash
python router.py
```

To extract structured knowledge:

```bash
python extraction.py
```

## 7. Example Questions

- Which technology is used for the backend?
- List all decisions.
- What rules are defined in the documents?
- What warnings are mentioned?

## 8. Current Development Mode

The current working demonstration uses local feature-hashing vectors and rule-based routing.

The external Cohere and Pinecone services could not be reached in the development environment because of network security restrictions.

Therefore, the local demonstration does not claim to provide Cohere semantic embeddings, Pinecone vector storage, or LLM-generated answers.

## 9. Future Improvements

- Enable Cohere embeddings.
- Connect Pinecone vector storage.
- Add LLM-based answer generation.
- Improve confidence evaluation.
- Expand structured query generation.
