"""
Memory Manager for MedVeritas
Manages user preferences, conversation history, and personalization
"""

import json
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path


class MemoryManager:
    """Manages user memory and conversation context"""
    
    def __init__(self, storage_path: str = "data/user_memory"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.user_profiles = {}
    
    def get_user_profile(self, user_id: str) -> Dict:
        """Get or create user profile"""
        if user_id in self.user_profiles:
            return self.user_profiles[user_id]
        
        # Try to load from disk
        profile_file = self.storage_path / f"{user_id}.json"
        if profile_file.exists():
            with open(profile_file, 'r') as f:
                profile = json.load(f)
                self.user_profiles[user_id] = profile
                return profile
        
        # Create new profile
        profile = {
            "user_id": user_id,
            "tone": "warm_personal",  # warm_personal, professional, casual
            "conversation_count": 0,
            "health_concerns": [],
            "symptoms_history": [],
            "last_topics": [],
            "preferences": {
                "detailed_explanations": True,
                "show_citations": True,
                "emoji_enabled": True
            },
            "created_at": datetime.now().isoformat(),
            "last_accessed": datetime.now().isoformat()
        }
        
        self.user_profiles[user_id] = profile
        self.save_user_profile(user_id)
        return profile
    
    def update_user_profile(self, user_id: str, updates: Dict):
        """Update user profile"""
        profile = self.get_user_profile(user_id)
        profile.update(updates)
        profile["last_accessed"] = datetime.now().isoformat()
        self.save_user_profile(user_id)
    
    def add_to_history(self, user_id: str, question: str, topic: str = None):
        """Add interaction to user history"""
        profile = self.get_user_profile(user_id)
        profile["conversation_count"] += 1
        
        # Track last topics
        if topic and topic not in profile["last_topics"]:
            profile["last_topics"].insert(0, topic)
            profile["last_topics"] = profile["last_topics"][:10]  # Keep last 10
        
        profile["last_accessed"] = datetime.now().isoformat()
        self.save_user_profile(user_id)
    
    def get_conversation_context(self, user_id: str) -> str:
        """Get relevant context about user for prompt"""
        profile = self.get_user_profile(user_id)
        
        context_parts = []
        
        # User tone preference
        tone = profile.get("tone", "warm_personal")
        context_parts.append(f"User prefers {tone} tone.")
        
        # Previous topics
        if profile.get("last_topics"):
            recent_topics = ", ".join(profile["last_topics"][:3])
            context_parts.append(f"Recent topics discussed: {recent_topics}")
        
        # Health concerns
        if profile.get("health_concerns"):
            concerns = ", ".join(profile["health_concerns"][:5])
            context_parts.append(f"Known health concerns: {concerns}")
        
        # Conversation history
        conv_count = profile.get("conversation_count", 0)
        if conv_count > 0:
            context_parts.append(f"Previous conversations: {conv_count}")
        
        return " ".join(context_parts) if context_parts else "New user"
    
    def save_user_profile(self, user_id: str):
        """Save user profile to disk"""
        if user_id not in self.user_profiles:
            return
        
        profile_file = self.storage_path / f"{user_id}.json"
        with open(profile_file, 'w') as f:
            json.dump(self.user_profiles[user_id], f, indent=2)


# Singleton instance
_memory_manager = None

def get_memory_manager() -> MemoryManager:
    """Get or create memory manager singleton"""
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return _memory_manager
