"""
Model Router for MedVeritas
Orchestrates calls to OpenAI, Gemini, and Groq with automatic fallback
"""

import os
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()

# Import AI clients
try:
    import google.generativeai as genai
    GEMINI_KEY = os.getenv("GEMINI_API_KEY")
    if GEMINI_KEY:
        genai.configure(api_key=GEMINI_KEY)
except ImportError:
    genai = None

try:
    from groq import Groq
    GROQ_KEY = os.getenv("GROQ_API_KEY")
    groq_client = Groq(api_key=GROQ_KEY) if GROQ_KEY else None
except ImportError:
    groq_client = None

try:
    from openai import OpenAI
    OPENAI_KEY = os.getenv("OPENAI_API_KEY")
    openai_client = OpenAI(api_key=OPENAI_KEY) if OPENAI_KEY else None
except ImportError:
    openai_client = None


class ModelRouter:
    """Intelligent model routing with fallback support"""
    
    def __init__(self):
        self.gemini_available = genai is not None and GEMINI_KEY
        self.groq_available = groq_client is not None
        self.openai_available = openai_client is not None
    
    def call_gemini(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        """Call Gemini model"""
        if not self.gemini_available:
            return None
        
        try:
            full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
            model = genai.GenerativeModel("models/gemini-2.0-flash-exp")
            response = model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            print(f"Gemini error: {e}")
            return None
    
    def call_openai(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        """Call OpenAI model"""
        if not self.openai_available:
            return None
        
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.7,
                max_tokens=1500
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI error: {e}")
            return None
    
    def call_groq(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        """Call Groq model"""
        if not self.groq_available:
            return None
        
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = groq_client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=messages,
                temperature=0.6,
                max_tokens=1200
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Groq error: {e}")
            return None
    
    def generate_answer(
        self,
        prompt: str,
        system_prompt: str = "",
        preferred_model: str = "auto"
    ) -> Dict[str, Any]:
        """
        Generate answer with intelligent model selection and fallback
        
        Returns:
            dict with 'text', 'model_used', 'success'
        """
        models_to_try = []
        
        # Determine model priority based on preference and query
        if preferred_model == "gemini" or preferred_model == "auto":
            models_to_try = ["gemini", "openai", "groq"]
        elif preferred_model == "openai":
            models_to_try = ["openai", "gemini", "groq"]
        elif preferred_model == "groq":
            models_to_try = ["groq", "gemini", "openai"]
        else:
            models_to_try = ["gemini", "openai", "groq"]
        
        # Try each model until one succeeds
        for model_name in models_to_try:
            response = None
            
            if model_name == "gemini":
                response = self.call_gemini(prompt, system_prompt)
            elif model_name == "openai":
                response = self.call_openai(prompt, system_prompt)
            elif model_name == "groq":
                response = self.call_groq(prompt, system_prompt)
            
            if response:
                return {
                    "text": response,
                    "model_used": model_name.upper(),
                    "success": True
                }
        
        # All models failed
        return {
            "text": "I'm having trouble connecting to my AI systems right now. Please try again in a moment. 💙",
            "model_used": "NONE",
            "success": False
        }


# Singleton instance
_model_router = None

def get_model_router() -> ModelRouter:
    """Get or create model router singleton"""
    global _model_router
    if _model_router is None:
        _model_router = ModelRouter()
    return _model_router
