
import json
from pathlib import Path

from prepare import load_documents
from schemas import ExtractedKnowledge, Decision, Rule, Warning


OUTPUT_PATH = Path(__file__).parent / "extracted_knowledge.json"


def extract_knowledge(documents):
    knowledge = ExtractedKnowledge()

    for document in documents:
        text = document.text
        source = document.metadata.get("file_name", "Unknown")

        for line in text.splitlines():
            line = line.strip()

            if (
                line.startswith("- The backend")
                or line.startswith("- The frontend")
                or line.startswith("- Authentication")
            ):
                knowledge.decisions.append(
                    Decision(
                        title="Technical decision",
                        description=line.lstrip("- "),
                        source=source
                    )
                )

            elif line.startswith("- Users should only"):
                knowledge.warnings.append(
                    Warning(
                        title="Access control warning",
                        description=line.lstrip("- "),
                        source=source
                    )
                )

            elif (
                line.startswith("- Reject")
                or line.startswith("- Check")
                or line.startswith("- Return")
                or line.startswith("- Do not")
            ):
                knowledge.rules.append(
                    Rule(
                        title="Validation rule",
                        description=line.lstrip("- "),
                        source=source
                    )
                )

    return knowledge


def save_knowledge(knowledge):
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
    knowledge = extract_knowledge(documents)
    save_knowledge(knowledge)

    print("\nExtracted knowledge:")
    print(knowledge.model_dump_json(indent=4))
