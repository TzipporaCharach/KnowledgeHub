
import json
from pathlib import Path

from prepare import load_documents, split_documents
from embeddings import create_local_vectors
from retrieval import search_documents


KNOWLEDGE_PATH = Path(__file__).parent / "extracted_knowledge.json"


class KnowledgeRouter:
    def __init__(self):
        self.structured_data = self.load_structured_data()

        documents = load_documents()
        self.nodes = split_documents(documents)
        self.vectors = create_local_vectors(self.nodes)

    def load_structured_data(self):
        if not KNOWLEDGE_PATH.exists():
            return {
                "decisions": [],
                "rules": [],
                "warnings": []
            }

        with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as file:
            return json.load(file)

    def route_question(self, question):
        question_lower = question.lower()

        # Route questions about structured knowledge
        if any(word in question_lower for word in [
            "decision", "decisions", "technology", "technologies",
            "rule", "rules", "warning", "warnings", "list"
        ]):
            return self.structured_search(question_lower)

        # Other questions use document retrieval
        return self.semantic_search(question)

    def structured_search(self, question):
        results = []

        if any(word in question for word in ["decision", "technology"]):
            results.extend(self.structured_data["decisions"])

        if "rule" in question:
            results.extend(self.structured_data["rules"])

        if "warning" in question:
            results.extend(self.structured_data["warnings"])

        if "list" in question and not results:
            for category in ["decisions", "rules", "warnings"]:
                results.extend(self.structured_data[category])

        if not results:
            return "No matching structured information was found."

        answer = "Structured knowledge results:\n\n"

        for item in results:
            answer += (
                f"Category: {item['title']}\n"
                f"Description: {item['description']}\n"
                f"Source: {item['source']}\n\n"
            )

        return answer

    def semantic_search(self, question):
        results = search_documents(
            question,
            self.nodes,
            self.vectors,
            top_k=3
        )

        if not results or results[0]["score"] <= 0:
            return "No relevant information was found."

        answer = "Document search results:\n\n"

        for result in results:
            answer += (
                f"Source: {result['source']}\n"
                f"{result['text']}\n\n"
            )

        return answer


if __name__ == "__main__":
    router = KnowledgeRouter()

    print("\nKnowledgeHub Router is ready!")

    while True:
        question = input("\nAsk a question (or type 'exit'): ")

        if question.strip().lower() == "exit":
            break

        if not question.strip():
            print("Please enter a question.")
            continue

        print("\n--- ROUTER ANSWER ---")
        print(router.route_question(question))
