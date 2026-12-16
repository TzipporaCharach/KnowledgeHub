
import re
import math
import hashlib
from collections import Counter

from prepare import load_documents, split_documents


VECTOR_SIZE = 1024


def create_local_vectors(nodes):
    """
    Create temporary local demo vectors.
    This does not replace real Cohere semantic embeddings.
    It allows development without an external connection.
    """

    vectors = []

    for node in nodes:
        words = re.findall(r"\w+", node.text.lower(), flags=re.UNICODE)
        counts = Counter(words)

        vector = [0.0] * VECTOR_SIZE

        for word, count in counts.items():
            hashed = hashlib.sha256(word.encode("utf-8")).hexdigest()
            index = int(hashed[:8], 16) % VECTOR_SIZE
            vector[index] += float(count)

        # Normalize the vector
        length = math.sqrt(sum(value * value for value in vector))

        if length > 0:
            vector = [value / length for value in vector]

        vectors.append(vector)

    return vectors


if __name__ == "__main__":
    documents = load_documents()
    nodes = split_documents(documents)

    vectors = create_local_vectors(nodes)

    print(f"Created {len(vectors)} local demo vectors")
    print(f"Vector dimensions: {len(vectors[0]) if vectors else 0}")
    print("\nLocal vector creation completed successfully!")
    print("NOTE: These are temporary demo vectors, not Cohere embeddings.")
