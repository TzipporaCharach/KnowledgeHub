
from dataclasses import dataclass, field
from typing import Any

from prepare import load_documents, split_documents
from vector_store import (
    upsert_documents,
    search_documents,
    generate_answer
)


@dataclass
class Event:
    name: str
    data: Any = None


@dataclass
class WorkflowState:
    question: str = ""
    documents: list = field(default_factory=list)
    nodes: list = field(default_factory=list)
    results: list = field(default_factory=list)
    status: str = "started"
    answer: str = ""


class KnowledgeWorkflow:
    """
    Event-driven RAG workflow using Cohere and Pinecone.
    """

    def __init__(self):
        self.state = WorkflowState()
        self.events = []

    def emit(self, event_name, data=None):
        event = Event(event_name, data)
        self.events.append(event)
        print(f"[EVENT] {event.name}")
        return event

    def load_knowledge(self):
        self.emit("LOAD_STARTED")

        try:
            documents = load_documents()

            if not documents:
                self.state.status = "error"
                self.state.answer = "No documents were found."
                self.emit("DOCUMENTS_MISSING")
                return False

            nodes = split_documents(documents)

            if not nodes:
                self.state.status = "error"
                self.state.answer = "No document chunks were created."
                self.emit("CHUNKS_MISSING")
                return False

            self.emit("DOCUMENTS_LOADED", len(documents))
            self.emit("CHUNKS_CREATED", len(nodes))

            self.emit("EMBEDDINGS_STARTED")
            upsert_documents(nodes)
            self.emit("VECTORS_UPLOADED", len(nodes))

            self.state.documents = documents
            self.state.nodes = nodes
            self.state.status = "ready"

            self.emit("KNOWLEDGE_BASE_READY")
            return True

        except Exception as error:
            self.state.status = "error"
            self.state.answer = f"Could not load knowledge base: {error}"
            self.emit("LOAD_FAILED", str(error))
            return False

    def process_question(self, question):
        self.state.question = question
        self.state.answer = ""

        # Step 1: Validate input
        self.emit("QUESTION_RECEIVED", question)

        if not question or not question.strip():
            self.state.status = "invalid"
            self.state.answer = "Please enter a question."
            self.emit("VALIDATION_FAILED")
            return self.state.answer

        self.emit("VALIDATION_PASSED")

        # Step 2: Check knowledge base
        if not self.state.nodes:
            self.state.status = "error"
            self.state.answer = "Knowledge base is not loaded."
            self.emit("KNOWLEDGE_BASE_MISSING")
            return self.state.answer

        # Step 3: Search using Cohere and Pinecone
        self.emit("SEARCH_STARTED")

        try:
            results = search_documents(question, top_k=3)

        except Exception as error:
            self.state.status = "error"
            self.state.answer = f"Search failed: {error}"
            self.emit("SEARCH_FAILED", str(error))
            return self.state.answer

        self.state.results = results
        self.emit("SEARCH_COMPLETED", len(results))

        # Step 4: Validate search results
        if not results or results[0]["score"] <= 0:
            self.state.status = "no_results"
            self.state.answer = (
                "No relevant information was found in the documents."
            )
            self.emit("NO_RESULTS")
            return self.state.answer

        if results[0]["score"] < 0.05:
            self.state.status = "low_confidence"
            self.state.answer = (
                "The search confidence is too low. "
                "Please try asking the question differently."
            )
            self.emit("LOW_CONFIDENCE")
            return self.state.answer

        # Step 5: Generate an answer using Cohere Chat
        self.emit("ANSWER_GENERATION_STARTED")

        try:
            answer = generate_answer(question, results)

            if not answer:
                raise ValueError("Cohere returned an empty answer.")

            self.state.answer = answer
            self.state.status = "success"

            self.emit("ANSWER_GENERATED")
            self.emit("WORKFLOW_COMPLETED")

            return self.state.answer

        except Exception as error:
            self.state.status = "error"
            self.state.answer = (
                f"Answer generation failed: {error}"
            )
            self.emit("ANSWER_GENERATION_FAILED", str(error))
            return self.state.answer


if __name__ == "__main__":
    workflow = KnowledgeWorkflow()

    print("Loading KnowledgeHub...")

    if workflow.load_knowledge():
        print("\nKnowledgeHub is ready!")

        while True:
            question = input(
                "\nAsk a question (or type 'exit' to stop): "
            )

            if question.lower().strip() == "exit":
                break

            answer = workflow.process_question(question)

            print("\n--- ANSWER ---")
            print(answer)
            print("\nStatus:", workflow.state.status)
