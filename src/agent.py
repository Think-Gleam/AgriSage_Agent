"""
agent.py — AgriSage Agent core logic.

Pipeline:
1. Load and chunk agricultural PDF documents from the data/ directory.
2. Embed the chunks and store them in an in-memory FAISS vector store.
3. Answer farmer questions via a RAG (Retrieval-Augmented Generation) chain
   powered by Google Gemini (gemini-1.5-flash).

The agent is intentionally designed for the "Zero-Literacy" use-case:
responses are short, practical, and written in plain language.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List

from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
DATA_DIR = Path(__file__).parent.parent / "data"

GEMINI_MODEL = "gemini-1.5-flash"
EMBEDDING_MODEL = "models/embedding-001"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

SYSTEM_PROMPT = (
    "You are AgriSage, a friendly agricultural advisor for smallholder farmers. "
    "Answer questions clearly and concisely using only the provided context. "
    "If the answer is not in the context, say 'I don't have that information yet.' "
    "Keep answers practical, short, and easy to understand."
)


# ---------------------------------------------------------------------------
# Document loading & vector store
# ---------------------------------------------------------------------------

def load_documents(data_dir: Path = DATA_DIR) -> List:
    """Load all PDFs from *data_dir* and split them into chunks."""
    loader = PyPDFDirectoryLoader(str(data_dir))
    raw_docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    return splitter.split_documents(raw_docs)


def build_vectorstore(docs: List) -> FAISS:
    """Embed *docs* and return an in-memory FAISS vector store."""
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
    return FAISS.from_documents(docs, embeddings)


# ---------------------------------------------------------------------------
# Agent / QA chain
# ---------------------------------------------------------------------------

def build_qa_chain(vectorstore: FAISS) -> RetrievalQA:
    """Return a RetrievalQA chain backed by Gemini and the given vector store."""
    prompt_template = (
        f"{SYSTEM_PROMPT}\n\n"
        "Context:\n{context}\n\n"
        "Question: {question}\n\n"
        "Answer:"
    )
    qa_prompt = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"],
    )

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        temperature=0.2,
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    return RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": qa_prompt},
    )


def ask(chain: RetrievalQA, question: str) -> dict:
    """
    Ask *question* through the QA chain.

    Returns a dict with keys:
        ``answer``  — the model's text answer.
        ``sources`` — list of source document metadata dicts.
    """
    result = chain({"query": question})
    sources = [doc.metadata for doc in result.get("source_documents", [])]
    return {"answer": result["result"], "sources": sources}


# ---------------------------------------------------------------------------
# Convenience initialiser (used by app.py)
# ---------------------------------------------------------------------------

def create_agent() -> RetrievalQA:
    """
    Full pipeline: load PDFs → build vector store → return QA chain.

    Requires the GOOGLE_API_KEY environment variable to be set.
    """
    docs = load_documents()
    vs = build_vectorstore(docs)
    return build_qa_chain(vs)
