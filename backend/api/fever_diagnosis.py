"""
Fever Diagnosis API
Interactive diagnosis system that asks questions like a doctor and provides solutions
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from knowledge_base.fever_diagnosis_dataset import (
    FEVER_DIAGNOSIS_DATASET,
    DIAGNOSTIC_QUESTIONS,
    SYMPTOM_DIAGNOSIS_MAP
)

router = APIRouter(prefix="/api/v1/fever", tags=["Fever Diagnosis"])

# In-memory storage for conversation sessions
conversation_sessions = {}


class DiagnosisRequest(BaseModel):
    session_id: str
    user_response: Optional[str] = None
    start_new: bool = False


class DiagnosisResponse(BaseModel):
    session_id: str
    question: Optional[str] = None
    options: Optional[List[str]] = None
    question_type: Optional[str] = None
    diagnosis: Optional[Dict[str, Any]] = None
    completed: bool = False
    current_step: int = 0
    total_steps: int = 7


@router.post("/diagnose", response_model=DiagnosisResponse)
async def interactive_diagnosis(request: DiagnosisRequest):
    """
    Interactive fever diagnosis - asks questions step by step like a doctor
    """
    session_id = request.session_id
    
    # Start new conversation
    if request.start_new or session_id not in conversation_sessions:
        conversation_sessions[session_id] = {
            "current_question": 0,
            "answers": {},
            "symptoms": []
        }
        return DiagnosisResponse(
            session_id=session_id,
            question=DIAGNOSTIC_QUESTIONS[0]["question"],
            options=DIAGNOSTIC_QUESTIONS[0].get("options"),
            question_type=DIAGNOSTIC_QUESTIONS[0]["type"],
            completed=False,
            current_step=1,
            total_steps=len(DIAGNOSTIC_QUESTIONS)
        )
    
    # Get current session
    session = conversation_sessions[session_id]
    current_q_index = session["current_question"]
    
    # Store the answer
    if request.user_response:
        question_id = DIAGNOSTIC_QUESTIONS[current_q_index]["id"]
        session["answers"][question_id] = request.user_response
        
        # Extract symptoms from primary_symptoms answer
        if question_id == "primary_symptoms":
            session["symptoms"] = request.user_response.split(",")
    
    # Move to next question
    session["current_question"] += 1
    next_q_index = session["current_question"]
    
    # Check if all questions are answered
    if next_q_index >= len(DIAGNOSTIC_QUESTIONS):
        # Perform diagnosis
        diagnosis_result = perform_diagnosis(session["answers"], session["symptoms"])
        
        # Clear session after diagnosis
        del conversation_sessions[session_id]
        
        return DiagnosisResponse(
            session_id=session_id,
            diagnosis=diagnosis_result,
            completed=True,
            current_step=len(DIAGNOSTIC_QUESTIONS),
            total_steps=len(DIAGNOSTIC_QUESTIONS)
        )
    
    # Return next question
    next_question = DIAGNOSTIC_QUESTIONS[next_q_index]
    return DiagnosisResponse(
        session_id=session_id,
        question=next_question["question"],
        options=next_question.get("options"),
        question_type=next_question["type"],
        completed=False,
        current_step=next_q_index + 1,
        total_steps=len(DIAGNOSTIC_QUESTIONS)
    )


def perform_diagnosis(answers: Dict[str, str], symptoms: List[str]) -> Dict[str, Any]:
    """
    Analyze answers and symptoms to provide diagnosis
    """
    # Score each condition based on symptoms
    condition_scores = {}
    
    for symptom in symptoms:
        symptom_lower = symptom.lower().strip()
        for key, conditions in SYMPTOM_DIAGNOSIS_MAP.items():
            if key in symptom_lower:
                for condition in conditions:
                    condition_scores[condition] = condition_scores.get(condition, 0) + 1
    
    # Get temperature
    try:
        temp_str = answers.get("temperature", "37.0")
        temperature = float(''.join(filter(str.isdigit, temp_str.split('.')[0] + '.' + temp_str.split('.')[1] if '.' in temp_str else temp_str)))
        
        # Check temperature ranges
        for condition_id, condition_data in FEVER_DIAGNOSIS_DATASET.items():
            temp_range = condition_data["temperature_range"]
            if temp_range["min"] <= temperature <= temp_range["max"]:
                condition_scores[condition_id] = condition_scores.get(condition_id, 0) + 2
    except:
        temperature = 37.5
    
    # Get duration
    duration = answers.get("duration", "Less than 2 days")
    fever_pattern = answers.get("fever_pattern", "")
    
    # Specific pattern matching
    if "cyclic" in fever_pattern.lower():
        condition_scores["malaria"] = condition_scores.get("malaria", 0) + 3
    
    if "prolonged" in duration.lower() or "More than 7 days" in duration:
        condition_scores["typhoid_fever"] = condition_scores.get("typhoid_fever", 0) + 2
        condition_scores["bacterial_infection"] = condition_scores.get("bacterial_infection", 0) + 2
    
    # Find top matching conditions
    if condition_scores:
        sorted_conditions = sorted(condition_scores.items(), key=lambda x: x[1], reverse=True)
        top_condition_id = sorted_conditions[0][0]
        top_condition = FEVER_DIAGNOSIS_DATASET[top_condition_id]
    else:
        # Default to viral infection if no clear match
        top_condition_id = "viral_infection"
        top_condition = FEVER_DIAGNOSIS_DATASET[top_condition_id]
    
    # Build diagnosis response
    diagnosis = {
        "condition": top_condition["name"],
        "severity": top_condition["severity"],
        "expected_duration": top_condition["duration"],
        "temperature_reading": f"{temperature}°C",
        "matched_symptoms": [s.strip() for s in symptoms],
        "medicines": top_condition["medicines"],
        "home_remedies": top_condition["home_remedies"],
        "warning": top_condition.get("warning"),
        "doctor_consultation": generate_doctor_advice(top_condition),
        "disclaimer": "⚠️ This is an AI-based preliminary assessment. Please consult a qualified doctor for proper diagnosis and treatment."
    }
    
    # Additional warnings for severe conditions
    if top_condition["severity"] in ["high", "moderate to high"]:
        diagnosis["urgent_care"] = "🚨 IMPORTANT: This condition requires immediate medical attention. Please visit a doctor or hospital as soon as possible."
    
    return diagnosis


def generate_doctor_advice(condition: Dict[str, Any]) -> str:
    """
    Generate personalized advice about consulting a doctor
    """
    severity = condition["severity"]
    
    if severity == "high" or severity == "moderate to high":
        return (
            "🏥 URGENT CONSULTATION REQUIRED\n\n"
            "You should consult a doctor IMMEDIATELY. This condition requires:\n"
            "- Professional medical diagnosis\n"
            "- Prescription medications\n"
            "- Regular monitoring\n"
            "- Possible lab tests\n\n"
            "Do not delay medical attention."
        )
    elif severity == "moderate":
        return (
            "👨‍⚕️ DOCTOR CONSULTATION RECOMMENDED\n\n"
            "You should consult a doctor within 24-48 hours if:\n"
            "- Fever persists for more than 3 days\n"
            "- Symptoms worsen\n"
            "- You develop new symptoms\n"
            "- Home remedies don't provide relief\n\n"
            "A doctor can provide proper diagnosis and prescription medication if needed."
        )
    else:
        return (
            "💊 CONSULT IF SYMPTOMS PERSIST\n\n"
            "While this appears to be mild, consult a doctor if:\n"
            "- Fever continues beyond 3-4 days\n"
            "- Temperature exceeds 39°C (102.2°F)\n"
            "- Symptoms significantly worsen\n"
            "- You have underlying health conditions\n\n"
            "Self-care is appropriate for now, but medical advice is recommended if condition doesn't improve."
        )


@router.get("/conditions")
async def get_all_conditions():
    """
    Get list of all fever conditions in the dataset
    """
    conditions = []
    for condition_id, data in FEVER_DIAGNOSIS_DATASET.items():
        conditions.append({
            "id": condition_id,
            "name": data["name"],
            "severity": data["severity"],
            "common_symptoms": data["symptoms"][:3]
        })
    return {"conditions": conditions}


@router.get("/condition/{condition_id}")
async def get_condition_details(condition_id: str):
    """
    Get detailed information about a specific condition
    """
    if condition_id not in FEVER_DIAGNOSIS_DATASET:
        raise HTTPException(status_code=404, detail="Condition not found")
    
    return FEVER_DIAGNOSIS_DATASET[condition_id]


@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """
    Clear a diagnosis session
    """
    if session_id in conversation_sessions:
        del conversation_sessions[session_id]
        return {"message": "Session cleared successfully"}
    return {"message": "Session not found"}
