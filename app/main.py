from app.core.pipeline import RAGPipeline

def main():
    pipeline = RAGPipeline("data/processed/refined_chunks.jsonl")

    print("\n[READY] Ask anything about networking\n")

    while True:
        query = input("Ask: ")

        if query.lower() in ["exit", "quit"]:
            break

        answer = pipeline.ask(query)

        print("\n=== ANSWER ===\n")
        print(answer)

if __name__ == "__main__":
    main()