from .vector_tool import build_index, search

if __name__ == "__main__":
    build_index()
    print("Vector index built.")

    q = "What causes churn? support response time and onboarding"
    results, latency = search(q, top_k=3)
    print(f"Search latency: {latency:.4f}s")
    for r in results:
        print("\n---")
        print("doc_id:", r["doc_id"])
        print("score:", round(r["score"], 4))
        print("text:", r["text"][:220], "...")
