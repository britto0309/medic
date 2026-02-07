# MedVeritas RAG Backend Documentation

## Overview

MedVeritas RAG (Retrieval-Augmented Generation) Backend is a production-grade medical chatbot system that combines:
- **Vector Database** (FAISS) for semantic search over medical documents
- **Multi-Model Orchestration** (Gemini, OpenAI, Groq) with intelligent fallback
- **User Memory Management** for personalized conversations
- **Medical Safety Rules** to ensure responsible health information
- **Source Citations** for grounded, verifiable answers

---

## 📋 Table of Contents

1. [Architecture](#architecture)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [RAG Pipeline](#rag-pipeline)
5. [API Endpoints](#api-endpoints)
6. [Document Ingestion](#document-ingestion)
7. [Configuration](#configuration)
8. [Safety Features](#safety-features)
9. [Troubleshooting](#troubleshooting)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     MedVeritas RAG System                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
         ┌────────────────────────────────────┐
         │     FastAPI Backend (rag_main.py)   │
         └────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│  RAG Engine  │      │ Model Router │      │Memory Manager│
│              │      │              │      │              │
│ • FAISS DB   │      │ • Gemini     │      │ • User Profile│
│ • Embeddings │      │ • OpenAI     │      │ • History    │
│ • Chunking   │      │ • Groq       │      │ • Preferences│
│ • Retrieval  │      │ • Fallback   │      │ • Context    │
└──────────────┘      └──────────────┘      └──────────────┘
        │                                           │
        └───────────────┬───────────────────────────┘
                        ▼
                ┌──────────────┐
                │ Safety Filter│
                │              │
                │ • Emergency  │
                │ • Prescriptions│
                │ • Disclaimers│
                └──────────────┘
```

---

## 📦 Installation

### 1. Clone Repository
```bash
cd backend
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

**Key Dependencies:**
- `fastapi` - Web framework
- `sentence-transformers` - Text embeddings (384 dimensions)
- `faiss-cpu` - Vector similarity search
- `PyPDF2` - PDF text extraction
- `google-generativeai` - Gemini API
- `openai` - OpenAI GPT models
- `groq` - Groq LLaMA models

### 3. Set Up Environment Variables

Create `.env` file in `backend/` directory:
```env
# AI Model API Keys
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
GROQ_API_KEY=your_groq_api_key_here

# Optional: Model preferences
DEFAULT_MODEL=gemini
```

**Getting API Keys:**
- Gemini: https://aistudio.google.com/apikey
- OpenAI: https://platform.openai.com/api-keys
- Groq: https://console.groq.com/keys

### 4. Directory Structure

The system automatically creates these directories:
```
backend/
├── rag_system/
│   ├── __init__.py
│   ├── rag_engine.py          # Vector DB & retrieval
│   ├── model_router.py        # Multi-model orchestration
│   ├── memory_manager.py      # User personalization
│   └── safety.py              # Medical safety rules
├── data/
│   ├── medical_docs/          # Source documents (put PDFs/TXT here)
│   ├── vector_store/          # FAISS index + chunks.json
│   └── user_memory/           # User profiles (auto-created)
├── rag_main.py                # Main FastAPI app
├── ingest_docs.py             # Document ingestion script
└── requirements.txt
```

---

## ⚡ Quick Start

### Step 1: Ingest Medical Documents

**Option A: Create Sample Documents**
```bash
python ingest_docs.py --create-samples
```
This creates 3 sample medical documents (diabetes, hypertension, cholesterol).

**Option B: Ingest Your Own Documents**
```bash
# Place PDFs/TXT files in backend/data/medical_docs/
python ingest_docs.py --source backend/data/medical_docs
```

**Option C: Ingest Single File**
```bash
python ingest_docs.py --file path/to/document.pdf
```

### Step 2: Start the Backend
```bash
python rag_main.py
```

Server starts at: **http://127.0.0.1:8000**

### Step 3: Test the API

**Health Check:**
```bash
curl http://127.0.0.1:8000/
```

**Chat Request:**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are normal blood sugar levels?",
    "user_id": "test_user",
    "model": "auto"
  }'
```

**Response Example:**
```json
{
  "response": "Normal fasting blood sugar levels are 70-100 mg/dL [diabetes_basics_c03]. After eating, levels should be below 140 mg/dL [diabetes_basics_c04]. Regular monitoring helps manage diabetes effectively. 💙\n\nThis is general information. Consult a healthcare provider for personalized advice.",
  "citations": ["diabetes_basics_c03", "diabetes_basics_c04"],
  "model_used": "GEMINI",
  "timestamp": "2024-01-15T10:30:00.123456"
}
```

---

## 🔄 RAG Pipeline

### How It Works

```
1. User Query
   "What are normal blood sugar levels?"
          │
          ▼
2. Safety Check
   ✓ No emergency keywords
   ✓ No prescription requests
          │
          ▼
3. User Memory Retrieval
   Load user profile & conversation history
          │
          ▼
4. Semantic Search (RAG)
   • Embed query using SentenceTransformer
   • Search FAISS index for top-K chunks
   • Retrieve: ["diabetes_basics_c03", "diabetes_basics_c04", ...]
          │
          ▼
5. Build System Prompt
   • User context: "User prefers warm tone. Recent topics: diabetes."
   • RAG context: "[diabetes_basics_c03] Normal fasting: 70-100 mg/dL..."
   • Citations: ["diabetes_basics_c03", "diabetes_basics_c04"]
   • Safety rules
          │
          ▼
6. Generate Answer
   • Try Gemini → OpenAI → Groq (cascading fallback)
   • Model generates grounded answer with citations
          │
          ▼
7. Filter Response
   • Check for prescription language → add disclaimer
   • Strip unsafe content
          │
          ▼
8. Update User Memory
   • Add query to conversation history
   • Track topics discussed
          │
          ▼
9. Return Response
   • Natural language answer
   • Citations list
   • Model used
   • Timestamp
```

### RAG Engine Details

**Chunking Strategy:**
- Chunk size: 500 tokens
- Overlap: 100 tokens
- Ensures context continuity across chunks

**Embedding Model:**
- `all-MiniLM-L6-v2` (384 dimensions)
- Fast, efficient for semantic similarity
- Optimized for Q&A retrieval

**Vector Store:**
- FAISS IndexFlatL2 (L2 distance)
- Fast exact nearest neighbor search
- Persisted to disk automatically

**Retrieval:**
- Top-K = 5 chunks by default
- Ranked by semantic similarity
- Citations format: `[doc_id_c###]`

---

## 📡 API Endpoints

### 1. **POST /api/v1/chat**

Main chat endpoint with RAG integration.

**Request:**
```json
{
  "message": "How can I lower my cholesterol?",
  "user_id": "user123",
  "model": "auto"  // or "gemini", "openai", "groq"
}
```

**Response:**
```json
{
  "response": "To lower cholesterol, increase fiber intake through oats and beans [cholesterol_facts_c05], eat omega-3 rich fish like salmon [cholesterol_facts_c07], and exercise 150 minutes/week [cholesterol_facts_c09]. 💙",
  "citations": ["cholesterol_facts_c05", "cholesterol_facts_c07", "cholesterol_facts_c09"],
  "model_used": "GEMINI",
  "timestamp": "2024-01-15T10:30:00"
}
```

**Features:**
- Automatic safety checks (emergency, prescriptions)
- RAG-grounded answers with citations
- Model fallback on failure
- User memory integration

---

### 2. **POST /api/v1/upload_report**

Upload medical documents (PDF/TXT) to ingest into knowledge base.

**Request:**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/upload_report \
  -F "file=@lab_report.pdf" \
  -F "user_id=user123"
```

**Response:**
```json
{
  "success": true,
  "message": "Document 'lab_report.pdf' ingested successfully",
  "doc_id": "lab_report",
  "indexed_chunks": 127
}
```

**Supported Formats:**
- PDF (`.pdf`)
- Text (`.txt`)

---

### 3. **POST /api/v1/feedback**

Update user preferences and memory.

**Request:**
```json
{
  "user_id": "user123",
  "tone": "professional",
  "health_concerns": ["diabetes", "hypertension"]
}
```

**Response:**
```json
{
  "success": true,
  "message": "User preferences updated",
  "profile": {
    "user_id": "user123",
    "tone": "professional",
    "conversation_count": 5,
    "health_concerns": ["diabetes", "hypertension"],
    ...
  }
}
```

---

### 4. **GET /api/v1/stats**

Get system statistics.

**Response:**
```json
{
  "total_documents": 3,
  "total_chunks": 127,
  "embedding_dimension": 384,
  "models_available": ["gemini", "openai", "groq"]
}
```

---

## 📚 Document Ingestion

### Using `ingest_docs.py` Script

**Create Sample Documents:**
```bash
python ingest_docs.py --create-samples
```
Creates 3 medical documents: diabetes, hypertension, cholesterol.

**Ingest Directory:**
```bash
python ingest_docs.py --source backend/data/medical_docs
```
Ingests all `.txt` and `.pdf` files in directory.

**Ingest Single File:**
```bash
python ingest_docs.py --file medical_guide.pdf
```

**View Index Statistics:**
```bash
python ingest_docs.py --stats
```

### Manual Document Ingestion

From Python code:
```python
from rag_system.rag_engine import get_rag_engine

rag_engine = get_rag_engine()

# Ingest single document
doc_id = rag_engine.ingest_document("path/to/document.pdf", doc_id="my_doc")

# Save index
rag_engine.save_index()
```

---

## ⚙️ Configuration

### Model Preferences

In `.env`:
```env
DEFAULT_MODEL=gemini  # or openai, groq
```

Or per-request in `/chat`:
```json
{
  "message": "...",
  "model": "openai"
}
```

**Model Priority:**
1. Request-level `model` parameter
2. Environment `DEFAULT_MODEL`
3. Auto fallback: Gemini → OpenAI → Groq

### RAG Parameters

In `rag_system/rag_engine.py`:
```python
CHUNK_SIZE = 500       # Tokens per chunk
CHUNK_OVERLAP = 100    # Overlapping tokens
TOP_K = 5              # Number of chunks to retrieve
```

### User Memory

Stored in: `backend/data/user_memory/{user_id}.json`

**Profile Structure:**
```json
{
  "user_id": "user123",
  "tone": "warm_personal",
  "conversation_count": 15,
  "health_concerns": ["diabetes", "hypertension"],
  "symptoms_history": ["headache", "fatigue"],
  "last_topics": ["blood sugar", "medication"],
  "preferences": {},
  "created_at": "2024-01-10T12:00:00",
  "last_accessed": "2024-01-15T10:30:00"
}
```

---

## 🛡️ Safety Features

### Emergency Detection

**Keywords:** chest pain, stroke, difficulty breathing, seizure, etc.

**Response:**
```
🚨 URGENT: This sounds like a medical emergency!

If you're experiencing chest pain, please:
1. Call emergency services (911) immediately ⚠️
2. Don't wait for online advice
3. Get to an emergency room if possible
```

### Prescription Filtering

**Keywords:** prescribe, dosage, what medication, etc.

**Response:**
```
💊 Important: I can't prescribe medications or recommend specific drugs/dosages.

I can help you:
- Understand what a medication does
- Explain how a class of drugs works
- Suggest talking points for your doctor
```

### Response Disclaimers

All responses include:
```
This is general information. Consult a healthcare provider for personalized advice.
```

---

## 🐛 Troubleshooting

### Issue: "Import errors for sentence_transformers, faiss, PyPDF2"

**Solution:**
```bash
pip install sentence-transformers faiss-cpu PyPDF2
```

### Issue: "All AI models failed to generate response"

**Check:**
1. API keys in `.env` are correct
2. At least one model API key is valid
3. Internet connection is active

**Test API keys:**
```python
import google.generativeai as genai
genai.configure(api_key="YOUR_KEY")
model = genai.GenerativeModel("gemini-2.0-flash-exp")
response = model.generate_content("Hello")
print(response.text)
```

### Issue: "No documents found in vector store"

**Solution:**
```bash
python ingest_docs.py --create-samples
```

### Issue: "Vector store not loading"

**Check:**
- `backend/data/vector_store/faiss.index` exists
- `backend/data/vector_store/chunks.json` exists

**Rebuild index:**
```bash
rm -rf backend/data/vector_store/*
python ingest_docs.py --source backend/data/medical_docs
```

### Issue: "ModuleNotFoundError: No module named 'rag_system'"

**Solution:**
Run from `backend/` directory:
```bash
cd backend
python rag_main.py
```

---

## 🚀 Production Deployment

### 1. Use Production ASGI Server

**Gunicorn with Uvicorn workers:**
```bash
pip install gunicorn
gunicorn rag_main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### 2. Enable HTTPS

Use Nginx reverse proxy or Caddy for SSL termination.

### 3. Environment Variables

**Production `.env`:**
```env
# Use production API keys
GEMINI_API_KEY=prod_key_here
OPENAI_API_KEY=prod_key_here
GROQ_API_KEY=prod_key_here

# Production settings
ENV=production
DEBUG=false
```

### 4. Docker Deployment (Optional)

**Dockerfile:**
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "rag_main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Build & Run:**
```bash
docker build -t medveritas-rag .
docker run -p 8000:8000 --env-file .env medveritas-rag
```

---

## 📊 Performance Metrics

- **Latency:** ~2-5 seconds per query (including RAG retrieval + model generation)
- **Throughput:** ~10-20 requests/second (single worker)
- **Vector Store Size:** ~1MB per 1000 chunks
- **Memory Usage:** ~500MB (embeddings + FAISS index)

---

## 📝 License

MIT License - See LICENSE file for details.

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

---

## 📧 Support

For issues or questions:
- GitHub Issues: [repository_url]/issues
- Email: support@medintel.ai

---

## 🎯 Roadmap

- [ ] Advanced reranking (Cohere, cross-encoders)
- [ ] Multi-language support
- [ ] Image analysis integration
- [ ] Voice input/output
- [ ] Mobile app
- [ ] Federated learning for privacy

---

**Happy Building! 🚀💙**
