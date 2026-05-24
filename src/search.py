import os
from dotenv import load_dotenv
from src.vectorstore import FaissVectorStore
from src.data_loader import load_all_documents
from langchain_groq import ChatGroq

load_dotenv()

def get_groq_api_key():
    try:
        import streamlit as st
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception as e:
        pass
    return os.getenv("GROQ_API_KEY")

class RAGSearch:
    def __init__(self,persist_dir: str="faiss_store", embedding_model: str="all-MiniLM-L6-v2",llm_model: str="llama-3.1-8b-instant",auto_load: bool=True):
        # self.persist_dir=persist_dir
        self.vectorstore=FaissVectorStore(persist_dir,embedding_model)
        faiss_path=os.path.join(persist_dir,"faiss.index")
        meta_path=os.path.join(persist_dir,"metadata.pkl")
        # if not (os.path.exists(faiss_path) and os.path.exists(meta_path)):
        #     docs=load_all_documents("data")
        #     self.vectorstore.build_from_documents(docs)
        # else:
        #     self.vectorstore.load()
        if auto_load and os.path.exists(faiss_path) and os.path.exists(meta_path):
            self.vectorstore.load()

        groq_api_key=get_groq_api_key()
        if not groq_api_key:
            raise ValueError("API key not found...Paste it in .env file")
        self.llm=ChatGroq(
            groq_api_key=groq_api_key,
            model_name=llm_model
        )
        print(f"[INFO] Groq LLM initialized: {llm_model}")

    def build_index(self,documents):
        self.vectorstore.build_from_documents(documents)

    # def search_and_summarize(self,query: str,top_k: int=5) -> str:
    #     results=self.vectorstore.query(query,top_k=top_k)
    #     texts= [r["metadata"].get("text","") for r in results if r['metadata']]
    #     context='\n\n'.join(texts)
    #     if not context:
    #         return "No relevent documents found..."
    #     prompt=f"Summarize the following context from the query:'{query}'\n\nContext:\n{context}\n\nSummary:"
    #     response=self.llm.invoke([prompt])
    #     return response.content

    def ask(self,query: str,top_k: int=5) -> str:
        if self.vectorstore.index is None:
            return "Please upload document first..."
        results=self.vectorstore.query(query,top_k=top_k)
        texts= [r["metadata"].get("text","") for r in results if r['metadata']]
        context='\n\n'.join(texts)
        if not context:
            return "No relevent documents found..."
        # prompt=f"Summarize the following context from the query:'{query}'\n\nContext:\n{context}\n\nSummary:"
        prompt=f"""
            You are a helpful RAG assistant.
            Answer the user's question using only the context provided below.
            If the answer is not available in the context, just say: 
            "I could not find this information in the provided documents..."
            Question: {query}'\n\nContext:\n{context}\n\Answer:"""
        response=self.llm.invoke([prompt])
        return response.content