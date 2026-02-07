"""
Medical Prediction API
======================
Uses trained ML models to predict disease, medication, and dosage
based on patient symptoms and vitals.

⚠️ DISCLAIMER: For decision-support only. Not a substitute for professional medical advice.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
import pickle
import numpy as np
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/medical-prediction", tags=["Medical Prediction"])

# ============================================================================
# LOAD TRAINED MODELS
# ============================================================================

MODELS_DIR = Path(__file__).parent.parent / "models"

class MedicalModels:
    """Singleton class to load and cache ML models"""
    
    _instance = None
    _models_loaded = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._models_loaded:
            self.load_models()
    
    def load_models(self):
        """Load all trained models and encoders"""
        try:
            logger.info("Loading ML models...")
            
            # Load models
            with open(MODELS_DIR / "disease_model.pkl", "rb") as f:
                self.disease_model = pickle.load(f)
            
            with open(MODELS_DIR / "medicine_model.pkl", "rb") as f:
                self.medicine_model = pickle.load(f)
            
            with open(MODELS_DIR / "dosage_model.pkl", "rb") as f:
                self.dosage_model = pickle.load(f)
            
            # Load encoders
            with open(MODELS_DIR / "disease_encoder.pkl", "rb") as f:
                self.disease_encoder = pickle.load(f)
            
            with open(MODELS_DIR / "medicine_encoder.pkl", "rb") as f:
                self.medicine_encoder = pickle.load(f)
            
            with open(MODELS_DIR / "dosage_encoder.pkl", "rb") as f:
                self.dosage_encoder = pickle.load(f)
            
            # Load scaler
            with open(MODELS_DIR / "feature_scaler.pkl", "rb") as f:
                self.scaler = pickle.load(f)
            
            self._models_loaded = True
            logger.info("✅ All ML models loaded successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to load models: {e}")
            raise RuntimeError(f"Model loading failed: {e}")
    
    def predict(self, patient_data: Dict) -> Dict:
        """Make predictions for a patient"""
        
        # Convert to feature array
        features = [
            patient_data['temperature'],
            patient_data['bp_systolic'],
            patient_data['bp_diastolic'],
            patient_data['heart_rate'],
            patient_data['has_fever'],
            patient_data['has_cough'],
            patient_data['has_body_ache'],
            patient_data['has_headache'],
            patient_data['has_fatigue'],
            patient_data['has_rash'],
            patient_data['has_pain'],
            patient_data['symptom_count']
        ]
        
        # Scale features
        X_scaled = self.scaler.transform([features])
        
        # Predictions
        disease_pred = self.disease_model.predict(X_scaled)[0]
        medicine_pred = self.medicine_model.predict(X_scaled)[0]
        dosage_pred = self.dosage_model.predict(X_scaled)[0]
        
        # Get probabilities for confidence scores
        disease_proba = self.disease_model.predict_proba(X_scaled)[0]
        medicine_proba = self.medicine_model.predict_proba(X_scaled)[0]
        dosage_proba = self.dosage_model.predict_proba(X_scaled)[0]
        
        # Get top 3 predictions for each
        disease_top_indices = np.argsort(disease_proba)[-3:][::-1]
        medicine_top_indices = np.argsort(medicine_proba)[-3:][::-1]
        
        # Decode predictions
        disease = self.disease_encoder.inverse_transform([disease_pred])[0]
        medicine = self.medicine_encoder.inverse_transform([medicine_pred])[0]
        dosage = self.dosage_encoder.inverse_transform([dosage_pred])[0]
        
        # Get alternative diagnoses
        disease_alternatives = [
            {
                'disease': self.disease_encoder.inverse_transform([idx])[0],
                'confidence': float(disease_proba[idx])
            }
            for idx in disease_top_indices
        ]
        
        medicine_alternatives = [
            {
                'medicine': self.medicine_encoder.inverse_transform([idx])[0],
                'confidence': float(medicine_proba[idx])
            }
            for idx in medicine_top_indices
        ]
        
        return {
            'primary_prediction': {
                'disease': disease,
                'disease_confidence': float(disease_proba[disease_pred]),
                'medicine': medicine,
                'medicine_confidence': float(medicine_proba[medicine_pred]),
                'dosage': dosage,
                'dosage_confidence': float(dosage_proba[dosage_pred])
            },
            'alternative_diagnoses': disease_alternatives,
            'alternative_medicines': medicine_alternatives,
            'risk_level': self._determine_risk_level(disease, float(disease_proba[disease_pred])),
            'recommendations': self._get_recommendations(disease, patient_data),
            'warning': '⚠️ This is AI-based prediction for decision support only. Always consult a qualified healthcare professional for diagnosis and treatment.'
        }
    
    def _determine_risk_level(self, disease: str, confidence: float) -> str:
        """Determine risk level based on disease and confidence"""
        high_risk_diseases = ['Dengue Fever', 'Malaria', 'Typhoid', 'Bacterial Infection']
        
        if disease in high_risk_diseases and confidence > 0.8:
            return 'HIGH - Immediate medical attention recommended'
        elif disease in high_risk_diseases:
            return 'MEDIUM-HIGH - Medical consultation advised'
        elif confidence > 0.9:
            return 'MEDIUM - Monitor symptoms'
        else:
            return 'LOW-MEDIUM - Rest and hydration'
    
    def _get_recommendations(self, disease: str, patient_data: Dict) -> List[str]:
        """Get health recommendations based on diagnosis"""
        recommendations = [
            "Consult a qualified healthcare professional",
            "Take prescribed medications as directed",
            "Stay hydrated - drink plenty of fluids",
            "Get adequate rest (7-8 hours sleep)"
        ]
        
        # Temperature-based
        if patient_data['temperature'] > 39.5:
            recommendations.append("Monitor temperature every 4 hours")
            recommendations.append("Apply cold compress if fever persists")
        
        # Disease-specific
        if disease in ['Dengue Fever', 'Malaria']:
            recommendations.append("⚠️ URGENT: Seek immediate medical attention")
            recommendations.append("Do NOT take aspirin or ibuprofen")
        
        if disease == 'COVID-19':
            recommendations.append("Self-isolate and follow quarantine protocols")
            recommendations.append("Monitor oxygen saturation levels")
        
        if 'Bacterial' in disease:
            recommendations.append("Complete full course of antibiotics as prescribed")
        
        return recommendations


# Initialize models (singleton)
try:
    ml_models = MedicalModels()
except Exception as e:
    logger.warning(f"Models not loaded at startup: {e}")
    ml_models = None


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class PatientInput(BaseModel):
    """Patient data for prediction"""
    
    temperature: float = Field(..., ge=35.0, le=42.0, description="Body temperature in Celsius")
    bp_systolic: int = Field(..., ge=70, le=200, description="Systolic blood pressure")
    bp_diastolic: int = Field(..., ge=40, le=130, description="Diastolic blood pressure")
    heart_rate: int = Field(..., ge=40, le=180, description="Heart rate (BPM)")
    
    # Symptoms (binary)
    has_fever: int = Field(..., ge=0, le=1, description="Has fever (0 or 1)")
    has_cough: int = Field(..., ge=0, le=1, description="Has cough (0 or 1)")
    has_body_ache: int = Field(..., ge=0, le=1, description="Has body ache (0 or 1)")
    has_headache: int = Field(..., ge=0, le=1, description="Has headache (0 or 1)")
    has_fatigue: int = Field(..., ge=0, le=1, description="Has fatigue (0 or 1)")
    has_rash: int = Field(..., ge=0, le=1, description="Has rash (0 or 1)")
    has_pain: int = Field(..., ge=0, le=1, description="Has localized pain (0 or 1)")
    symptom_count: int = Field(..., ge=0, le=10, description="Total symptom count")
    
    # Optional metadata
    patient_name: Optional[str] = Field(None, description="Patient name (optional)")
    age: Optional[int] = Field(None, ge=0, le=120, description="Patient age (optional)")
    sex: Optional[str] = Field(None, description="Patient sex (optional)")
    
    class Config:
        schema_extra = {
            "example": {
                "temperature": 39.5,
                "bp_systolic": 120,
                "bp_diastolic": 75,
                "heart_rate": 88,
                "has_fever": 1,
                "has_cough": 1,
                "has_body_ache": 1,
                "has_headache": 1,
                "has_fatigue": 1,
                "has_rash": 0,
                "has_pain": 0,
                "symptom_count": 5,
                "age": 35,
                "sex": "male"
            }
        }


class PredictionResponse(BaseModel):
    """Prediction result"""
    
    success: bool
    primary_prediction: Dict
    alternative_diagnoses: List[Dict]
    alternative_medicines: List[Dict]
    risk_level: str
    recommendations: List[str]
    warning: str
    model_info: Dict


# ============================================================================
# API ENDPOINTS
# ============================================================================

@router.post("/predict", response_model=PredictionResponse)
async def predict_diagnosis(patient: PatientInput):
    """
    Predict disease, medication, and dosage based on patient symptoms and vitals
    
    Uses trained ML models (XGBoost) with:
    - Disease Prediction: 87.6% accuracy
    - Medicine Prediction: 33.9% accuracy
    - Dosage Prediction: 88.2% accuracy
    
    ⚠️ For decision-support only. Not a substitute for professional medical advice.
    """
    
    if ml_models is None:
        raise HTTPException(
            status_code=503,
            detail="ML models not loaded. Please train models first using train_medical_model.py"
        )
    
    try:
        # Convert to dict
        patient_data = patient.dict(exclude={'patient_name', 'age', 'sex'})
        
        # Get prediction
        result = ml_models.predict(patient_data)
        
        return {
            'success': True,
            'primary_prediction': result['primary_prediction'],
            'alternative_diagnoses': result['alternative_diagnoses'],
            'alternative_medicines': result['alternative_medicines'],
            'risk_level': result['risk_level'],
            'recommendations': result['recommendations'],
            'warning': result['warning'],
            'model_info': {
                'version': '1.0.0',
                'algorithm': 'XGBoost',
                'disease_accuracy': '87.6%',
                'medicine_accuracy': '33.9%',
                'dosage_accuracy': '88.2%',
                'training_date': '2026-02-07',
                'samples_trained': 5000
            }
        }
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@router.get("/model-status")
async def get_model_status():
    """Check if ML models are loaded and ready"""
    
    if ml_models is None or not ml_models._models_loaded:
        return {
            'loaded': False,
            'message': 'Models not loaded. Run train_medical_model.py first.',
            'models_directory': str(MODELS_DIR)
        }
    
    return {
        'loaded': True,
        'message': 'All models loaded successfully',
        'models': {
            'disease_model': 'XGBoost Classifier (87.6% accuracy)',
            'medicine_model': 'XGBoost Classifier (33.9% accuracy)',
            'dosage_model': 'XGBoost Classifier (88.2% accuracy)'
        },
        'version': '1.0.0',
        'training_date': '2026-02-07'
    }


@router.get("/supported-diseases")
async def get_supported_diseases():
    """Get list of diseases the model can predict"""
    
    if ml_models is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    diseases = ml_models.disease_encoder.classes_.tolist()
    
    return {
        'diseases': diseases,
        'count': len(diseases),
        'description': 'Diseases the AI model can identify based on symptoms and vitals'
    }


@router.get("/supported-medicines")
async def get_supported_medicines():
    """Get list of medicines the model can recommend"""
    
    if ml_models is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    medicines = ml_models.medicine_encoder.classes_.tolist()
    
    return {
        'medicines': medicines,
        'count': len(medicines),
        'warning': 'Medicine recommendations are for reference only. Always consult a doctor.'
    }


# Health check
@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        'status': 'healthy',
        'service': 'Medical Prediction API',
        'models_loaded': ml_models is not None and ml_models._models_loaded
    }
