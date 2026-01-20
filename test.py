"""
MINIMAL TEST - Run this FIRST to verify Groq works
"""

import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

print("=" * 60)
print("TESTING GROQ CONNECTION")
print("=" * 60)

# Check API key
api_key = os.getenv("GROQ_API_KEY")
print(f"\n1. API Key: {api_key[:15] if api_key else 'NOT FOUND'}...")

if not api_key:
    print("\n❌ ERROR: No API key found!")
    print("\nFIX:")
    print("1. Create file named '.env' in project root")
    print("2. Add this line: GROQ_API_KEY=gsk_your_key_here")
    print("3. Get key from: https://console.groq.com/")
    exit()

# Test import
print("\n2. Testing import...")
try:
    from langchain_groq import ChatGroq
    print("✅ Import successful")
except ImportError as e:
    print(f"❌ Import failed: {e}")
    print("\nFIX: pip install langchain-groq")
    exit()

# Test API call
print("\n3. Testing API call...")
try:
    llm = ChatGroq(
        api_key=api_key,
        model_name="llama3.3",
        temperature=0.7
    )
    
    print("   Sending request...")
    response = llm.invoke("Say: Hello! I'm working!")
    
    print(f"\n✅ SUCCESS!")
    print(f"Response: {response.content}")
    print("\n" + "=" * 60)
    print("YOUR GROQ API IS WORKING!")
    print("You can now run: streamlit run frontend/app.py")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ API call failed!")
    print(f"Error: {str(e)}")
    print("\nPOSSIBLE FIXES:")
    print("1. Check API key is correct")
    print("2. Check internet connection")
    print("3. Try regenerating API key at console.groq.com")