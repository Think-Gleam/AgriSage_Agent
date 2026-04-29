# 🌾 AgriSage Agent

> **Zero-Literacy Farming Advisor** — Instant, plain-language crop advice for every farmer, powered by AI.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-ff4b4b.svg)](https://streamlit.io)
[![LangChain](https://img.shields.io/badge/framework-LangChain-1c3c3c.svg)](https://www.langchain.com/)
[![Gemini](https://img.shields.io/badge/LLM-Gemini%201.5%20Flash-4285F4.svg)](https://ai.google.dev/)

---

## 🎯 The "Zero-Literacy" Goal

Millions of smallholder farmers lack access to agronomists, reliable internet, or the ability to read technical manuals.  
**AgriSage** bridges this gap:

| Challenge | AgriSage Solution |
|-----------|------------------|
| Can't read long PDF guides | RAG extracts the relevant paragraph automatically |
| No technical background | Simple one-question UI with big buttons and clear language |
| May be visually impaired or illiterate | Optional **voice output** (text-to-speech via gTTS) |
| Limited connectivity | Lightweight Gemini Flash model, fast inference |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        DATA PIPELINE                            │
│                                                                 │
│  data/*.pdf  ──►  PyPDF Loader  ──►  Text Splitter             │
│                                           │                     │
│                                    Google Embeddings            │
│                                           │                     │
│                                    FAISS Vector Store           │
└───────────────────────────────────────────┬─────────────────────┘
                                            │  (persists in memory)
┌───────────────────────────────────────────▼─────────────────────┐
│                      INFERENCE PIPELINE                         │
│                                                                 │
│  Farmer's Question  ──►  Retriever (top-4 chunks)              │
│                                  │                              │
│                         Gemini 1.5 Flash (LLM)                 │
│                                  │                              │
│                     Plain-language Answer + Sources             │
└─────────────────────────────────────────────────────────────────┘
                                   │
┌──────────────────────────────────▼──────────────────────────────┐
│                       STREAMLIT UI (app.py)                     │
│                                                                 │
│   🌿 Large text  |  Green colour scheme  |  🔊 Voice output     │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
AgriSage_Agent/
├── data/                        # Agricultural PDF knowledge base
│   └── (place your PDFs here)
│
├── notebooks/
│   └── AgriSage_Agent.ipynb     # Google Colab exploration notebook
│
├── src/
│   ├── agent.py                 # RAG + Gemini agent logic
│   └── app.py                  # Streamlit "Zero-Literacy" UI
│
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

---

## 🚀 Quick Start

### 1 — Clone & install

```bash
git clone https://github.com/Think-Gleam/AgriSage_Agent.git
cd AgriSage_Agent
pip install -r requirements.txt
```

### 2 — Add your knowledge base

Drop agricultural PDF files (crop guides, soil manuals, pest bulletins, etc.) into the `data/` folder.

### 3 — Set your API key

```bash
export GOOGLE_API_KEY="your_google_ai_api_key"
```

> Get a free key at [https://aistudio.google.com/](https://aistudio.google.com/)

### 4 — Run the Streamlit app

```bash
streamlit run src/app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

### 5 — (Alternative) Run in Google Colab

Open `notebooks/AgriSage_Agent.ipynb` in Google Colab, follow the step-by-step cells, and share the ngrok link with farmers.

---

## 🧩 Key Components

### `src/agent.py`
| Function | Purpose |
|----------|---------|
| `load_documents(data_dir)` | Load & chunk all PDFs in `data/` |
| `build_vectorstore(docs)` | Embed chunks → FAISS vector store |
| `build_qa_chain(vectorstore)` | Wire retriever + Gemini into a RetrievalQA chain |
| `ask(chain, question)` | Run a question and return answer + sources |
| `create_agent()` | One-call convenience initialiser |

### `src/app.py`
- Earth-tone, high-contrast Streamlit interface
- Single input box + submit button — nothing to navigate
- Auto voice output for each answer (requires `gTTS`)
- Collapsible source citations panel

---

## 📦 Dependencies

| Library | Purpose |
|---------|---------|
| `langchain` / `langchain-community` | RAG orchestration |
| `langchain-google-genai` | Gemini LLM + embeddings |
| `google-generativeai` | Google AI SDK |
| `pypdf` | PDF text extraction |
| `faiss-cpu` | Fast vector similarity search |
| `streamlit` | Web UI |
| `gTTS` | Text-to-speech (optional) |
| `python-dotenv` | `.env` file support |

---

## 🌍 Impact

AgriSage was built with a single vision: **no farmer should lose their harvest because they couldn't access expert advice**.  
By combining trusted agricultural literature with state-of-the-art AI, AgriSage delivers agronomist-level guidance in seconds — to anyone, anywhere, in plain language.

---

## 📄 License

MIT © Think-Gleam

