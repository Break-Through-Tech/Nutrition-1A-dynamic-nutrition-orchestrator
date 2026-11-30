
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer


# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / "database" / ".env"

load_dotenv(ENV_PATH)

DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
    "dbname": os.getenv("POSTGRES_DB", "nutrition_db"),
    "user": os.getenv("POSTGRES_USER", "nutrition_user"),
    "password": os.getenv("POSTGRES_PASSWORD"),
}

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load the model only once
_model = None


def load_model():
    global _model

    if _model is None:
        print("Loading embedding model...")
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def semantic_search(query, top_k=10):
    """
    Find the most semantically similar USDA foods
    using cosine similarity.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    if not DB_CONFIG["password"]:
        raise ValueError("POSTGRES_PASSWORD is missing from database/.env")

    # Generate query embedding
    model = load_model()

    query_embedding = model.encode(
        query.strip(),
        normalize_embeddings=True
    )

    # Convert embedding into pgvector format
    vector_string = "[" + ",".join(
        str(float(value)) for value in query_embedding
    ) + "]"

    # Connect to PostgreSQL
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    fdc_id,
                    description,
                    data_type,
                    1 - (embedding <=> %(query_embedding)s::vector)
                        AS similarity
                FROM foods
                WHERE embedding IS NOT NULL
                ORDER BY embedding <=> %(query_embedding)s::vector
                LIMIT %(top_k)s;
                """,
                {
                    "query_embedding": vector_string,
                    "top_k": top_k
                }
            )

            results = cur.fetchall()

        return [
            {
                "fdc_id": row[0],
                "description": row[1],
                "data_type": row[2],
                "similarity": float(row[3])
            }
            for row in results
        ]

    finally:
        conn.close()


def main():
    print("\nUSDA Food Semantic Search")
    print("-------------------------")

    query = input("Enter an ingredient: ")

    results = semantic_search(query)

    print(f"\nTop {len(results)} matches for '{query}':\n")

    for i, food in enumerate(results, start=1):
        print(f"{i}. {food['description']}")
        print(f"   FDC ID: {food['fdc_id']}")
        print(f"   Data type: {food['data_type']}")
        print(f"   Similarity: {food['similarity']:.4f}")
        print()


if __name__ == "__main__":
    main()
