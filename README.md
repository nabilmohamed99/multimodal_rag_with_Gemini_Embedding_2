# 📄 Manual Assistant — RAG with Gemini Embedding 2 (Multimodal)

> A RAG (Retrieval-Augmented Generation) application that lets you chat with any PDF manual.
> Powered by Google's first natively **multimodal** embedding model.

![Manual Assistant Screenshot](https://i.imgur.com/placeholder.png)

---

## ✨ What makes this special: `gemini-embedding-2-preview`

This app uses **[Gemini Embedding 2](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-embedding-2/)** — Google's first natively multimodal embedding model (March 2025).

### The power of multimodal embeddings

Traditional RAG apps embed **only text**. This app embeds **text + page image together** into a single unified vector:

```
Traditional RAG:   page text → [text embedding]  →  vector store
This app:          page text  ┐
                   page image ┘ → [multimodal embedding] → vector store
```

For each PDF page, the model combines:
- The **extracted text** (semantic content)
- The **rendered image** of the page (visual layout, diagrams, tables, figures)

→ One single **1536-dimensional vector** that captures both textual and visual meaning.

### Why this matters

| Feature | Text-only embedding | Gemini Embedding 2 (multimodal) |
|---|---|---|
| Understands text | ✅ | ✅ |
| Understands diagrams | ❌ | ✅ |
| Understands tables | ❌ | ✅ |
| Understands visual layout | ❌ | ✅ |
| Cross-modal search | ❌ | ✅ |
| Unified embedding space | ❌ | ✅ |

This is especially powerful for technical manuals where diagrams and visual instructions are as important as the text.

---

## 🏗️ Architecture

```
PDF Manual
    │
    ▼
┌─────────────────────────────────────────────┐
│  ingest.py  (run once)                       │
│                                              │
│  For each page:                              │
│    1. Extract text (PyMuPDF)                 │
│    2. Render page → PNG image (2x quality)   │
│    3. Embed text + image together            │
│       └─ gemini-embedding-2-preview          │
│          task_type: RETRIEVAL_DOCUMENT       │
│          dimension: 1536                     │
│    4. Store vector + metadata in Pinecone    │
└─────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────┐
│  app.py  (Streamlit UI)                      │
│                                              │
│  User question                               │
│    │                                         │
│    ▼                                         │
│  Embed question                              │
│  └─ gemini-embedding-2-preview               │
│     task_type: RETRIEVAL_QUERY               │
│    │                                         │
│    ▼                                         │
│  Search Pinecone (cosine similarity)         │
│    │                                         │
│    ▼                                         │
│  Generate answer ← DeepSeek-chat             │
│    │                                         │
│    ▼                                         │
│  Show answer + page thumbnails + scores      │
└─────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| **Embeddings** | `gemini-embedding-2-preview` (Google) |
| **Generation** | `deepseek-chat` (DeepSeek) |
| **Vector Store** | Pinecone (serverless, cosine) |
| **PDF Processing** | PyMuPDF (`fitz`) |
| **UI** | Streamlit |

---

## 🚀 Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API keys

Create a `.env` file (already provided):

```env
GOOGLE_API_KEY=your_google_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX=manual-rag
PDF_PATH=manual/Documents/docc_vocum.pdf
DEEPSEEK_API_KEY=your_deepseek_api_key
```

### 3. Ingest the PDF (one time only)

```bash
python ingest.py
```

This will:
- Render each page as a PNG → saved in `pages_cache/`
- Create multimodal embeddings (text + image) for each page
- Push all vectors to Pinecone

### 4. Launch the app

```bash
streamlit run app.py
```

---

## 📁 Project Structure

```
RAG_With_new_model_google/
├── app.py              # Streamlit UI
├── ingest.py           # PDF ingestion pipeline
├── rag.py              # RAG query logic
├── requirements.txt    # Python dependencies
├── .env                # API keys (not committed)
├── .gitignore
├── manual/
│   └── Documents/
│       └── docc_vocum.pdf   # Source PDF
└── pages_cache/        # Auto-generated page images
    ├── page_1.png
    ├── page_2.png
    └── ...
```

---

## 🔑 Embedding API — Key Code

```python
from google import genai
from google.genai import types

client = genai.Client(api_key="...")

# Embed a page: text + image → one unified vector
result = client.models.embed_content(
    model="gemini-embedding-2-preview",
    contents=[
        types.Content(parts=[
            types.Part(text=page_text),
            types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
        ])
    ],
    config=types.EmbedContentConfig(
        task_type="RETRIEVAL_DOCUMENT",
        output_dimensionality=1536,
    ),
)
embedding = result.embeddings[0].values  # 1536-dim vector
```

---

## 📚 References

- [Gemini Embedding 2 — Google Blog](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-embedding-2/)
- [Gemini Embeddings API Docs](https://ai.google.dev/gemini-api/docs/embeddings)
- [Pinecone Docs](https://docs.pinecone.io)
- [DeepSeek API](https://platform.deepseek.com/docs)
