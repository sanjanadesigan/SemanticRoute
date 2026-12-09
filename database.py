import sqlite3
import numpy as np
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "semantic_route.db"

def initialize_database(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT,
            answer TEXT,
            embedding BLOB
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS request_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT,
            cache_hit INTEGER,
            model TEXT,
            similarity REAL,
            input_tokens INTEGER,
            output_tokens INTEGER,
            cost REAL,
            latency REAL,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

def save_cache(query, answer, embedding, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    binary_embedding = embedding.astype(np.float64).tobytes()

    cursor.execute("""
        INSERT INTO cache (query, answer, embedding)
        VALUES (?, ?, ?)
    """, (query, answer, binary_embedding))

    conn.commit()
    conn.close()

def load_cache(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT query, answer, embedding FROM cache")
    rows = cursor.fetchall()

    entries = []

    for query, answer, binary_embedding in rows:
        embedding = np.frombuffer(
            binary_embedding, dtype=np.float64
        )

        entries.append({
            "query": query,
            "answer": answer,
            "embedding": embedding
        })

    conn.close()

    return entries

def log_request(data, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO request_logs (
            query, cache_hit, model, similarity,
            input_tokens, output_tokens, cost, latency
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["query"],
        int(data["cache_hit"]),
        data["model"],
        data["similarity"],
        data["input_tokens"],
        data["output_tokens"],
        data["cost"],
        data["latency"]
    ))

    conn.commit()
    conn.close()

def get_logs(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM request_logs ORDER BY id DESC"
    )

    rows = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return rows

if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully")