import json
import csv
import tempfile
from pathlib import Path

from gateway import process_query
from metrics import summarize_requests
from router import select_model, SMALL_MODEL, LARGE_MODEL

TEST_QUERIES = [
    ("What is Python?", "python", SMALL_MODEL),
    ("Define Python.", "python", SMALL_MODEL),
    ("What is machine learning?", "ml", SMALL_MODEL),
    ("Define machine learning.", "ml", SMALL_MODEL),
    ("What is the capital of France?", "france", SMALL_MODEL),
    ("What is the capital of Germany?", "germany", SMALL_MODEL),
    ("What is TCP?", "tcp", SMALL_MODEL),
    ("Explain TCP.", "tcp", SMALL_MODEL),
    ("Derive the derivative of x squared using first principles.",
     "derivative", LARGE_MODEL),
    ("Derive the derivative of x squared using first principles.",
     "derivative", LARGE_MODEL),
    ("Design and implement a stack in Python.",
     "stack", LARGE_MODEL),
    ("Debug a Python program that has an infinite loop.",
     "debug", LARGE_MODEL)
]

CONFIGURATIONS = [
    ("baseline", False, False),
    ("cache_only", True, False),
    ("optimized", True, True)
]

def run_benchmark():
    summaries = {}
    details = []

    intent_map = {
        query: intent
        for query, intent, expected_model in TEST_QUERIES
    }

    with tempfile.TemporaryDirectory() as folder:

        for name, use_cache, use_routing in CONFIGURATIONS:

            print("\nRunning:", name)

            db_path = Path(folder) / f"{name}.db"
            logs = []
            false_hits = 0
            correct_routes = 0
            routed_requests = 0

            for query, intent, expected_model in TEST_QUERIES:

                result = process_query(
                    query,
                    threshold=0.85,
                    use_cache=use_cache,
                    use_routing=use_routing,
                    db_path=db_path
                )

                false_hit = False

                if result["cache_hit"]:
                    matched_intent = intent_map.get(
                        result["matched_query"]
                    )

                    if matched_intent != intent:
                        false_hits += 1
                        false_hit = True

                if use_routing and not result["cache_hit"]:
                    routed_requests += 1

                    if result["model"] == expected_model:
                        correct_routes += 1

                logs.append(result)

                details.append({
                    "configuration": name,
                    **result,
                    "expected_model": expected_model,
                    "false_cache_hit": false_hit
                })

                print(
                    query,
                    "| Model:", result["model"],
                    "| Latency:", round(result["latency"], 3)
                )

            summary = summarize_requests(logs)

            summary["false_cache_hits"] = false_hits

            summary["false_cache_hit_rate"] = (
                false_hits / summary["cache_hits"] * 100
                if summary["cache_hits"] else 0
            )

            summary["routing_accuracy"] = (
                correct_routes / routed_requests * 100
                if routed_requests else None
            )

            summaries[name] = summary

    baseline_cost = summaries["baseline"]["total_cost"]
    baseline_latency = summaries["baseline"]["average_latency"]

    for name, summary in summaries.items():

        summary["cost_savings_percent"] = (
            (baseline_cost - summary["total_cost"])
            / baseline_cost * 100
            if baseline_cost else 0
        )

        summary["latency_reduction_percent"] = (
            (baseline_latency - summary["average_latency"])
            / baseline_latency * 100
            if baseline_latency else 0
        )

    with open("benchmark_results.json", "w", encoding="utf-8") as file:
        json.dump(summaries, file, indent=4)

    with open(
        "benchmark_details.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(details[0].keys())
        )

        writer.writeheader()
        writer.writerows(details)

    print("\nBENCHMARK RESULTS")

    for name, summary in summaries.items():
        print("\nConfiguration:", name)

        for key, value in summary.items():
            if isinstance(value, float):
                print(key, ":", round(value, 8))
            else:
                print(key, ":", value)

    print("\nRouting agreement on all test questions:")

    correct = sum(
        select_model(query) == expected_model
        for query, intent, expected_model in TEST_QUERIES
    )

    print(correct / len(TEST_QUERIES) * 100, "%")

    print("\nResults saved successfully.")

if __name__ == "__main__":
    run_benchmark()