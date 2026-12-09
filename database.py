import os
import psycopg
import numpy as np

from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

def connect():
    return psycopg.connect(
        os.environ["DATABASE_URL"],
        connect_timeout=10
    )

def initialize_database():
    with connect() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cache (
                    id SERIAL PRIMARY KEY,
                    query TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    embedding BYTEA NOT NULL
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS request_logs (
                    id SERIAL PRIMARY KEY,
                    query TEXT,
                    cache_hit BOOLEAN,
                    model TEXT,
                    similarity DOUBLE PRECISION,
                    input_tokens INTEGER,
                    output_tokens INTEGER,
                    cost DOUBLE PRECISION,
                    latency DOUBLE PRECISION,
                    timestamp TIMESTAMPTZ DEFAULT NOW()
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS daily_usage (
                    day DATE PRIMARY KEY,
                    requests INTEGER NOT NULL DEFAULT 0
                )
            """)

def reserve_request(limit=10):
    with connect() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO daily_usage (day, requests)
                VALUES (CURRENT_DATE, 1)
                ON CONFLICT (day)
                DO UPDATE SET
                    requests = daily_usage.requests + 1
                WHERE daily_usage.requests < %s
                RETURNING requests
            """, (limit,))

            return cursor.fetchone() is not None

def save_cache(query, answer, embedding):
    binary_embedding = embedding.astype(np.float64).tobytes()

    with connect() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO cache (query, answer, embedding)
                VALUES (%s, %s, %s)
            """, (query, answer, binary_embedding))

def load_cache():
    with connect() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT query, answer, embedding
                FROM cache
                ORDER BY id DESC
                LIMIT 1000
            """)

            rows = cursor.fetchall()

    entries = []

    for query, answer, binary_embedding in rows:

        embedding = np.frombuffer(
            binary_embedding,
            dtype=np.float64
        )

        entries.append({
            "query": query,
            "answer": answer,
            "embedding": embedding
        })

    return entries

def log_request(data):
    with connect() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                INSERT INTO request_logs (
                    query, cache_hit, model, similarity,
                    input_tokens, output_tokens, cost, latency
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                data["query"],
                data["cache_hit"],
                data["model"],
                data["similarity"],
                data["input_tokens"],
                data["output_tokens"],
                data["cost"],
                data["latency"]
            ))

def get_logs():
    with connect() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT * FROM request_logs
                ORDER BY id DESC
            """)

            return cursor.fetchall()

if __name__ == "__main__":
    initialize_database()
    print("Neon database initialized successfully")