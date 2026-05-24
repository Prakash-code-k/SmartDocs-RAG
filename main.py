from src.search import RAGSearch
def main():
    print("RAG Assistant Started")
    print("Type 'exit' to end\n")
    while True:
        query=input("Ask: ")
        if query.lower() in ['exit','quit','end']:
            print("GoodBye")
            break
        rag_search=RAGSearch()
        answer=rag_search.search_and_summarize(query,top_k=3)
        print("\nAnswer: \n")
        print(answer)
        print('-'*50)

if __name__=="__main__":
    main()