import numpy as np

PRICES = {
    "qwen2.5:0.5b": (0.10, 0.20),
    "qwen2.5:3b": (1.00, 2.00)
}

def calculate_cost(model, input_tokens, output_tokens):
    if model == "cache":
        return 0.0

    input_price, output_price = PRICES[model]

    cost = (
        input_tokens * input_price +
        output_tokens * output_price
    ) / 1000000

    return cost

def summarize_requests(logs):
    total = len(logs)
    hits = sum(row["cache_hit"] for row in logs)
    latencies = [row["latency"] for row in logs]

    return {
        "total_requests": total,
        "cache_hits": hits,
        "cache_hit_rate": (hits / total * 100) if total else 0,
        "llm_calls": total - hits,
        "small_model_calls": sum(
            row["model"] == "qwen2.5:0.5b" for row in logs
        ),
        "large_model_calls": sum(
            row["model"] == "qwen2.5:3b" for row in logs
        ),
        "total_cost": sum(row["cost"] for row in logs),
        "average_latency": float(np.mean(latencies)) if total else 0,
        "p95_latency": float(np.percentile(latencies, 95)) if total else 0,
        "input_tokens": sum(row["input_tokens"] for row in logs),
        "output_tokens": sum(row["output_tokens"] for row in logs)
    }