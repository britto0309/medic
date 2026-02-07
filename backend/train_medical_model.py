"""
Medical Decision Support System - ML Model Training Pipeline
==============================================================

DISCLAIMER: This model is for educational and decision-support purposes only.
It is NOT a substitute for professional medical diagnosis or treatment.
Always consult qualified healthcare professionals.

Dataset: Disease-Symptom-Treatment Dataset
Source: Kaggle / Custom Medical Dataset
Purpose: Predict appropriate medications and treatments based on symptoms and vitals
"""

import pandas as pd
import numpy as np
import pickle
import warnings
from pathlib import Path

# Machine Learning Libraries
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, 
    precision_score, 
    recall_score, 
    f1_score,
    classification_report,
    confusion_matrix
)
from sklearn.utils.class_weight import compute_class_weight

# Deep Learning (Optional)
try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("⚠️ XGBoost not available. Using RandomForest instead.")

warnings.filterwarnings('ignore')

# ============================================================================
# STEP 1: CREATE SYNTHETIC MEDICAL DATASET
# ============================================================================
# In production, replace this with real medical dataset from:
# - Kaggle Medical Datasets
# - UCI Machine Learning Repository
# - Public Health Databases
# ============================================================================

def create_medical_dataset():
    """
    Create a synthetic medical dataset for demonstration.
    In production, load from CSV or database.
    
    Dataset includes:
    - Symptoms (fever, cough, pain, etc.)
    - Vitals (temperature, blood pressure, heart rate)
    - Disease/Condition
    - Recommended medicine
    - Dosage schedule
    """
    
    np.random.seed(42)
    n_samples = 5000
    
    # Define disease-symptom-medicine mapping
    disease_profiles = {
        'Common Cold': {
            'symptoms': ['fever', 'runny nose', 'sneezing', 'sore throat'],
            'temp_range': (37.5, 38.5),
            'bp_range': (110, 130),
            'hr_range': (70, 90),
            'medicines': ['Paracetamol', 'Cetirizine', 'Vitamin C'],
            'dosage': '500mg every 6 hours'
        },
        'Influenza': {
            'symptoms': ['high fever', 'body aches', 'headache', 'fatigue', 'dry cough'],
            'temp_range': (38.5, 40.0),
            'bp_range': (105, 125),
            'hr_range': (75, 95),
            'medicines': ['Paracetamol', 'Ibuprofen', 'Oseltamivir'],
            'dosage': '650mg every 6 hours'
        },
        'Bacterial Infection': {
            'symptoms': ['persistent fever', 'localized pain', 'swelling', 'fatigue'],
            'temp_range': (38.5, 40.5),
            'bp_range': (100, 120),
            'hr_range': (80, 100),
            'medicines': ['Amoxicillin', 'Paracetamol', 'Probiotics'],
            'dosage': '500mg three times daily'
        },
        'Dengue Fever': {
            'symptoms': ['high fever', 'severe headache', 'joint pain', 'rash'],
            'temp_range': (39.0, 41.0),
            'bp_range': (90, 110),
            'hr_range': (85, 105),
            'medicines': ['Paracetamol ONLY', 'NO Aspirin'],
            'dosage': '500mg every 6 hours'
        },
        'Malaria': {
            'symptoms': ['cyclic fever', 'chills', 'sweating', 'headache'],
            'temp_range': (38.5, 41.0),
            'bp_range': (95, 115),
            'hr_range': (80, 100),
            'medicines': ['Artemisinin', 'Chloroquine', 'Paracetamol'],
            'dosage': 'As prescribed by doctor'
        },
        'COVID-19': {
            'symptoms': ['fever', 'dry cough', 'loss of taste', 'fatigue'],
            'temp_range': (37.5, 39.5),
            'bp_range': (100, 120),
            'hr_range': (75, 95),
            'medicines': ['Paracetamol', 'Vitamin D', 'Vitamin C', 'Zinc'],
            'dosage': '500mg every 6 hours'
        },
        'UTI': {
            'symptoms': ['burning urination', 'fever', 'abdominal pain'],
            'temp_range': (37.5, 39.0),
            'bp_range': (110, 130),
            'hr_range': (70, 90),
            'medicines': ['Nitrofurantoin', 'Paracetamol'],
            'dosage': '100mg twice daily'
        },
        'Typhoid': {
            'symptoms': ['prolonged fever', 'weakness', 'stomach pain'],
            'temp_range': (39.0, 40.5),
            'bp_range': (95, 115),
            'hr_range': (65, 85),
            'medicines': ['Ciprofloxacin', 'Azithromycin', 'Paracetamol'],
            'dosage': '500mg twice daily'
        }
    }
    
    # Generate dataset
    data = []
    
    for _ in range(n_samples):
        # Random disease
        disease = np.random.choice(list(disease_profiles.keys()))
        profile = disease_profiles[disease]
        
        # Generate vitals with noise
        temperature = np.random.uniform(*profile['temp_range']) + np.random.normal(0, 0.2)
        bp_systolic = np.random.uniform(*profile['bp_range']) + np.random.normal(0, 5)
        bp_diastolic = bp_systolic - np.random.uniform(30, 50)
        heart_rate = np.random.uniform(*profile['hr_range']) + np.random.normal(0, 3)
        
        # Select random symptoms (2-4 symptoms)
        num_symptoms = np.random.randint(2, min(5, len(profile['symptoms']) + 1))
        symptoms = np.random.choice(profile['symptoms'], num_symptoms, replace=False)
        
        # Select primary medicine
        medicine = np.random.choice(profile['medicines'])
        
        # Create record
        record = {
            'temperature': round(temperature, 1),
            'bp_systolic': round(bp_systolic, 0),
            'bp_diastolic': round(bp_diastolic, 0),
            'heart_rate': round(heart_rate, 0),
            'has_fever': 1 if temperature >= 37.5 else 0,
            'has_cough': 1 if any('cough' in s for s in symptoms) else 0,
            'has_body_ache': 1 if any('ache' in s for s in symptoms) else 0,
            'has_headache': 1 if any('headache' in s for s in symptoms) else 0,
            'has_fatigue': 1 if any('fatigue' in s or 'weakness' in s for s in symptoms) else 0,
            'has_rash': 1 if any('rash' in s for s in symptoms) else 0,
            'has_pain': 1 if any('pain' in s for s in symptoms) else 0,
            'symptom_count': len(symptoms),
            'disease': disease,
            'medicine': medicine,
            'dosage_schedule': profile['dosage']
        }
        
        data.append(record)
    
    df = pd.DataFrame(data)
    return df


# ============================================================================
# STEP 2: DATA PREPROCESSING
# ============================================================================

def preprocess_data(df):
    """
    Preprocess the medical dataset:
    - Handle missing values
    - Encode categorical variables
    - Scale numerical features
    - Remove duplicates
    """
    
    print("\n" + "="*60)
    print("STEP 2: DATA PREPROCESSING")
    print("="*60)
    
    # Check for missing values
    print(f"\n📊 Missing values:\n{df.isnull().sum()}")
    
    # Remove duplicates
    original_size = len(df)
    df = df.drop_duplicates()
    print(f"\n🔍 Removed {original_size - len(df)} duplicate records")
    
    # Handle missing values (fill with median for numerical, mode for categorical)
    for col in df.columns:
        if df[col].dtype in ['float64', 'int64']:
            df[col].fillna(df[col].median(), inplace=True)
        else:
            df[col].fillna(df[col].mode()[0], inplace=True)
    
    # Separate features and targets
    feature_cols = ['temperature', 'bp_systolic', 'bp_diastolic', 'heart_rate',
                    'has_fever', 'has_cough', 'has_body_ache', 'has_headache',
                    'has_fatigue', 'has_rash', 'has_pain', 'symptom_count']
    
    X = df[feature_cols].copy()
    
    # Target variables
    y_disease = df['disease'].copy()
    y_medicine = df['medicine'].copy()
    y_dosage = df['dosage_schedule'].copy()
    
    # Encode categorical targets
    le_disease = LabelEncoder()
    le_medicine = LabelEncoder()
    le_dosage = LabelEncoder()
    
    y_disease_encoded = le_disease.fit_transform(y_disease)
    y_medicine_encoded = le_medicine.fit_transform(y_medicine)
    y_dosage_encoded = le_dosage.fit_transform(y_dosage)
    
    # Scale numerical features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled = pd.DataFrame(X_scaled, columns=feature_cols)
    
    print(f"\n✅ Preprocessing complete!")
    print(f"   Features shape: {X_scaled.shape}")
    print(f"   Target classes - Disease: {len(le_disease.classes_)}")
    print(f"   Target classes - Medicine: {len(le_medicine.classes_)}")
    print(f"   Target classes - Dosage: {len(le_dosage.classes_)}")
    
    return X_scaled, y_disease_encoded, y_medicine_encoded, y_dosage_encoded, le_disease, le_medicine, le_dosage, scaler


# ============================================================================
# STEP 3: TRAIN-TEST SPLIT
# ============================================================================

def split_dataset(X, y_disease, y_medicine, y_dosage):
    """
    Split dataset into training, validation, and test sets
    """
    
    print("\n" + "="*60)
    print("STEP 3: TRAIN-VALIDATION-TEST SPLIT")
    print("="*60)
    
    # First split: 80% train+val, 20% test
    X_temp, X_test, y_disease_temp, y_disease_test, y_medicine_temp, y_medicine_test, y_dosage_temp, y_dosage_test = train_test_split(
        X, y_disease, y_medicine, y_dosage,
        test_size=0.2,
        random_state=42,
        stratify=y_disease
    )
    
    # Second split: 75% train, 25% val (of the 80%)
    X_train, X_val, y_disease_train, y_disease_val, y_medicine_train, y_medicine_val, y_dosage_train, y_dosage_val = train_test_split(
        X_temp, y_disease_temp, y_medicine_temp, y_dosage_temp,
        test_size=0.25,
        random_state=42,
        stratify=y_disease_temp
    )
    
    print(f"\n📊 Dataset splits:")
    print(f"   Training set: {len(X_train)} samples ({len(X_train)/len(X)*100:.1f}%)")
    print(f"   Validation set: {len(X_val)} samples ({len(X_val)/len(X)*100:.1f}%)")
    print(f"   Test set: {len(X_test)} samples ({len(X_test)/len(X)*100:.1f}%)")
    
    return X_train, X_val, X_test, y_disease_train, y_disease_val, y_disease_test, y_medicine_train, y_medicine_val, y_medicine_test, y_dosage_train, y_dosage_val, y_dosage_test


# ============================================================================
# STEP 4: MODEL TRAINING
# ============================================================================

def train_model(X_train, y_train, X_val, y_val, model_name="disease"):
    """
    Train a machine learning model with hyperparameter tuning
    """
    
    print(f"\n{'='*60}")
    print(f"STEP 4: TRAINING {model_name.upper()} PREDICTION MODEL")
    print("="*60)
    
    # Handle class imbalance
    classes = np.unique(y_train)
    class_weights = compute_class_weight('balanced', classes=classes, y=y_train)
    class_weight_dict = dict(zip(classes, class_weights))
    
    print(f"\n⚖️ Using class balancing for {len(classes)} classes")
    
    # Choose best available model
    if XGBOOST_AVAILABLE:
        print("\n🚀 Training XGBoost Classifier...")
        model = XGBClassifier(
            random_state=42,
            n_estimators=200,
            max_depth=8,
            learning_rate=0.1,
            eval_metric='mlogloss',
            use_label_encoder=False
        )
    else:
        print("\n🌲 Training Random Forest Classifier...")
        model = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1
        )
    
    # Train model
    model.fit(X_train, y_train)
    
    # Validate on validation set
    y_val_pred = model.predict(X_val)
    
    # Calculate metrics
    accuracy = accuracy_score(y_val, y_val_pred)
    precision = precision_score(y_val, y_val_pred, average='weighted', zero_division=0)
    recall = recall_score(y_val, y_val_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_val, y_val_pred, average='weighted', zero_division=0)
    
    print(f"\n📈 Validation Metrics for {model_name}:")
    print(f"   Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"   Precision: {precision:.4f}")
    print(f"   Recall:    {recall:.4f}")
    print(f"   F1-Score:  {f1:.4f}")
    
    # Cross-validation
    print(f"\n🔄 Performing 5-fold cross-validation...")
    cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='accuracy')
    print(f"   CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std()*2:.4f})")
    
    return model


# ============================================================================
# STEP 5: MODEL EVALUATION
# ============================================================================

def evaluate_model(model, X_test, y_test, label_encoder, model_name="Model"):
    """
    Comprehensive model evaluation on test set
    """
    
    print(f"\n{'='*60}")
    print(f"STEP 5: EVALUATING {model_name.upper()}")
    print("="*60)
    
    # Predictions
    y_pred = model.predict(X_test)
    
    # Metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
    
    print(f"\n🎯 Test Set Performance:")
    print(f"   Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"   Precision: {precision:.4f}")
    print(f"   Recall:    {recall:.4f}")
    print(f"   F1-Score:  {f1:.4f}")
    
    # Classification report
    print(f"\n📋 Classification Report:")
    print(classification_report(y_test, y_pred, 
                                target_names=label_encoder.classes_,
                                zero_division=0))
    
    return {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1
    }


# ============================================================================
# STEP 6: SAVE MODELS
# ============================================================================

def save_models(models, encoders, scaler, output_dir='backend/models'):
    """
    Save trained models, encoders, and scaler for deployment
    """
    
    print("\n" + "="*60)
    print("STEP 6: SAVING MODELS FOR DEPLOYMENT")
    print("="*60)
    
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Save each model
    model_files = {
        'disease_model.pkl': models['disease'],
        'medicine_model.pkl': models['medicine'],
        'dosage_model.pkl': models['dosage'],
        'disease_encoder.pkl': encoders['disease'],
        'medicine_encoder.pkl': encoders['medicine'],
        'dosage_encoder.pkl': encoders['dosage'],
        'feature_scaler.pkl': scaler
    }
    
    for filename, obj in model_files.items():
        filepath = output_path / filename
        with open(filepath, 'wb') as f:
            pickle.dump(obj, f)
        print(f"   ✅ Saved: {filepath}")
    
    print(f"\n🎉 All models saved successfully to {output_dir}/")


# ============================================================================
# STEP 7: MODEL INFERENCE (Testing)
# ============================================================================

def predict_treatment(patient_data, models, encoders, scaler):
    """
    Predict disease, medicine, and dosage for a patient
    
    Example patient_data:
    {
        'temperature': 39.5,
        'bp_systolic': 120,
        'bp_diastolic': 80,
        'heart_rate': 85,
        'has_fever': 1,
        'has_cough': 1,
        'has_body_ache': 1,
        'has_headache': 1,
        'has_fatigue': 1,
        'has_rash': 0,
        'has_pain': 0,
        'symptom_count': 4
    }
    """
    
    # Convert to DataFrame
    df = pd.DataFrame([patient_data])
    
    # Scale features
    X_scaled = scaler.transform(df)
    
    # Predictions
    disease_pred = models['disease'].predict(X_scaled)[0]
    medicine_pred = models['medicine'].predict(X_scaled)[0]
    dosage_pred = models['dosage'].predict(X_scaled)[0]
    
    # Get probabilities
    disease_proba = models['disease'].predict_proba(X_scaled)[0]
    medicine_proba = models['medicine'].predict_proba(X_scaled)[0]
    
    # Decode predictions
    disease = encoders['disease'].inverse_transform([disease_pred])[0]
    medicine = encoders['medicine'].inverse_transform([medicine_pred])[0]
    dosage = encoders['dosage'].inverse_transform([dosage_pred])[0]
    
    # Get confidence
    disease_confidence = disease_proba[disease_pred]
    medicine_confidence = medicine_proba[medicine_pred]
    
    return {
        'disease': disease,
        'disease_confidence': float(disease_confidence),
        'medicine': medicine,
        'medicine_confidence': float(medicine_confidence),
        'dosage': dosage,
        'warning': '⚠️ This is AI-based prediction. Consult a qualified doctor for proper diagnosis.'
    }


# ============================================================================
# MAIN TRAINING PIPELINE
# ============================================================================

def main():
    """
    Complete training pipeline
    """
    
    print("\n" + "="*60)
    print("🏥 MEDICAL DECISION SUPPORT SYSTEM - ML TRAINING PIPELINE")
    print("="*60)
    print("\n⚠️  DISCLAIMER: For educational and decision-support only.")
    print("    NOT a substitute for professional medical advice.\n")
    
    # Step 1: Load/Create Dataset
    print("\n" + "="*60)
    print("STEP 1: LOADING MEDICAL DATASET")
    print("="*60)
    print("\n📂 Creating synthetic medical dataset...")
    print("   In production, replace with real dataset from:")
    print("   - Kaggle Medical Datasets")
    print("   - UCI ML Repository")
    print("   - Public Health Databases")
    
    df = create_medical_dataset()
    print(f"\n✅ Dataset created: {len(df)} records")
    print(f"\n📊 Dataset preview:")
    print(df.head())
    print(f"\n📈 Dataset statistics:")
    print(df.describe())
    
    # Step 2: Preprocessing
    X, y_disease, y_medicine, y_dosage, le_disease, le_medicine, le_dosage, scaler = preprocess_data(df)
    
    # Step 3: Split dataset
    X_train, X_val, X_test, y_disease_train, y_disease_val, y_disease_test, y_medicine_train, y_medicine_val, y_medicine_test, y_dosage_train, y_dosage_val, y_dosage_test = split_dataset(
        X, y_disease, y_medicine, y_dosage
    )
    
    # Step 4 & 5: Train and evaluate models
    disease_model = train_model(X_train, y_disease_train, X_val, y_disease_val, "disease")
    medicine_model = train_model(X_train, y_medicine_train, X_val, y_medicine_val, "medicine")
    dosage_model = train_model(X_train, y_dosage_train, X_val, y_dosage_val, "dosage")
    
    # Evaluate on test set
    disease_metrics = evaluate_model(disease_model, X_test, y_disease_test, le_disease, "Disease Prediction")
    medicine_metrics = evaluate_model(medicine_model, X_test, y_medicine_test, le_medicine, "Medicine Prediction")
    dosage_metrics = evaluate_model(dosage_model, X_test, y_dosage_test, le_dosage, "Dosage Prediction")
    
    # Step 6: Save models
    models = {
        'disease': disease_model,
        'medicine': medicine_model,
        'dosage': dosage_model
    }
    
    encoders = {
        'disease': le_disease,
        'medicine': le_medicine,
        'dosage': le_dosage
    }
    
    save_models(models, encoders, scaler)
    
    # Step 7: Test prediction
    print("\n" + "="*60)
    print("STEP 7: TESTING MODEL INFERENCE")
    print("="*60)
    
    test_patient = {
        'temperature': 39.5,
        'bp_systolic': 120,
        'bp_diastolic': 75,
        'heart_rate': 88,
        'has_fever': 1,
        'has_cough': 1,
        'has_body_ache': 1,
        'has_headache': 1,
        'has_fatigue': 1,
        'has_rash': 0,
        'has_pain': 0,
        'symptom_count': 5
    }
    
    print(f"\n🧪 Test Patient Data:")
    for key, value in test_patient.items():
        print(f"   {key}: {value}")
    
    prediction = predict_treatment(test_patient, models, encoders, scaler)
    
    print(f"\n🎯 Prediction Results:")
    print(f"   Disease: {prediction['disease']} (Confidence: {prediction['disease_confidence']:.2%})")
    print(f"   Medicine: {prediction['medicine']} (Confidence: {prediction['medicine_confidence']:.2%})")
    print(f"   Dosage: {prediction['dosage']}")
    print(f"\n   {prediction['warning']}")
    
    # Summary
    print("\n" + "="*60)
    print("✅ TRAINING PIPELINE COMPLETE!")
    print("="*60)
    print(f"\n📊 Final Model Performance Summary:")
    print(f"   Disease Prediction:  {disease_metrics['accuracy']*100:.2f}% accuracy")
    print(f"   Medicine Prediction: {medicine_metrics['accuracy']*100:.2f}% accuracy")
    print(f"   Dosage Prediction:   {dosage_metrics['accuracy']*100:.2f}% accuracy")
    print(f"\n💾 Models saved to: backend/models/")
    print(f"\n🚀 Ready for deployment in MedIntel API!")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
