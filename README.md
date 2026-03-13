# Manual Assistant — RAG with Gemini Embedding 2 (Multimodal)

> Chat with any PDF manual. Powered by Google's **first natively multimodal embedding model** — `gemini-embedding-2-preview`.

A sophisticated document question-answering system that combines text and visual information from PDF documents to provide accurate, contextual responses with source citations and confidence scoring.

---

## Key Features

- **Multimodal Understanding**: Processes both text and visual elements (diagrams, tables, figures) from PDF pages
- **Advanced Embeddings**: Uses Google's gemini-embedding-2-preview for unified text+image vector representations
- **Source Attribution**: Returns relevant page thumbnails with similarity scores for transparency
- **Interactive UI**: Modern Streamlit interface with chat functionality and visual feedback
- **High Accuracy**: Leverages DeepSeek for natural language generation with contextual awareness

---

## Real Results

Ask a question and get a structured answer with page thumbnails and similarity scores:

![Manual Assistant — Answer with page thumbnails](images/image.png)

The sources panel shows each matched page with its **similarity score**:

![Manual Assistant — 5 sources expanded with match scores](images/image_2.png)

---

## How `gemini-embedding-2-preview` revolutionizes RAG

### Traditional RAG (text only)

```
PDF page → extract text → embed text → vector
```

The model **only sees words**. It misses diagrams, tables, visual layouts, illustrations.

### Multimodal RAG (this application)

```
PDF page → extract text ┐
           render image  ┘ → embed TOGETHER → one unified vector
```

The model sees **everything**: words AND the visual page. One single 1536-dimensional vector captures both.

---

## What the model processes per page

| What we send | Why it matters |
|---|---|
| Extracted **text** | Semantic content, keywords, instructions |
| Rendered **page image** (PNG 2x) | Diagrams, tables, figures, visual layout, illustrations |

A query like *"what are the parts"* retrieves pages that have **diagrams of parts** even if the text doesn't perfectly match — because the image embedding carries that visual information.

---

## Similarity scores explained

From the screenshots above, the search returned:

| Page | Score | Why it matched |
| :--- | :--- | :--- |
| Page 5 | **43.7%** | Carton contents diagram — visual list of parts |
| Page 6 | **43.0%** | Vacuum description with numbered component diagram |
| Page 8 | **40.8%** | Handle assembly diagrams |
| Page 7 | **40.4%** | Handle positions with visual instructions |
| Page 1 | **39.2%** | Product overview page |

The multimodal model found pages **with part diagrams** (pages 5, 6, 8) — not just pages with the word "parts" in the text.

---

## System Architecture

```text
PDF Manual
    │
    ▼
┌─────────────────────────────────────────────┐
│  ingest.py  (run once)                       │
│                                              │
│  For each page:                              │
│    1. Extract text        (PyMuPDF)          │
│    2. Render page → PNG   (2x resolution)    │
│    3. text + image → embed together          │
│       └─ gemini-embedding-2-preview          │
│          task_type: RETRIEVAL_DOCUMENT       │
│          output_dimensionality: 1536         │
│    4. Upsert vector + metadata → Pinecone    │
└─────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────┐
│  app.py  (Streamlit)                         │
│                                              │
│  User question                               │
│    │                                         │
│    ▼                                         │
│  Embed query                                 │
│  └─ gemini-embedding-2-preview               │
│     task_type: RETRIEVAL_QUERY               │
│    │                                         │
│    ▼                                         │
│  Search Pinecone (cosine similarity, top 5)  │
│    │                                         │
│    ▼                                         │
│  Generate answer ← deepseek-chat             │
│    │                                         │
│    ▼                                         │
│  Show answer + page thumbnails + scores      │
└─────────────────────────────────────────────┘
```

---

## Technology Stack

| Component | Technology |
| :--- | :--- |
| **Embeddings** | `gemini-embedding-2-preview` (Google — multimodal) |
| **Generation** | `deepseek-chat` (DeepSeek) |
| **Vector Store** | Pinecone (serverless, cosine) |
| **PDF Processing** | PyMuPDF (`fitz`) — text + image render |
| **UI** | Streamlit |

---

## Core Implementation

The embedding process combines text and visual information into a single vector:

```python
from google import genai
from google.genai import types

client = genai.Client(api_key="...")

# One page → text + image → single 1536-dim vector
result = client.models.embed_content(
    model="gemini-embedding-2-preview",
    contents=[
        types.Content(parts=[
            types.Part(text=page_text),                           # text
            types.Part.from_bytes(data=image_bytes,               # image
                                  mime_type="image/png"),
        ])
    ],
    config=types.EmbedContentConfig(
        task_type="RETRIEVAL_DOCUMENT",
        output_dimensionality=1536,
    ),
)
embedding = result.embeddings[0].values  # → 1536 floats
```

This approach eliminates the need for complex chunking strategies, OCR pipelines, or image captioning — the model handles multimodal fusion natively.

---

## Getting Started

### Prerequisites

- Python 3.8+
- Google AI API key
- Pinecone API key  
- DeepSeek API key

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX=manual-rag
PDF_PATH=path/to/your/manual.pdf
DEEPSEEK_API_KEY=your_deepseek_api_key
```

### 3. Process your PDF document

Run the ingestion script once to process your PDF and create embeddings:

```bash
python ingest.py
```

This will:
- Extract text from each page
- Render high-resolution page images
- Create multimodal embeddings
- Store vectors in Pinecone

### 4. Launch the application

```bash
streamlit run app.py
```

The application will be available at `http://localhost:8501`

---

## Project Structure

```text
multimodal_rag_with_gemini_embedding_2/
├── app.py                  # Streamlit UI application
├── ingest.py               # PDF processing and embedding creation
├── rag.py                  # RAG query logic and response generation
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── .gitignore             # Git ignore rules
├── README.md              # Project documentation
├── images/                # Screenshots and documentation images
│   ├── image.png          # Answer with page thumbnails
│   └── image_2.png        # Sources with similarity scores
└── pages_cache/           # Generated page images (auto-created)
    ├── page_1.png
    ├── page_2.png
    └── ...
```

---

## Usage Tips

### Optimal Questions
- Ask specific questions about procedures, parts, or troubleshooting
- Reference visual elements: "What does the diagram show?"
- Use natural language: "How do I assemble the handle?"

### Understanding Scores
- **80%+**: Highly relevant match
- **60-79%**: Good relevance
- **40-59%**: Moderate relevance
- **<40%**: Low relevance (may still contain useful context)

### Performance Considerations
- Initial ingestion takes time proportional to document size
- Query responses are typically under 3 seconds
- Page images are cached for faster subsequent access

---

## Advanced Configuration

### Custom Embedding Dimensions
Modify `EMBED_DIM` in both `ingest.py` and `rag.py` (supported: 768, 1536)

### Adjusting Retrieval
Change `top_k` parameter in `query_rag()` to retrieve more/fewer sources

### PDF Processing Options
- Adjust image resolution by modifying the `fitz.Matrix()` scale factor
- Customize text extraction parameters in the PyMuPDF calls

---

## Troubleshooting

### Common Issues

**"Index not found" error**
- Ensure Pinecone API key is correct
- Run `ingest.py` first to create the index

**"No relevant information found"**
- Try rephrasing your question
- Check if the PDF was processed correctly
- Verify the document contains relevant content

**Slow performance**
- Reduce `top_k` value for faster queries
- Ensure good internet connection for API calls
- Consider using a smaller PDF for testing

### API Rate Limits
- Google AI: Generous limits for embedding requests
- DeepSeek: Check your plan's rate limits
- Pinecone: Serverless tier has query limits

---

## References and Documentation

- [Gemini Embedding 2 — Google Blog](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-embedding-2/)
- [Gemini Embeddings API Documentation](https://ai.google.dev/gemini-api/docs/embeddings)
- [Pinecone Vector Database Documentation](https://docs.pinecone.io)
- [DeepSeek API Documentation](https://platform.deepseek.com/docs)
- [PyMuPDF Documentation](https://pymupdf.readthedocs.io/)
- [Streamlit Documentation](https://docs.streamlit.io/)

---

## License

This project is open source and available under the MIT License.
