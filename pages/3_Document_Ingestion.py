import streamlit as st
from pathlib import Path

from services.llm.openai_provider import OpenAIProvider
from services.rag.chroma_store import ChromaStore
from services.rag.pipeline import RAGPipeline


st.title("Document Ingestion")
st.write("Upload and index documents into the local vector store.")


def get_pipeline() -> RAGPipeline:
    if "rag_pipeline" not in st.session_state:
        provider = OpenAIProvider("embed-stub")
        store = ChromaStore(provider, collection_name="specpro", persist_dir=".chroma")
        st.session_state["rag_pipeline"] = RAGPipeline(store)
    return st.session_state["rag_pipeline"]


with st.form("ingest_form"):
    product_group = st.selectbox("Product Group", ["altivar_process", "eae"], index=0)
    product_id = st.text_input("Product ID (optional)", value="")
    files = st.file_uploader(
        "Upload PDFs or text files",
        type=["pdf", "txt"],
        accept_multiple_files=True,
    )
    top_k = st.slider("Preview top_k after ingest", 1, 10, 5)
    submitted = st.form_submit_button("Ingest")

if submitted and files:
    pipeline = get_pipeline()
    docs = [f.getvalue() for f in files]
    meta = {"product_group": product_group}
    if product_id:
        meta["product_id"] = product_id
    with st.spinner("Indexing documents..."):
        summary = pipeline.ingest(docs, meta)
    st.success(f"Ingested {summary['documents']} docs into {summary['chunks']} chunks.")
    st.write("Store stats:", pipeline.store.stats())
    st.divider()
    st.caption("Preview retrieval for 'Product Overview'")
    ctx = pipeline.answer_prompt("Product Overview", product_id or "", "en", top_k=top_k)
    for i, chunk in enumerate(ctx, 1):
        with st.expander(f"Result {i}: {Path(chunk['source']).name if chunk['source'] else 'unknown source'}"):
            st.write(chunk["text"])
elif submitted:
    st.warning("Please upload at least one file.")

# Always show current stats
pipeline = get_pipeline()
st.sidebar.subheader("Index Stats")
st.sidebar.json(pipeline.store.stats())
