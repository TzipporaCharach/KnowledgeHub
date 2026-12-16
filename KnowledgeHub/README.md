
# KnowledgeHub – RAG Knowledge Assistant

## 1. Project Overview

KnowledgeHub is a Retrieval-Augmented Generation (RAG) knowledge assistant.

The system reads Markdown documents created by AI coding tools, processes their content, and allows users to ask questions through a Gradio web interface.

It combines semantic search, structured knowledge extraction, LLM-based query routing, and answer generation.

## 2. Project Structure

```text
Poject_2/
│
├── KnowledgeHub/
│   ├── prepare.py
│   ├── embeddings.py
│   ├── retrieval.py
│   ├── vector_store.py
│   ├── workflow.py
│   ├── extraction.py
│   ├── schemas.py
│   ├── router.py
│   ├── app.py
│   ├── main.py
│   ├── extracted_knowledge.json
│   ├── requirements.txt
│   ├── README.md
│   └── .env
│
└── LibraryProject/
    ├── CursorDocs/
    │   └── task_management.md
    │
    └── KiroDocs/
        └── implementation_plan.md
```

## 3. Technologies

- Python
- LlamaIndex
- Cohere Embeddings
- Cohere Chat
- Pinecone Vector Database
- Gradio
- Pydantic
- JSON

## 4. Main Components

### Document Preparation – prepare.py

Loads Markdown documents from LibraryProject and splits them into smaller chunks using LlamaIndex SentenceSplitter.

### Embeddings – embeddings.py

Creates document embeddings using the Cohere multilingual embedding model.

The generated vectors are uploaded to Pinecone.

### Vector Store – vector_store.py

Connects Cohere and Pinecone.

Main functions:

- create_embeddings()
- upsert_documents()
- search_documents()
- generate_answer()

The system uses Cohere for embeddings and answer generation, and Pinecone for vector storage and semantic retrieval.

### Event-Driven Workflow – workflow.py

Manages the RAG processing pipeline through events and workflow state.

Main steps:

1. Load Markdown documents.
2. Split documents into chunks.
3. Generate embeddings.
4. Upload vectors to Pinecone.
5. Validate user questions.
6. Retrieve relevant document chunks.
7. Validate search results.
8. Generate answers using Cohere Chat.

The workflow also handles errors such as missing documents, empty questions, failed searches, and low-confidence results.

### Structured Extraction – extraction.py

Extracts structured information from documents.

The information is organized into three categories:

- Decisions
- Rules
- Warnings

Pydantic models are defined in schemas.py.

The extracted information is stored in extracted_knowledge.json.

### Query Router – router.py

Uses Cohere Chat to classify questions and generate a structured JSON query.

The router selects between:

- Structured retrieval from extracted_knowledge.json.
- Semantic retrieval from Pinecone.

After retrieving information, Cohere Chat generates a natural-language answer based on the retrieved context.

A keyword-based fallback is included if LLM classification fails.

### Gradio Interface – app.py

Provides a web interface for asking questions.

The interface connects to the KnowledgeRouter and displays generated answers.

## 5. Installation

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r KnowledgeHub/requirements.txt
```

Create a `.env` file inside the KnowledgeHub folder with:

```text
COHERE_API_KEY=your_cohere_api_key
PINECONE_API_KEY=your_pinecone_api_key
```

Do not upload the `.env` file to GitHub.

## 6. Running the Project

Run the Gradio application from the project root:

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

Build or update the vector knowledge base:

```powershell
python .\KnowledgeHub\embeddings.py
```

Extract structured knowledge:

```powershell
python .\KnowledgeHub\extraction.py
```

## 7. Example Questions

- Which technology is used for the backend?
- List all decisions.
- What rules are defined in the documents?
- What warnings are mentioned?
- What is the goal of the project?

## 8. RAG Pipeline

The system follows this process:

1. Markdown documents are loaded.
2. Documents are divided into chunks.
3. Cohere generates embeddings.
4. Pinecone stores the vectors.
5. Cohere Chat classifies incoming questions.
6. The router selects structured or semantic retrieval.
7. Relevant information is retrieved.
8. Cohere Chat generates the final answer.
9. Gradio displays the answer.

## 9. Error Handling and Validation

The project includes validation and error handling for:

- Empty user questions.
- Missing Markdown documents.
- Missing document chunks.
- Failed vector uploads.
- Failed semantic searches.
- No relevant search results.
- Low-confidence search results.
- Failed LLM classification.
- Failed answer generation.

## 10. Future Improvements

- Expand the Markdown knowledge base.
- Improve retrieval confidence evaluation.
- Add more structured knowledge categories.
- Improve structured filtering.
- Add more advanced workflow validation.
