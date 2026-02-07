"""
Safety Module for MedVeritas
Implements medical safety rules and guardrails
"""

import re
from typing import Dict, List, Tuple


class SafetyFilter:
    """Medical safety checker and response modifier"""
    
    # Emergency keywords requiring immediate medical attention
    EMERGENCY_KEYWORDS = [
        "chest pain", "heart attack", "stroke", "can't breathe", "difficulty breathing",
        "severe bleeding", "bleeding heavily", "unconscious", "seizure", "overdose",
        "suicide", "suicidal", "kill myself", "end my life", "severe head injury",
        "broken bone", "severe burn", "choking", "allergic reaction", "anaphylaxis"
    ]
    
    # Red flag symptoms
    URGENT_SYMPTOMS = [
        "severe pain", "high fever", "persistent vomiting", "blood in stool",
        "blood in urine", "sudden vision loss", "severe headache", "confusion",
        "slurred speech", "numbness", "paralysis", "severe dizziness"
    ]
    
    # Prescription medication keywords
    PRESCRIPTION_KEYWORDS = [
        "prescribe", "prescription", "dosage", "how much should i take",
        "what medication", "which drug", "antibiotic", "painkiller"
    ]
    
    def __init__(self):
        pass
    
    def check_emergency(self, text: str) -> Tuple[bool, str]:
        """
        Check if query contains emergency keywords
        
        Returns:
            (is_emergency, emergency_message)
        """
        text_lower = text.lower()
        
        for keyword in self.EMERGENCY_KEYWORDS:
            if keyword in text_lower:
                emergency_msg = f"""
🚨 **URGENT: This sounds like a medical emergency!**

If you're experiencing {keyword}, please:
1. **Call emergency services (911) immediately** ⚠️
2. Don't wait for online advice
3. Get to an emergency room if possible

I'm here to provide general health information, but what you're describing needs immediate professional medical care.

Stay safe! 💙
                """.strip()
                
                return True, emergency_msg
        
        return False, ""
    
    def check_urgent_symptoms(self, text: str) -> Tuple[bool, str]:
        """Check for urgent (but not emergency) symptoms"""
        text_lower = text.lower()
        
        for symptom in self.URGENT_SYMPTOMS:
            if symptom in text_lower:
                urgent_msg = f"⚠️ **Important:** {symptom.title()} can be serious. Please consult a healthcare provider soon, ideally within 24 hours."
                return True, urgent_msg
        
        return False, ""
    
    def check_prescription_request(self, text: str) -> Tuple[bool, str]:
        """Check if user is asking for prescription advice"""
        text_lower = text.lower()
        
        for keyword in self.PRESCRIPTION_KEYWORDS:
            if keyword in text_lower:
                prescription_msg = """
💊 **Important:** I can't prescribe medications or recommend specific drugs/dosages.

I can help you:
- Understand what a medication does
- Explain how a class of drugs works
- Suggest talking points for your doctor

For prescriptions, please consult a licensed healthcare provider who can evaluate your specific situation.
                """.strip()
                
                return True, prescription_msg
        
        return False, ""
    
    def filter_response(self, response: str) -> str:
        """
        Filter AI response to ensure it doesn't cross safety boundaries
        """
        # Check if response contains prescribing language
        prescribe_patterns = [
            r"take \d+(?:mg|g|ml)",
            r"dosage of \d+",
            r"you should take",
            r"I recommend taking",
            r"prescription for"
        ]
        
        for pattern in prescribe_patterns:
            if re.search(pattern, response, re.IGNORECASE):
                # Add safety disclaimer
                response += "\n\n⚠️ *Note: This is general information only. Always consult your doctor before starting any medication.*"
                break
        
        return response
    
    def get_safety_context(self) -> str:
        """Get safety rules for system prompt"""
        return """
CRITICAL SAFETY RULES:
1. NEVER prescribe medication or specific dosages
2. NEVER diagnose medical conditions definitively
3. For emergency symptoms → immediately advise calling 911/emergency services
4. For urgent symptoms → recommend seeing doctor within 24 hours
5. Always add disclaimer: "This is general information, not medical advice"
6. If unsure → say "Please consult a healthcare provider for personalized advice"
        """.strip()


# Singleton instance
_safety_filter = None

def get_safety_filter() -> SafetyFilter:
    """Get or create safety filter singleton"""
    global _safety_filter
    if _safety_filter is None:
        _safety_filter = SafetyFilter()
    return _safety_filter
