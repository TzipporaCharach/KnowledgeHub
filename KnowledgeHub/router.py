
import json
from pathlib import Path

from vector_store import (
    search_documents,
    generate_answer,
    co,
    CHAT_MODEL
)


KNOWLEDGE_PATH = Path(__file__).parent / "extracted_knowledge.json"


class KnowledgeRouter:

    def __init__(self):
        self.structured_data = self.load_structured_data()

    def load_structured_data(self):
        if not KNOWLEDGE_PATH.exists():
            return {
                "decisions": [],
                "rules": [],
                "warnings": []
            }

        with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as file:
            return json.load(file)

    def classify_question(self, question):
        """
        Use Cohere Chat to decide which retrieval method to use.
        """

        prompt = f"""
Classify the user's question for a RAG knowledge system.

Available retrieval routes:
1. structured - for decisions, rules, warnings, lists,
   and questions about specific stored categories.
2. semantic - for general questions about document content.

Available structured categories:
- decisions
- rules
- warnings

Return ONLY valid JSON in this exact format:
{{
    "route": "structured",
    "category": "decisions",
    "filter": "backend"
}}

Rules:
- route must be "structured" or "semantic".
- category must be "decisions", "rules", "warnings", or "all".
- filter should contain the specific topic to search for.
- Use "all" as the filter when the user asks for everything.
- Do not add explanations outside the JSON.

User question: {question}
"""

        response = co.chat(
            model=CHAT_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response_text = response.message.content[0].text.strip()

        # Extract JSON even if the model adds code fences
        start = response_text.find("{")
        end = response_text.rfind("}")

        if start == -1 or end == -1:
            raise ValueError("Cohere did not return valid JSON.")

        classification = json.loads(response_text[start:end + 1])

        if classification.get("route") not in ["structured", "semantic"]:
            raise ValueError("Invalid retrieval route.")

        if classification.get("category") not in [
            "decisions", "rules", "warnings", "all"
        ]:
            raise ValueError("Invalid structured category.")

        return classification

    def fallback_classification(self, question):
        """
        Use simple keyword rules if LLM classification fails.
        """

        question = question.lower()

        structured_keywords = [
            "decision", "decisions", "technology", "technologies",
            "rule", "rules", "warning", "warnings", "list"
        ]

        if any(word in question for word in structured_keywords):
            category = "all"

            if "decision" in question or "technology" in question:
                category = "decisions"
            elif "rule" in question:
                category = "rules"
            elif "warning" in question:
                category = "warnings"

            return {
                "route": "structured",
                "category": category,
                "filter": question
            }

        return {
            "route": "semantic",
            "category": "all",
            "filter": "all"
        }

    def route_question(self, question):
        if not question or not question.strip():
            return "Please enter a question."

        print("[ROUTER] Classifying question...")

        try:
            classification = self.classify_question(question)
            print("[ROUTER] Classification:", classification)

        except Exception as error:
            print("[ROUTER] LLM classification failed:", error)
            print("[ROUTER] Using keyword-based fallback.")
            classification = self.fallback_classification(question)

        if classification["route"] == "structured":
            return self.structured_search(question, classification)

        return self.semantic_search(question)

    def structured_search(self, question, classification):
        """
        Search structured JSON data and generate an answer.
        """

        category = classification.get("category", "all")
        filter_text = classification.get("filter", "all").lower()

        categories = (
            ["decisions", "rules", "warnings"]
            if category == "all"
            else [category]
        )

        results = []

        for current_category in categories:
            items = self.structured_data.get(current_category, [])

            for item in items:
                searchable_text = (
                    item.get("title", "") + " " +
                    item.get("description", "") + " " +
                    item.get("source", "")
                ).lower()

                # "all" means return every item in the category
                if filter_text == "all":
                    results.append(item)
                    continue

                # Match the requested topic
                words = [
                    word for word in filter_text.split()
                    if len(word) > 2
                ]

                if not words or any(
                    word in searchable_text for word in words
                ):
                    results.append(item)

        if not results:
            return "No matching structured information was found."

        context_results = []

        for item in results:
            context_results.append({
                "source": item.get("source", "Unknown"),
                "text": (
                    f"Category: {item.get('title', 'Unknown')}\n"
                    f"Description: {item.get('description', '')}"
                )
            })

        print("[ROUTER] Structured retrieval completed.")

        return generate_answer(question, context_results)

    def semantic_search(self, question):
        """
        Search document chunks in Pinecone and generate an answer.
        """

        print("[ROUTER] Performing semantic search...")

        results = search_documents(question, top_k=3)

        if not results or results[0]["score"] <= 0:
            return "No relevant information was found."

        if results[0]["score"] < 0.05:
            return (
                "The search confidence is too low. "
                "Please try asking differently."
            )

        print("[ROUTER] Semantic retrieval completed.")

        return generate_answer(question, results)


if __name__ == "__main__":
    router = KnowledgeRouter()

    print("\nKnowledgeHub Router is ready!")

    while True:
        question = input("\nAsk a question (or type 'exit'): ")

        if question.strip().lower() == "exit":
            break

        try:
            answer = router.route_question(question)

            print("\n--- ROUTER ANSWER ---")
            print(answer)

        except Exception as error:
            print("\nAn error occurred:", error)
