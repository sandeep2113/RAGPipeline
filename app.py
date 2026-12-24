from src.search import RAGSearch

# Example usage
if __name__ == "__main__":
    rag_search = RAGSearch()
    #query = "What is attention mechanism?"
    query = "What is Data Structure and Algorithms?"
    summary = rag_search.search_and_summarize(query, top_k=3)
    print("Summary:", summary)