"""Fetch student scores from an API, find the average and draw a bar chart."""
import sys

import matplotlib.pyplot as plt
import requests


def fetch_scores(url):
    """Expected JSON: [{"name": "Asha", "score": 82}, ...]"""
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return [r for r in response.json() if isinstance(r.get("score"), (int, float))]


def plot(records, avg, path="scores.png"):
    plt.figure(figsize=(8, 5))
    plt.bar([r["name"] for r in records], [r["score"] for r in records])
    plt.axhline(avg, color="red", linestyle="--", label=f"Average: {avg:.2f}")
    plt.title("Student test scores")
    plt.ylabel("Score")
    plt.xticks(rotation=45, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.savefig(path)


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python scores.py <api_url>")
    try:
        records = fetch_scores(sys.argv[1])
    except (requests.RequestException, ValueError) as err:
        sys.exit(f"Could not fetch scores: {err}")
    if not records:
        sys.exit("No valid scores found.")
    avg = sum(r["score"] for r in records) / len(records)
    print(f"Average score: {avg:.2f}")
    plot(records, avg)


if __name__ == "__main__":
    main()
