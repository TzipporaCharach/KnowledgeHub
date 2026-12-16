
import re
import math
import hashlib
from collections import Counter

from prepare import load_documents, split_documents
from embeddings import create_local_vectors

VECTOR_SIZE = 1024


def create_query_vector(question):
    words = re.findall(r"\w+", question.lower(), flags=re.UNICODE)
    counts = Counter(words)

    vector = [0.0] * VECTOR_SIZE

    for word, count in counts.items():
        hashed = hashlib.sha256(word.encode("utf-8")).hexdigest()
        index = int(hashed[:8], 16) % VECTOR_SIZE
        vector[index] += float(count)

    length = math.sqrt(sum(value * value for value in vector))

    if length > 0:
        vector = [value / length for value in vector]

    return vector


def cosine_similarity(vector1, vector2):
    return sum(a * b for a, b in zip(vector1, vector2))


def search_documents(question, nodes, vectors, top_k=3):
    if not question or not question.strip():
        return []

    query_vector = create_query_vector(question)
    results = []

    for node, vector in zip(nodes, vectors):
        score = cosine_similarity(query_vector, vector)

        results.append({
            "text": node.text,
            "score": score,
            "source": node.metadata.get("file_name", "Unknown")
        })

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:top_k]


if __name__ == "__main__":
    documents = load_documents()
    nodes = split_documents(documents)
    vectors = create_local_vectors(nodes)

    question = input("\nEnter your question: ")

    results = search_documents(question, nodes, vectors)

    print("\n--- Search Results ---")

    if not results or results[0]["score"] == 0:
        print("No relevant information was found.")
    else:
        for result in results:
            print(f"\nSource: {result['source']}")
            print(f"Similarity: {result['score']:.3f}")
            print(result["text"])
