# KnowledgeHub Implementation Plan

## Architecture
The system will use a Retrieval-Augmented Generation (RAG) architecture.

## Implementation Tasks
1. Load Markdown documents from the LibraryProject folder.
2. Split documents into smaller chunks.
3. Generate multilingual embeddings using Cohere.
4. Store document vectors in Pinecone.
5. Retrieve relevant chunks for each user question.
6. Generate answers using an LLM.

## Validation Rules
- Reject empty questions.
- Check whether documents exist before ingestion.
- Return a clear message when no relevant results are found.
- Do not generate answers without supporting context.

## Important Decision
The embedding model must support Hebrew text.
