"""
MedIntel RAG Backend
Production-grade medical chatbot with RAG, multi-model orchestration, and safety rules
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
import os
import tempfile
import json
from datetime import datetime

# Import RAG system components
from rag_system.rag_engine import get_rag_engine
from rag_system.model_router import get_model_router
from rag_system.memory_manager import get_memory_manager
from rag_system.safety import get_safety_filter

# Initialize FastAPI app
app = FastAPI(title="MedIntel RAG Backend", version="2.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize singletons
rag_engine = get_rag_engine()
model_router = get_model_router()
memory_manager = get_memory_manager()
safety_filter = get_safety_filter()

# Pydantic models
class ChatRequest(BaseModel):
    message: str
    user_id: str = "default_user"
    model: str = "auto"  # auto, gemini, openai, groq

class ChatResponse(BaseModel):
    response: str
    citations: List[str] = []
    model_used: str
    timestamp: str

class FeedbackRequest(BaseModel):
    user_id: str
    tone: Optional[str] = None
    health_concerns: Optional[List[str]] = None

# System prompt template
def build_system_prompt(user_context: str, rag_context: str, citations: List[str]) -> str:
    """Build complete system prompt with RAG context and user memory"""
    
    safety_rules = safety_filter.get_safety_context()
    
    return f"""You are MedIntel, a warm and friendly Gen-Z medical assistant. 🩺

{safety_rules}

**USER CONTEXT:**
{user_context if user_context else "New user, no previous history."}

**MEDICAL KNOWLEDGE CONTEXT (from verified sources):**
{rag_context if rag_context else "No specific medical documents retrieved for this query."}

**AVAILABLE CITATIONS:**
{', '.join(citations) if citations else "No citations available"}

**YOUR TASK:**
1. **Think Step-by-Step (Internal Reasoning):**
   - Understand the question deeply
   - Check for emergency/urgent symptoms
   - Identify key medical concepts
   - Retrieve relevant info from context above
   - Cross-reference user history
   - Formulate grounded answer with sources

2. **Response Style:**
   - Warm, empathetic, Gen-Z friendly (use emojis sparingly)
   - Reference sources using citations like [doc12_c04]
   - Break down complex medical info into simple terms
   - Use bullet points for clarity
   - Add relevant disclaimers when needed

3. **Safety First:**
   - Emergency symptoms → advise calling 911
   - Prescription requests → redirect to doctor
   - Diagnosis questions → provide info, NOT diagnosis
   - Always end with: "This is general information. Consult a healthcare provider for personalized advice."

**OUTPUT FORMAT:**
Provide ONLY the final user-friendly answer. NO JSON. NO internal reasoning in output. Just natural, helpful text with citations embedded naturally.

Example:
"High blood pressure can be managed through lifestyle changes like reducing salt intake and exercising regularly [doc5_c02]. Medications like ACE inhibitors are also effective [doc5_c08], but you should discuss options with your doctor. 💙"
""".strip()


@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "healthy",
        "service": "MedIntel RAG Backend",
        "version": "2.0.0",
        "rag_enabled": True
    }


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint with RAG integration
    """
    try:
        user_message = request.message
        user_id = request.user_id
        preferred_model = request.model
        
        # === STEP 1: Safety Check ===
        is_emergency, emergency_msg = safety_filter.check_emergency(user_message)
        if is_emergency:
            return ChatResponse(
                response=emergency_msg,
                citations=[],
                model_used="SAFETY_FILTER",
                timestamp=datetime.now().isoformat()
            )
        
        is_urgent, urgent_msg = safety_filter.check_urgent_symptoms(user_message)
        
        is_prescription, prescription_msg = safety_filter.check_prescription_request(user_message)
        if is_prescription:
            return ChatResponse(
                response=prescription_msg,
                citations=[],
                model_used="SAFETY_FILTER",
                timestamp=datetime.now().isoformat()
            )
        
        # === STEP 2: Get User Memory ===
        user_profile = memory_manager.get_user_profile(user_id)
        user_context = memory_manager.get_conversation_context(user_id)
        
        # === STEP 3: RAG Retrieval ===
        rag_context, citations = rag_engine.get_context(user_message, top_k=5)
        
        # === STEP 4: Build System Prompt ===
        system_prompt = build_system_prompt(user_context, rag_context, citations)
        
        # === STEP 5: Generate Answer ===
        result = model_router.generate_answer(
            prompt=user_message,
            system_prompt=system_prompt,
            preferred_model=preferred_model
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail="All AI models failed to generate response")
        
        ai_response = result["text"]
        model_used = result["model_used"]
        
        # === STEP 6: Filter Response ===
        ai_response = safety_filter.filter_response(ai_response)
        
        # Add urgent symptom warning if detected
        if is_urgent:
            ai_response = f"{urgent_msg}\n\n{ai_response}"
        
        # === STEP 7: Update User Memory ===
        memory_manager.add_to_history(user_id, user_message)
        
        # === STEP 8: Return Response ===
        return ChatResponse(
            response=ai_response,
            citations=citations,
            model_used=model_used,
            timestamp=datetime.now().isoformat()
        )
    
    except Exception as e:
        print(f"Error in /chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/upload_report")
async def upload_report(
    file: UploadFile = File(...),
    user_id: str = "default_user"
):
    """
    Upload medical report (PDF/TXT) and ingest into vector store
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        # Ingest document into RAG system
        try:
            doc_id = rag_engine.ingest_document(tmp_path, doc_id=file.filename)
            
            # Save index after ingestion
            rag_engine.save_index()
            
            # Clean up temp file
            os.unlink(tmp_path)
            
            return {
                "success": True,
                "message": f"Document '{file.filename}' ingested successfully",
                "doc_id": doc_id,
                "indexed_chunks": len(rag_engine.chunks)
            }
        
        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise e
    
    except Exception as e:
        print(f"Error in /upload_report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/feedback")
async def feedback(request: FeedbackRequest):
    """
    Update user preferences and memory
    """
    try:
        user_id = request.user_id
        profile = memory_manager.get_user_profile(user_id)
        
        # Update tone preference
        if request.tone:
            profile["tone"] = request.tone
        
        # Update health concerns
        if request.health_concerns:
            profile["health_concerns"] = request.health_concerns
        
        # Save updated profile
        memory_manager.update_user_profile(user_id, profile)
        
        return {
            "success": True,
            "message": "User preferences updated",
            "profile": profile
        }
    
    except Exception as e:
        print(f"Error in /feedback: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/stats")
async def stats():
    """Get system statistics"""
    try:
        return {
            "total_documents": len(set(chunk["doc_id"] for chunk in rag_engine.chunks)),
            "total_chunks": len(rag_engine.chunks),
            "embedding_dimension": 384,
            "models_available": ["gemini", "openai", "groq"]
        }
    
    except Exception as e:
        print(f"Error in /stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    # Load existing vector store if available
    print("Loading vector store...")
    rag_engine.load_index()
    print(f"Loaded {len(rag_engine.chunks)} chunks from {len(set(chunk['doc_id'] for chunk in rag_engine.chunks))} documents")
    
    # Start server
    print("Starting MedIntel RAG Backend on http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
