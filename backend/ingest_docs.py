"""
Document Ingestion Script for MedIntel RAG System

Usage:
    python ingest_docs.py
    python ingest_docs.py --source /path/to/medical/docs
    python ingest_docs.py --file /path/to/single/document.pdf
"""

import os
import sys
import argparse
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rag_system.rag_engine import get_rag_engine


def ingest_directory(directory_path: str, rag_engine):
    """Ingest all documents from a directory"""
    print(f"\n📂 Ingesting documents from: {directory_path}")
    
    directory = Path(directory_path)
    if not directory.exists():
        print(f"❌ Error: Directory '{directory_path}' does not exist")
        return
    
    # Find all supported files
    supported_extensions = ['.txt', '.pdf']
    files = []
    for ext in supported_extensions:
        files.extend(directory.rglob(f"*{ext}"))
    
    if not files:
        print(f"⚠️  No supported files found in '{directory_path}'")
        print(f"   Supported formats: {', '.join(supported_extensions)}")
        return
    
    print(f"📄 Found {len(files)} document(s)")
    print("-" * 60)
    
    # Ingest each file
    success_count = 0
    for i, file_path in enumerate(files, 1):
        try:
            print(f"\n[{i}/{len(files)}] Processing: {file_path.name}")
            doc_id = rag_engine.ingest_document(str(file_path), doc_id=file_path.stem)
            print(f"   ✅ Successfully ingested as '{doc_id}'")
            success_count += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print(f"✨ Ingestion Complete!")
    print(f"   Success: {success_count}/{len(files)} documents")
    print(f"   Total chunks: {len(rag_engine.chunks)}")
    print(f"   Unique documents: {len(set(chunk['doc_id'] for chunk in rag_engine.chunks))}")
    
    # Save the index
    print("\n💾 Saving vector store...")
    rag_engine.save_index()
    print("   ✅ Index saved successfully")


def ingest_single_file(file_path: str, rag_engine):
    """Ingest a single document"""
    print(f"\n📄 Ingesting file: {file_path}")
    
    file = Path(file_path)
    if not file.exists():
        print(f"❌ Error: File '{file_path}' does not exist")
        return
    
    try:
        doc_id = rag_engine.ingest_document(str(file), doc_id=file.stem)
        print(f"✅ Successfully ingested as '{doc_id}'")
        print(f"   Total chunks: {len(rag_engine.chunks)}")
        
        # Save the index
        print("\n💾 Saving vector store...")
        rag_engine.save_index()
        print("   ✅ Index saved successfully")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def show_current_index(rag_engine):
    """Display current index statistics"""
    print("\n📊 Current Vector Store Statistics:")
    print("=" * 60)
    
    if not rag_engine.chunks:
        print("   ⚠️  Vector store is empty")
        print("   Use --source or --file to ingest documents")
    else:
        unique_docs = set(chunk['doc_id'] for chunk in rag_engine.chunks)
        print(f"   Total documents: {len(unique_docs)}")
        print(f"   Total chunks: {len(rag_engine.chunks)}")
        print(f"   Embedding dimension: 384")
        print("\n   Documents:")
        for doc_id in sorted(unique_docs):
            chunk_count = sum(1 for chunk in rag_engine.chunks if chunk['doc_id'] == doc_id)
            print(f"      - {doc_id}: {chunk_count} chunks")
    
    print("=" * 60)


def create_sample_documents():
    """Create sample medical documents for testing"""
    sample_dir = Path("backend/data/medical_docs/samples")
    sample_dir.mkdir(parents=True, exist_ok=True)
    
    samples = {
        "diabetes_basics.txt": """
Diabetes: Understanding Blood Sugar Management

What is Diabetes?
Diabetes is a chronic condition where the body cannot properly process glucose (blood sugar). 
There are two main types: Type 1 (autoimmune) and Type 2 (insulin resistance).

Normal Blood Sugar Ranges:
- Fasting: 70-100 mg/dL (normal)
- 2 hours after eating: Less than 140 mg/dL
- HbA1c: Below 5.7% (normal), 5.7-6.4% (prediabetes), 6.5%+ (diabetes)

Symptoms of High Blood Sugar:
- Frequent urination
- Increased thirst
- Blurred vision
- Fatigue
- Slow-healing wounds

Management Strategies:
1. Monitor blood sugar regularly
2. Follow a balanced diet (limit refined carbs, increase fiber)
3. Exercise regularly (150 minutes/week)
4. Take prescribed medications as directed
5. Manage stress levels

Lifestyle Tips:
- Choose whole grains over refined carbs
- Eat lean proteins and healthy fats
- Stay hydrated
- Get 7-9 hours of sleep
- Avoid sugary drinks

When to Seek Help:
Contact your doctor if blood sugar is consistently above 180 mg/dL or below 70 mg/dL.
        """,
        
        "hypertension_guide.txt": """
Hypertension (High Blood Pressure) Guide

Understanding Blood Pressure:
Blood pressure measures the force of blood against artery walls.
Reading format: Systolic/Diastolic (e.g., 120/80 mmHg)

Blood Pressure Categories:
- Normal: Less than 120/80 mmHg
- Elevated: 120-129/less than 80 mmHg
- Stage 1 Hypertension: 130-139/80-89 mmHg
- Stage 2 Hypertension: 140+/90+ mmHg
- Hypertensive Crisis: 180+/120+ mmHg (EMERGENCY)

Risk Factors:
- Age (risk increases with age)
- Family history
- Obesity
- Sedentary lifestyle
- High sodium diet
- Excessive alcohol
- Smoking
- Chronic stress

Lifestyle Modifications (DASH Diet):
1. Reduce sodium intake (less than 2,300 mg/day)
2. Increase potassium-rich foods (bananas, spinach, sweet potatoes)
3. Exercise regularly (30 minutes daily)
4. Maintain healthy weight
5. Limit alcohol consumption
6. Quit smoking
7. Manage stress through meditation or yoga

Common Medications (discuss with doctor):
- ACE inhibitors
- Beta-blockers
- Calcium channel blockers
- Diuretics

Monitoring:
- Check blood pressure at home regularly
- Keep a log of readings
- Report consistently high readings to your doctor

Complications of Untreated Hypertension:
- Heart disease
- Stroke
- Kidney damage
- Vision problems
        """,
        
        "cholesterol_facts.txt": """
Cholesterol: Understanding Your Lipid Panel

What is Cholesterol?
Cholesterol is a waxy substance in your blood. Your body needs it, but too much can clog arteries.

Lipid Panel Components:
1. Total Cholesterol: Less than 200 mg/dL (desirable)
2. LDL (Bad Cholesterol): Less than 100 mg/dL (optimal)
3. HDL (Good Cholesterol): 60+ mg/dL (protective)
4. Triglycerides: Less than 150 mg/dL (normal)

Understanding the Numbers:
- Total Cholesterol:
  * Below 200: Desirable
  * 200-239: Borderline high
  * 240+: High risk

- LDL Cholesterol:
  * Below 70: Optimal for heart disease patients
  * 70-99: Near optimal
  * 100-129: Above optimal
  * 130-159: Borderline high
  * 160+: High risk

- HDL Cholesterol:
  * Below 40 (men) or 50 (women): Increased risk
  * 60+: Protective against heart disease

Dietary Tips to Improve Cholesterol:
1. Increase fiber (oats, beans, apples)
2. Eat healthy fats (olive oil, avocados, nuts)
3. Choose omega-3 rich fish (salmon, mackerel)
4. Limit saturated fats (red meat, full-fat dairy)
5. Avoid trans fats (processed foods)
6. Add plant sterols (fortified foods)

Exercise Benefits:
- Raises HDL (good cholesterol)
- Lowers LDL and triglycerides
- Aim for 150 minutes/week of moderate activity

Medication Options (if lifestyle changes insufficient):
- Statins (most common)
- Bile acid sequestrants
- PCSK9 inhibitors
- Fibrates (for triglycerides)

Always consult your doctor before starting any treatment.
        """
    }
    
    print("\n📝 Creating sample medical documents...")
    for filename, content in samples.items():
        file_path = sample_dir / filename
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content.strip())
        print(f"   ✅ Created: {filename}")
    
    print(f"\n✨ Sample documents created in: {sample_dir}")
    return str(sample_dir)


def main():
    parser = argparse.ArgumentParser(description="Ingest medical documents into MedIntel RAG system")
    parser.add_argument("--source", type=str, help="Directory containing documents to ingest")
    parser.add_argument("--file", type=str, help="Single file to ingest")
    parser.add_argument("--create-samples", action="store_true", help="Create sample medical documents")
    parser.add_argument("--stats", action="store_true", help="Show current index statistics")
    
    args = parser.parse_args()
    
    # Initialize RAG engine
    print("🚀 Initializing RAG engine...")
    rag_engine = get_rag_engine()
    
    # Load existing index
    print("📂 Loading existing vector store...")
    rag_engine.load_index()
    if rag_engine.chunks:
        print(f"   ✅ Loaded {len(rag_engine.chunks)} existing chunks")
    else:
        print("   ℹ️  No existing index found (starting fresh)")
    
    # Handle commands
    if args.create_samples:
        sample_dir = create_sample_documents()
        print("\n❓ Would you like to ingest these samples now? (yes/no)")
        response = input("> ").strip().lower()
        if response in ['yes', 'y']:
            ingest_directory(sample_dir, rag_engine)
    
    elif args.stats:
        show_current_index(rag_engine)
    
    elif args.file:
        ingest_single_file(args.file, rag_engine)
    
    elif args.source:
        ingest_directory(args.source, rag_engine)
    
    else:
        # Default: ingest from data/medical_docs if exists
        default_dir = "backend/data/medical_docs"
        if os.path.exists(default_dir):
            ingest_directory(default_dir, rag_engine)
        else:
            print("\n❓ No documents found. Would you like to create sample documents? (yes/no)")
            response = input("> ").strip().lower()
            if response in ['yes', 'y']:
                sample_dir = create_sample_documents()
                print("\n❓ Ingest these samples now? (yes/no)")
                response2 = input("> ").strip().lower()
                if response2 in ['yes', 'y']:
                    ingest_directory(sample_dir, rag_engine)
            else:
                print("\nℹ️  Usage:")
                print("   python ingest_docs.py --create-samples")
                print("   python ingest_docs.py --source /path/to/docs")
                print("   python ingest_docs.py --file document.pdf")
                print("   python ingest_docs.py --stats")


if __name__ == "__main__":
    main()
