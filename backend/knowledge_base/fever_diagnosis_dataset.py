"""
Fever Diagnosis Dataset
Comprehensive dataset for fever diagnosis with symptoms, questions, and treatments
"""

FEVER_DIAGNOSIS_DATASET = {
    "common_cold": {
        "name": "Common Cold",
        "symptoms": ["mild fever", "runny nose", "sneezing", "sore throat", "cough", "body aches"],
        "temperature_range": {"min": 37.5, "max": 38.5, "unit": "°C"},
        "medicines": [
            {"name": "Paracetamol", "dosage": "500mg every 6 hours", "type": "fever reducer"},
            {"name": "Cetirizine", "dosage": "10mg once daily", "type": "antihistamine"},
            {"name": "Vitamin C", "dosage": "500mg twice daily", "type": "supplement"}
        ],
        "home_remedies": [
            "Drink plenty of warm fluids",
            "Rest adequately",
            "Gargle with warm salt water",
            "Steam inhalation"
        ],
        "severity": "mild",
        "duration": "3-7 days"
    },
    
    "influenza": {
        "name": "Influenza (Flu)",
        "symptoms": ["high fever", "severe body aches", "headache", "fatigue", "dry cough", "chills"],
        "temperature_range": {"min": 38.5, "max": 40.0, "unit": "°C"},
        "medicines": [
            {"name": "Paracetamol", "dosage": "650mg every 6 hours", "type": "fever reducer"},
            {"name": "Ibuprofen", "dosage": "400mg every 8 hours", "type": "pain reliever"},
            {"name": "Oseltamivir (Tamiflu)", "dosage": "75mg twice daily for 5 days", "type": "antiviral", "prescription": True}
        ],
        "home_remedies": [
            "Complete bed rest",
            "Drink warm soups and broths",
            "Humidify the room",
            "Avoid contact with others"
        ],
        "severity": "moderate",
        "duration": "5-10 days"
    },
    
    "viral_infection": {
        "name": "Viral Infection",
        "symptoms": ["fever", "weakness", "loss of appetite", "general malaise", "mild cough"],
        "temperature_range": {"min": 37.8, "max": 39.0, "unit": "°C"},
        "medicines": [
            {"name": "Paracetamol", "dosage": "500mg every 6 hours", "type": "fever reducer"},
            {"name": "Rest and hydration", "dosage": "continuous", "type": "supportive care"}
        ],
        "home_remedies": [
            "Adequate rest",
            "Drink plenty of water and ORS",
            "Light, nutritious meals",
            "Monitor temperature regularly"
        ],
        "severity": "mild",
        "duration": "3-5 days"
    },
    
    "bacterial_infection": {
        "name": "Bacterial Infection",
        "symptoms": ["persistent high fever", "localized pain", "swelling", "pus formation", "fatigue"],
        "temperature_range": {"min": 38.5, "max": 40.5, "unit": "°C"},
        "medicines": [
            {"name": "Amoxicillin", "dosage": "500mg three times daily", "type": "antibiotic", "prescription": True},
            {"name": "Paracetamol", "dosage": "650mg every 6 hours", "type": "fever reducer"},
            {"name": "Probiotics", "dosage": "Once daily", "type": "gut health"}
        ],
        "home_remedies": [
            "Complete the antibiotic course",
            "Rest adequately",
            "Maintain hygiene",
            "Eat yogurt to restore gut bacteria"
        ],
        "severity": "moderate to high",
        "duration": "7-14 days with treatment"
    },
    
    "dengue_fever": {
        "name": "Dengue Fever",
        "symptoms": ["high fever", "severe headache", "pain behind eyes", "joint pain", "muscle pain", "rash", "nausea"],
        "temperature_range": {"min": 39.0, "max": 41.0, "unit": "°C"},
        "medicines": [
            {"name": "Paracetamol ONLY", "dosage": "500mg every 6 hours", "type": "fever reducer"},
            {"name": "NO Aspirin or Ibuprofen", "dosage": "AVOID", "type": "warning"}
        ],
        "home_remedies": [
            "Drink plenty of fluids (water, coconut water, ORS)",
            "Papaya leaf juice for platelet count",
            "Complete bed rest",
            "Monitor platelet count daily"
        ],
        "severity": "high",
        "duration": "7-10 days",
        "warning": "URGENT: Requires immediate medical attention and monitoring"
    },
    
    "malaria": {
        "name": "Malaria",
        "symptoms": ["cyclic fever", "chills", "sweating", "headache", "nausea", "vomiting", "muscle pain"],
        "temperature_range": {"min": 38.5, "max": 41.0, "unit": "°C"},
        "medicines": [
            {"name": "Artemisinin-based combination therapy", "dosage": "As prescribed", "type": "antimalarial", "prescription": True},
            {"name": "Paracetamol", "dosage": "500mg every 6 hours", "type": "fever reducer"},
            {"name": "Chloroquine", "dosage": "As prescribed", "type": "antimalarial", "prescription": True}
        ],
        "home_remedies": [
            "Rest in a cool environment",
            "Drink plenty of fluids",
            "Use mosquito nets",
            "Take medicines on time"
        ],
        "severity": "high",
        "duration": "With treatment: 2-3 weeks",
        "warning": "URGENT: Requires immediate medical diagnosis and treatment"
    },
    
    "typhoid_fever": {
        "name": "Typhoid Fever",
        "symptoms": ["prolonged high fever", "weakness", "stomach pain", "headache", "loss of appetite", "constipation or diarrhea"],
        "temperature_range": {"min": 39.0, "max": 40.5, "unit": "°C"},
        "medicines": [
            {"name": "Ciprofloxacin", "dosage": "500mg twice daily", "type": "antibiotic", "prescription": True},
            {"name": "Azithromycin", "dosage": "As prescribed", "type": "antibiotic", "prescription": True},
            {"name": "Paracetamol", "dosage": "650mg every 6 hours", "type": "fever reducer"}
        ],
        "home_remedies": [
            "High-calorie liquid diet",
            "Drink boiled and cooled water",
            "Complete bed rest",
            "Maintain strict hygiene"
        ],
        "severity": "high",
        "duration": "2-4 weeks with treatment",
        "warning": "Requires medical diagnosis (Widal test) and antibiotic treatment"
    },
    
    "urinary_tract_infection": {
        "name": "Urinary Tract Infection (UTI)",
        "symptoms": ["fever", "burning sensation during urination", "frequent urination", "lower abdominal pain", "cloudy urine"],
        "temperature_range": {"min": 37.5, "max": 39.0, "unit": "°C"},
        "medicines": [
            {"name": "Nitrofurantoin", "dosage": "100mg twice daily", "type": "antibiotic", "prescription": True},
            {"name": "Paracetamol", "dosage": "500mg every 6 hours", "type": "pain reliever"},
            {"name": "Cranberry supplements", "dosage": "As directed", "type": "preventive"}
        ],
        "home_remedies": [
            "Drink 8-10 glasses of water daily",
            "Cranberry juice",
            "Avoid caffeine and alcohol",
            "Urinate frequently, don't hold"
        ],
        "severity": "moderate",
        "duration": "3-5 days with treatment"
    },
    
    "covid19": {
        "name": "COVID-19",
        "symptoms": ["fever", "dry cough", "fatigue", "loss of taste or smell", "body aches", "sore throat", "difficulty breathing"],
        "temperature_range": {"min": 37.5, "max": 39.5, "unit": "°C"},
        "medicines": [
            {"name": "Paracetamol", "dosage": "500mg every 6 hours", "type": "fever reducer"},
            {"name": "Vitamin D", "dosage": "60,000 IU weekly", "type": "supplement"},
            {"name": "Vitamin C", "dosage": "500mg twice daily", "type": "supplement"},
            {"name": "Zinc", "dosage": "50mg once daily", "type": "supplement"}
        ],
        "home_remedies": [
            "Complete isolation at home",
            "Monitor oxygen saturation (SpO2)",
            "Steam inhalation",
            "Drink warm water regularly",
            "Prone positioning if breathing difficulty"
        ],
        "severity": "mild to severe",
        "duration": "7-14 days for mild cases",
        "warning": "URGENT: Get tested immediately. Monitor oxygen levels. Seek emergency care if SpO2 < 94%"
    }
}

# Doctor's diagnostic questions flow
DIAGNOSTIC_QUESTIONS = [
    {
        "id": "temperature",
        "question": "What is your current body temperature? (in °C or °F)",
        "type": "numeric",
        "follow_up": True
    },
    {
        "id": "duration",
        "question": "How many days have you had the fever?",
        "type": "numeric",
        "options": ["Less than 2 days", "2-4 days", "5-7 days", "More than 7 days"]
    },
    {
        "id": "fever_pattern",
        "question": "How does your fever come and go?",
        "type": "choice",
        "options": ["Continuous high fever", "Comes and goes (cyclic)", "Only in evening", "Mild throughout the day"]
    },
    {
        "id": "primary_symptoms",
        "question": "Which of these symptoms are you experiencing? (You can select multiple)",
        "type": "multiple",
        "options": [
            "Runny nose/Cold",
            "Cough (dry or wet)",
            "Sore throat",
            "Body aches/muscle pain",
            "Severe headache",
            "Joint pain",
            "Weakness/fatigue",
            "Nausea/vomiting",
            "Diarrhea",
            "Loss of appetite",
            "Difficulty breathing",
            "Loss of taste/smell",
            "Rash on body",
            "Pain behind eyes",
            "Burning during urination"
        ]
    },
    {
        "id": "severity",
        "question": "How severe would you rate your condition?",
        "type": "choice",
        "options": ["Mild - Can do daily activities", "Moderate - Need to rest", "Severe - Cannot get out of bed"]
    },
    {
        "id": "exposure",
        "question": "Have you been exposed to anyone sick, or traveled recently?",
        "type": "text"
    },
    {
        "id": "existing_conditions",
        "question": "Do you have any existing medical conditions? (diabetes, BP, heart disease, etc.)",
        "type": "text"
    }
]

# Symptom to diagnosis mapping
SYMPTOM_DIAGNOSIS_MAP = {
    "runny nose": ["common_cold"],
    "sneezing": ["common_cold"],
    "severe body aches": ["influenza"],
    "chills": ["influenza", "malaria"],
    "cyclic fever": ["malaria"],
    "rash": ["dengue_fever"],
    "pain behind eyes": ["dengue_fever"],
    "joint pain": ["dengue_fever", "influenza"],
    "stomach pain": ["typhoid_fever"],
    "burning urination": ["urinary_tract_infection"],
    "loss of taste": ["covid19"],
    "loss of smell": ["covid19"],
    "difficulty breathing": ["covid19", "influenza"]
}
