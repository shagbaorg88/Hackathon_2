#!/usr/bin/env python3
"""
Test script for AI Flashcard Generator
This script tests the basic functionality of the Flask application.
"""

import requests
import json
import time

def test_flask_app():
    """Test the Flask application endpoints"""
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing AI Flashcard Generator...")
    print("=" * 50)
    
    # Test 1: Check if the app is running
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Main page is accessible")
        else:
            print(f"❌ Main page returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Flask app. Make sure it's running on http://localhost:5000")
        return False
    
    # Test 2: Test flashcard generation
    print("\n📝 Testing flashcard generation...")
    test_notes = """
    Photosynthesis is the process by which plants convert sunlight into energy. 
    The main components are chlorophyll, carbon dioxide, and water. 
    This process produces oxygen as a byproduct. 
    Plants use this energy to grow and survive.
    """
    
    try:
        response = requests.post(
            f"{base_url}/api/generate-flashcards",
            json={"study_notes": test_notes},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"✅ Generated {len(data['flashcards'])} flashcards")
                print(f"   Set ID: {data['flashcard_set_id']}")
                
                # Display first flashcard
                if data['flashcards']:
                    first_card = data['flashcards'][0]
                    print(f"   Sample Q: {first_card['question'][:50]}...")
                    print(f"   Sample A: {first_card['answer'][:50]}...")
            else:
                print(f"❌ Flashcard generation failed: {data.get('error')}")
                return False
        else:
            print(f"❌ Flashcard generation returned status code: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing flashcard generation: {e}")
        return False
    
    # Test 3: Test getting flashcard sets
    print("\n📚 Testing flashcard sets retrieval...")
    try:
        response = requests.get(f"{base_url}/api/flashcard-sets")
        
        if response.status_code == 200:
            sets = response.json()
            print(f"✅ Retrieved {len(sets)} flashcard sets")
            
            if sets:
                # Test getting flashcards from the first set
                first_set = sets[0]
                print(f"   Testing set: {first_set['title']}")
                
                response = requests.get(f"{base_url}/api/flashcard-sets/{first_set['id']}/flashcards")
                if response.status_code == 200:
                    flashcards = response.json()
                    print(f"   ✅ Retrieved {len(flashcards)} flashcards from set")
                else:
                    print(f"   ❌ Failed to get flashcards from set: {response.status_code}")
            else:
                print("   ℹ️  No flashcard sets found (this is normal for a fresh installation)")
        else:
            print(f"❌ Flashcard sets retrieval returned status code: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing flashcard sets: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 All tests passed! The application is working correctly.")
    print("\n📋 Next steps:")
    print("1. Open http://localhost:5000 in your browser")
    print("2. Try generating flashcards with your own study notes")
    print("3. Use the interactive features like card flipping and navigation")
    print("\nHappy studying! 🎓")
    
    return True

if __name__ == "__main__":
    test_flask_app()
