
from dataclasses import dataclass
from typing import Any

from prepare import load_documents, split_documents
from embeddings import create_local_vectors
from retrieval import search_documents


# Events
@dataclass
class Event:
    name: str
    data: Any = None


# Workflow state
@dataclass
class WorkflowState:
    question: str = ""
    documents: list = None
    nodes: list = None
    vectors: list = None
    results: list = None
    status: str = "started"
    answer: str = ""


class KnowledgeWorkflow:
    """
    Local event-driven RAG workflow.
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

        documents = load_documents()

        if not documents:
            self.state.status = "error"
            self.state.answer = "No documents were found."
            self.emit("DOCUMENTS_MISSING")
            return False

        nodes = split_documents(documents)
        vectors = create_local_vectors(nodes)

        self.state.documents = documents
        self.state.nodes = nodes
        self.state.vectors = vectors

        self.emit("DOCUMENTS_LOADED", len(documents))
        self.emit("CHUNKS_CREATED", len(nodes))

        return True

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

        # Step 2: Check documents
        if not self.state.nodes or not self.state.vectors:
            self.state.status = "error"
            self.state.answer = "Knowledge base is not loaded."
            self.emit("KNOWLEDGE_BASE_MISSING")
            return self.state.answer

        # Step 3: Retrieve relevant information
        self.emit("SEARCH_STARTED")

        results = search_documents(
            question,
            self.state.nodes,
            self.state.vectors,
            top_k=3
        )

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

        # Step 5: Build answer from retrieved context
        context = "\n\n".join(
            result["text"] for result in results
        )

        self.state.status = "success"
        self.state.answer = (
            "Relevant information found in the knowledge base:\n\n"
            + context
        )

        self.emit("ANSWER_GENERATED")
        self.emit("WORKFLOW_COMPLETED")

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
