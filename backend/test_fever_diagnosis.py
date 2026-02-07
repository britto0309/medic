"""
Test script for Fever Diagnosis API
Demonstrates the interactive diagnosis flow
"""

import requests
import json

BASE_URL = "http://localhost:8000"
SESSION_ID = f"test_session_{int(1000000)}"

def start_diagnosis():
    """Start a new diagnosis session"""
    print("\n" + "="*60)
    print("🏥 FEVER DIAGNOSIS TEST")
    print("="*60 + "\n")
    
    # Start new session
    response = requests.post(
        f"{BASE_URL}/api/v1/fever/diagnose",
        json={"session_id": SESSION_ID, "start_new": True}
    )
    
    data = response.json()
    print(f"Doctor: {data['question']}")
    
    if data.get('options'):
        print("\nOptions:")
        for i, option in enumerate(data['options'], 1):
            print(f"  {i}. {option}")
    
    return data

def submit_answer(answer):
    """Submit an answer and get next question"""
    response = requests.post(
        f"{BASE_URL}/api/v1/fever/diagnose",
        json={"session_id": SESSION_ID, "user_response": answer}
    )
    
    data = response.json()
    
    if data['completed']:
        show_diagnosis(data['diagnosis'])
    else:
        print(f"\nDoctor: {data['question']}")
        
        if data.get('options'):
            print("\nOptions:")
            for i, option in enumerate(data['options'], 1):
                print(f"  {i}. {option}")
        
        print(f"\nProgress: {data['current_step']}/{data['total_steps']}")
    
    return data

def show_diagnosis(diagnosis):
    """Display the final diagnosis"""
    print("\n" + "="*60)
    print("📋 DIAGNOSIS RESULTS")
    print("="*60 + "\n")
    
    print(f"Condition: {diagnosis['condition']}")
    print(f"Severity: {diagnosis['severity']}")
    print(f"Duration: {diagnosis['expected_duration']}")
    print(f"Temperature: {diagnosis['temperature_reading']}")
    
    print("\n💊 Recommended Medicines:")
    for med in diagnosis['medicines']:
        print(f"  • {med['name']} - {med['dosage']}")
        if med.get('prescription'):
            print(f"    ⚠️ Requires prescription")
    
    print("\n🏠 Home Remedies:")
    for remedy in diagnosis['home_remedies']:
        print(f"  ✓ {remedy}")
    
    if diagnosis.get('urgent_care'):
        print(f"\n🚨 {diagnosis['urgent_care']}")
    
    print(f"\n👨‍⚕️ Doctor Consultation:\n{diagnosis['doctor_consultation']}")
    
    print(f"\n⚠️ {diagnosis['disclaimer']}")

def interactive_test():
    """Run an interactive test"""
    # Start
    start_diagnosis()
    
    # Simulated responses for testing
    test_responses = [
        "39.5",  # Temperature
        "2-4 days",  # Duration
        "Continuous high fever",  # Fever pattern
        "Cough (dry or wet), Body aches/muscle pain, Weakness/fatigue, Loss of taste/smell",  # Symptoms
        "Moderate - Need to rest",  # Severity
        "Yes, someone in my family had similar symptoms",  # Exposure
        "No pre-existing conditions"  # Medical history
    ]
    
    for i, answer in enumerate(test_responses, 1):
        print(f"\nYou: {answer}")
        result = submit_answer(answer)
        
        if result['completed']:
            break

def show_all_conditions():
    """Display all available conditions in the dataset"""
    print("\n" + "="*60)
    print("📚 AVAILABLE CONDITIONS IN DATASET")
    print("="*60 + "\n")
    
    response = requests.get(f"{BASE_URL}/api/v1/fever/conditions")
    conditions = response.json()['conditions']
    
    for condition in conditions:
        print(f"\n{condition['name']}")
        print(f"  Severity: {condition['severity']}")
        print(f"  Common symptoms: {', '.join(condition['common_symptoms'])}")

if __name__ == "__main__":
    try:
        # Test 1: Show all conditions
        show_all_conditions()
        
        # Test 2: Run interactive diagnosis
        print("\n" + "="*60)
        print("STARTING INTERACTIVE TEST (Simulated COVID-19 case)")
        print("="*60)
        interactive_test()
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to backend server.")
        print("Please make sure the backend is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Error: {e}")
