
import json
from pathlib import Path

from prepare import load_documents
from schemas import ExtractedKnowledge
from vector_store import co, CHAT_MODEL


OUTPUT_PATH = Path(__file__).parent / "extracted_knowledge.json"


def extract_knowledge(documents):
    """Extract structured knowledge from Markdown documents using Cohere."""

    knowledge = ExtractedKnowledge()

    for document in documents:
        text = document.text
        source = document.metadata.get("file_name", "Unknown")

        if not text.strip():
            continue

        prompt = f"""
Analyze the following Markdown document.

Extract information into exactly three categories:

1. decisions:
   Important technical or project decisions.

2. rules:
   Requirements, validation rules, and instructions.

3. warnings:
   Warnings, restrictions, and important risks.

Return ONLY a valid JSON object with this structure:

{{
    "decisions": [
        {{
            "title": "Short title",
            "description": "Detailed description",
            "source": "{source}"
        }}
    ],
    "rules": [],
    "warnings": []
}}

Important instructions:
- Extract only information explicitly supported by the document.
- Do not invent information.
- Do not duplicate items.
- Every extracted item must include title, description, and source.
- If a category has no relevant information, return an empty list.

Document:
{text}
"""

        print(f"Extracting knowledge from {source}...")

        response = co.chat(
            model=CHAT_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a structured knowledge extraction assistant. "
                        "Return valid JSON only. "
                        "Never invent information."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response_text = response.message.content[0].text.strip()

        # Remove optional Markdown code fences
        if response_text.startswith("```"):
            response_text = response_text.split("\n", 1)[1]
            response_text = response_text.rsplit("```", 1)[0].strip()

        extracted_data = json.loads(response_text)

        # Validate the extracted data using the Pydantic schema
        extracted = ExtractedKnowledge.model_validate(extracted_data)

        knowledge.decisions.extend(extracted.decisions)
        knowledge.rules.extend(extracted.rules)
        knowledge.warnings.extend(extracted.warnings)

    return knowledge


def save_knowledge(knowledge):
    """Save structured knowledge to a JSON file."""

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            knowledge.model_dump(),
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"Structured knowledge saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    documents = load_documents()

    if not documents:
        raise ValueError("No Markdown documents were found.")

    knowledge = extract_knowledge(documents)
    save_knowledge(knowledge)

    print("\nExtracted knowledge:")
    print(knowledge.model_dump_json(indent=4))
