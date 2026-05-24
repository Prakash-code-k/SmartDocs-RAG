import shutil
from pathlib import Path

import streamlit as st

from src.data_loader import load_all_documents
from src.search import RAGSearch


UPLOAD_DIR = Path("uploaded_data")
PERSIST_DIR = "faiss_store_uploaded"


st.set_page_config(
    page_title="RAG Document Chat",
    page_icon="📚",
    layout="wide"
)

st.title("RAG Document Chat")
st.caption("Upload documents, build a FAISS index, and chat with your files.")


if "messages" not in st.session_state:
    st.session_state.messages = []

if "rag" not in st.session_state:
    st.session_state.rag = None

if "indexed" not in st.session_state:
    st.session_state.indexed = False


with st.sidebar:
    st.header("Upload Documents")

    uploaded_files = st.file_uploader(
        "Choose your files",
        type=["pdf", "txt", "csv", "xlsx", "xls", "docx", "json"],
        accept_multiple_files=True
    )

    top_k = st.slider(
        "Number of chunks to retrieve",
        min_value=1,
        max_value=10,
        value=3
    )

    rebuild = st.button("Build / Rebuild Index", type="primary")

    if rebuild:
        if not uploaded_files:
            st.warning("Please upload at least one document first.")
        else:
            shutil.rmtree(UPLOAD_DIR, ignore_errors=True)
            shutil.rmtree(PERSIST_DIR, ignore_errors=True)

            UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

            for uploaded_file in uploaded_files:
                file_path = UPLOAD_DIR / uploaded_file.name

                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

            with st.status("Building vector index...", expanded=True) as status:
                st.write("Loading documents...")

                docs = load_all_documents(str(UPLOAD_DIR))

                if not docs:
                    st.error("No documents could be loaded.")
                    st.stop()

                st.write(f"Loaded {len(docs)} document pages/records.")

                st.write("Creating embeddings and FAISS index...")

                rag = RAGSearch(
                    persist_dir=PERSIST_DIR,
                    auto_load=False
                )

                rag.build_index(docs)

                st.session_state.rag = rag
                st.session_state.indexed = True

                status.update(
                    label="Index built successfully!",
                    state="complete"
                )

            st.success("Your documents are ready. Start chatting!")


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


user_question = st.chat_input("Ask something about your uploaded documents...")

if user_question:
    if not st.session_state.indexed or st.session_state.rag is None:
        st.warning("Please upload documents and build the index first.")
    else:
        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_question
            }
        )

        with st.chat_message("user"):
            st.markdown(user_question)

        with st.chat_message("assistant"):
            with st.spinner("Searching your documents..."):
                answer = st.session_state.rag.ask(
                    user_question,
                    top_k=top_k
                )

            st.markdown(answer)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )