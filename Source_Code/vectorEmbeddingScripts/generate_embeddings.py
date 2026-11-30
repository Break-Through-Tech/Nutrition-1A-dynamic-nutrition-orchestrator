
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
BATCH_SIZE = 128


def generate_embeddings():
    if not DB_CONFIG["password"]:
        raise ValueError("POSTGRES_PASSWORD is missing from database/.env")

    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    print("Connecting to PostgreSQL...")
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT fdc_id, description
                FROM foods
                WHERE embedding IS NULL
                ORDER BY fdc_id;
            """)

            foods = cur.fetchall()

        total = len(foods)

        if total == 0:
            print("All foods already have embeddings.")
            return

        print(f"Generating embeddings for {total} foods...")

        # Process foods in batches
        for start in range(0, total, BATCH_SIZE):
            batch = foods[start:start + BATCH_SIZE]

            food_ids = [food[0] for food in batch]
            descriptions = [food[1] for food in batch]

            embeddings = model.encode(
                descriptions,
                batch_size=32,
                show_progress_bar=False,
                normalize_embeddings=True
            )

            updates = []

            for food_id, embedding in zip(food_ids, embeddings):
                vector_string = "[" + ",".join(
                    str(float(value)) for value in embedding
                ) + "]"

                updates.append((vector_string, food_id))

            with conn.cursor() as cur:
                cur.executemany("""
                    UPDATE foods
                    SET embedding = %s::vector
                    WHERE fdc_id = %s;
                """, updates)

            # Commit each batch so completed work is preserved
            conn.commit()

            completed = min(start + BATCH_SIZE, total)
            print(f"Processed {completed}/{total} foods")

        print("Embedding generation complete!")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    generate_embeddings()
