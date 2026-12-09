# SemanticRoute

A local LLM gateway implementing semantic caching, cost-aware model routing and performance monitoring.

## Overview

SemanticRoute reduces redundant LLM inference by retrieving previously generated answers using embedding-based similarity. When a suitable cached answer is unavailable, a weighted query complexity algorithm selects an appropriate language model.

The application runs locally using Ollama without requiring paid API access.

## Features

- Sentence embeddings using All-MiniLM
- Cosine similarity-based semantic caching
- Brute-force nearest neighbour retrieval
- Weighted query complexity scoring
- Automatic model selection
- Persistent SQLite storage
- Input and output token tracking
- Estimated inference cost tracking
- Mean and P95 latency monitoring
- FastAPI REST backend
- Streamlit dashboard
- Baseline versus optimized benchmarking

## Architecture

User query → Embedding generation → Semantic cache lookup

Cache hit → Return cached answer

Cache miss → Complexity scoring → Model selection → LLM inference → Store answer

All successful requests are recorded in SQLite for performance analytics.

## Models

| Model | Purpose |
|---|---|
| All-MiniLM | Sentence embeddings |
| Qwen 2.5 0.5B | Simple queries |
| Qwen 2.5 3B | Complex queries |

## Tech Stack

Python, NumPy, Ollama, SQLite, Requests, FastAPI, Streamlit and Pandas.

## Installation

Install Python 3.12 and Ollama.

Download the required models:

    ollama pull all-minilm
    ollama pull qwen2.5:0.5b
    ollama pull qwen2.5:3b

Create and activate a virtual environment:

    py -3.12 -m venv venv
    .\venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Initialize the database:

    python database.py

## Running the Application

Start the FastAPI server:

    python -m uvicorn api:app --host 127.0.0.1 --port 8000

In a separate terminal, start Streamlit:

    python -m streamlit run dashboard.py

Access the dashboard at localhost:8501.

API documentation is available at localhost:8000/docs.

## Benchmarking

Run:

    python benchmarks.py

The benchmark compares three configurations:

1. Baseline: Larger model without caching.
2. Cache only: Semantic caching with the larger model.
3. Optimized: Semantic caching with cost-aware routing.

Evaluation metrics include cache hit rate, false cache hit rate, LLM calls, token consumption, average latency, P95 latency, estimated cost savings and routing agreement.

Results are exported to benchmark_results.json and benchmark_details.csv.

## Benchmark Results

Pending local execution and answer quality evaluation.

## Limitations

- Semantic similarity does not guarantee equivalent query intent.
- Brute-force vector search scales linearly with cache size.
- Rule-based routing may misclassify query complexity.
- Cached answers may contain incorrect or outdated information.
- The small benchmark dataset is not representative of all production workloads.
- Monetary costs are hypothetical API estimates rather than actual expenditure.
- Local hardware, model loading and inference conditions affect latency measurements.
- Embedding computation and electricity consumption are excluded from the monetary cost estimates.

## Future Improvements

- Approximate nearest neighbour search
- Machine learning-based model routing
- Cache expiration and invalidation
- Answer quality validation
- RAG integration with context-aware cache keys
- Production-scale evaluation