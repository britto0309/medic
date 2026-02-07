"""
RAG Engine for MedVeritas
Handles document ingestion, chunking, embedding, and retrieval
"""

import os
import re
import json
from typing import List, Dict, Tuple
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

class RAGEngine:
    def __init__(self, vector_store_path: str = "data/vector_store"):
        self.vector_store_path = Path(vector_store_path)
        self.vector_store_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize embedding model
        print("Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.embedding_dim = 384
        
        # Initialize FAISS index
        self.index = None
        self.documents = []
        self.chunks = []
        
        # Load existing index if available
        self.load_index()
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
        """Split text into overlapping chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if len(chunk.strip()) > 50:  # Minimum chunk size
                chunks.append(chunk.strip())
        
        return chunks
    
    def extract_text_from_file(self, file_path: str) -> str:
        """Extract text from various file formats"""
        ext = Path(file_path).suffix.lower()
        
        if ext == '.txt':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        
        elif ext == '.pdf':
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    text = ''
                    for page in reader.pages:
                        text += page.extract_text() + '\n'
                    return text
            except ImportError:
                print("PyPDF2 not installed. Install with: pip install PyPDF2")
                return ""
        
        return ""
    
    def ingest_document(self, file_path: str, doc_id: str = None) -> int:
        """Ingest a document: extract, chunk, embed, store"""
        if doc_id is None:
            doc_id = Path(file_path).stem
        
        print(f"Ingesting document: {doc_id}")
        
        # Extract text
        text = self.extract_text_from_file(file_path)
        if not text:
            print(f"Failed to extract text from {file_path}")
            return 0
        
        # Chunk text
        chunks = self.chunk_text(text)
        print(f"Created {len(chunks)} chunks")
        
        # Create chunk metadata
        for idx, chunk in enumerate(chunks):
            chunk_data = {
                'doc_id': doc_id,
                'chunk_id': f"{doc_id}_c{idx:03d}",
                'text': chunk,
                'position': idx
            }
            self.chunks.append(chunk_data)
        
        # Embed chunks
        chunk_texts = [c['text'] for c in self.chunks[-len(chunks):]]
        embeddings = self.embedding_model.encode(chunk_texts, show_progress_bar=True)
        
        # Add to FAISS index
        if self.index is None:
            self.index = faiss.IndexFlatL2(self.embedding_dim)
        
        self.index.add(np.array(embeddings).astype('float32'))
        
        # Save index
        self.save_index()
        
        print(f"Successfully ingested {len(chunks)} chunks from {doc_id}")
        return len(chunks)
    
    def ingest_directory(self, dir_path: str) -> int:
        """Ingest all documents in a directory"""
        total_chunks = 0
        dir_path = Path(dir_path)
        
        for file_path in dir_path.glob('*'):
            if file_path.is_file() and file_path.suffix in ['.txt', '.pdf']:
                chunks = self.ingest_document(str(file_path))
                total_chunks += chunks
        
        return total_chunks
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search for relevant chunks"""
        if self.index is None or len(self.chunks) == 0:
            return []
        
        # Embed query
        query_embedding = self.embedding_model.encode([query])
        
        # Search FAISS
        k = min(top_k, len(self.chunks))
        distances, indices = self.index.search(np.array(query_embedding).astype('float32'), k)
        
        # Retrieve chunks
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.chunks):
                chunk_data = self.chunks[idx].copy()
                chunk_data['score'] = float(1.0 / (1.0 + distance))  # Convert distance to similarity
                results.append(chunk_data)
        
        return results
    
    def save_index(self):
        """Save FAISS index and chunks to disk"""
        if self.index is not None:
            faiss.write_index(self.index, str(self.vector_store_path / "faiss.index"))
        
        with open(self.vector_store_path / "chunks.json", 'w', encoding='utf-8') as f:
            json.dump(self.chunks, f, indent=2)
        
        print(f"Saved index with {len(self.chunks)} chunks")
    
    def load_index(self):
        """Load FAISS index and chunks from disk"""
        index_path = self.vector_store_path / "faiss.index"
        chunks_path = self.vector_store_path / "chunks.json"
        
        if index_path.exists() and chunks_path.exists():
            try:
                self.index = faiss.read_index(str(index_path))
                with open(chunks_path, 'r', encoding='utf-8') as f:
                    self.chunks = json.load(f)
                print(f"Loaded index with {len(self.chunks)} chunks")
            except Exception as e:
                print(f"Error loading index: {e}")
                self.index = None
                self.chunks = []
    
    def get_context(self, query: str, max_chunks: int = 5) -> Tuple[str, List[str]]:
        """Get context string and citations for a query"""
        results = self.search(query, top_k=max_chunks)
        
        if not results:
            return "", []
        
        # Build context string
        context_parts = []
        citations = []
        
        for result in results:
            chunk_id = result['chunk_id']
            text = result['text']
            score = result['score']
            
            # Add to context with citation marker
            context_parts.append(f"[{chunk_id}] {text}")
            citations.append(chunk_id)
        
        context = "\n\n".join(context_parts)
        return context, citations


# Singleton instance
_rag_engine = None

def get_rag_engine() -> RAGEngine:
    """Get or create RAG engine singleton"""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine()
    return _rag_engine
