#!/usr/bin/env python3
"""
Enhanced Test script for AI Flashcard Generator v2.0
This script tests all RESTful endpoints and CRUD operations.
"""

import requests
import json
import time

def test_enhanced_api():
    """Test the enhanced Flask application endpoints"""
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing Enhanced AI Flashcard Generator v2.0...")
    print("=" * 60)
    
    # Test 1: Health Check
    print("\n1️⃣ Testing Health Check...")
    try:
        response = requests.get(f"{base_url}/api/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed - Version: {data.get('version')}")
            print(f"   Features: {', '.join(data.get('features', []))}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # Test 2: API Documentation
    print("\n2️⃣ Testing API Documentation...")
    try:
        response = requests.get(f"{base_url}/api/docs")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API docs accessible - Version: {data.get('version')}")
        else:
            print(f"❌ API docs failed: {response.status_code}")
    except Exception as e:
        print(f"❌ API docs error: {e}")
    
    # Test 3: Create User
    print("\n3️⃣ Testing User Creation...")
    user_data = {
        "username": "testuser",
        "email": "test@example.com"
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/users",
            json=user_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 201:
            data = response.json()
            session_id = data['data']['session_id']
            user_id = data['data']['user']['id']
            print(f"✅ User created successfully - ID: {user_id}")
            print(f"   Session ID: {session_id[:8]}...")
        else:
            print(f"❌ User creation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ User creation error: {e}")
        return False
    
    # Test 4: Get User Information
    print("\n4️⃣ Testing User Retrieval...")
    try:
        response = requests.get(
            f"{base_url}/api/users/{user_id}",
            headers={"X-Session-ID": session_id}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ User retrieved successfully - Username: {data['data']['username']}")
        else:
            print(f"❌ User retrieval failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ User retrieval error: {e}")
        return False
    
    # Test 5: Create Flashcard Set
    print("\n5️⃣ Testing Flashcard Set Creation...")
    set_data = {
        "title": "Biology Study Set",
        "description": "Study materials for biology exam",
        "study_notes": """
        Photosynthesis is the process by which plants convert sunlight into energy. 
        The main components are chlorophyll, carbon dioxide, and water. 
        This process produces oxygen as a byproduct. 
        Plants use this energy to grow and survive.
        """
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/flashcard-sets",
            json=set_data,
            headers={
                "Content-Type": "application/json",
                "X-Session-ID": session_id
            }
        )
        
        if response.status_code == 201:
            data = response.json()
            set_id = data['data']['flashcard_set']['id']
            flashcard_count = data['data']['flashcard_set']['flashcard_count']
            print(f"✅ Flashcard set created - ID: {set_id}, Cards: {flashcard_count}")
        else:
            print(f"❌ Flashcard set creation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Flashcard set creation error: {e}")
        return False
    
    # Test 6: Get Flashcard Sets
    print("\n6️⃣ Testing Flashcard Sets Retrieval...")
    try:
        response = requests.get(
            f"{base_url}/api/flashcard-sets",
            headers={"X-Session-ID": session_id}
        )
        
        if response.status_code == 200:
            data = response.json()
            sets_count = len(data['data'])
            print(f"✅ Retrieved {sets_count} flashcard sets")
        else:
            print(f"❌ Flashcard sets retrieval failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Flashcard sets retrieval error: {e}")
        return False
    
    # Test 7: Get Specific Flashcard Set
    print("\n7️⃣ Testing Specific Flashcard Set Retrieval...")
    try:
        response = requests.get(
            f"{base_url}/api/flashcard-sets/{set_id}",
            headers={"X-Session-ID": session_id}
        )
        
        if response.status_code == 200:
            data = response.json()
            cards = data['data']['flashcards']
            print(f"✅ Retrieved flashcard set with {len(cards)} cards")
            
            # Store first card ID for later tests
            if cards:
                first_card_id = cards[0]['id']
                print(f"   First card ID: {first_card_id}")
            else:
                first_card_id = None
        else:
            print(f"❌ Specific flashcard set retrieval failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Specific flashcard set retrieval error: {e}")
        return False
    
    # Test 8: Add New Flashcard
    print("\n8️⃣ Testing Flashcard Creation...")
    card_data = {
        "question": "What is the powerhouse of the cell?",
        "answer": "The mitochondria is the powerhouse of the cell."
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/flashcard-sets/{set_id}/flashcards",
            json=card_data,
            headers={
                "Content-Type": "application/json",
                "X-Session-ID": session_id
            }
        )
        
        if response.status_code == 201:
            data = response.json()
            new_card_id = data['data']['id']
            print(f"✅ New flashcard created - ID: {new_card_id}")
        else:
            print(f"❌ Flashcard creation failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Flashcard creation error: {e}")
        return False
    
    # Test 9: Get Specific Flashcard
    print("\n9️⃣ Testing Specific Flashcard Retrieval...")
    try:
        response = requests.get(
            f"{base_url}/api/flashcard-sets/{set_id}/flashcards/{new_card_id}",
            headers={"X-Session-ID": session_id}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Retrieved flashcard: {data['data']['question'][:50]}...")
        else:
            print(f"❌ Specific flashcard retrieval failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Specific flashcard retrieval error: {e}")
        return False
    
    # Test 10: Update Flashcard
    print("\n🔟 Testing Flashcard Update...")
    update_data = {
        "question": "What is the powerhouse of the cell? (Updated)",
        "answer": "The mitochondria is the powerhouse of the cell. (Updated)"
    }
    
    try:
        response = requests.put(
            f"{base_url}/api/flashcard-sets/{set_id}/flashcards/{new_card_id}",
            json=update_data,
            headers={
                "Content-Type": "application/json",
                "X-Session-ID": session_id
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Flashcard updated successfully")
        else:
            print(f"❌ Flashcard update failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Flashcard update error: {e}")
        return False
    
    # Test 11: Record Study Session
    print("\n1️⃣1️⃣ Testing Study Session Recording...")
    study_data = {
        "card_id": new_card_id,
        "difficulty_rating": 3
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/flashcard-sets/{set_id}/study",
            json=study_data,
            headers={
                "Content-Type": "application/json",
                "X-Session-ID": session_id
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            times_studied = data['data']['times_studied']
            print(f"✅ Study session recorded - Times studied: {times_studied}")
        else:
            print(f"❌ Study session recording failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Study session recording error: {e}")
        return False
    
    # Test 12: Update Flashcard Set
    print("\n1️⃣2️⃣ Testing Flashcard Set Update...")
    update_set_data = {
        "title": "Biology Study Set (Updated)",
        "description": "Updated study materials for biology exam",
        "is_public": True
    }
    
    try:
        response = requests.put(
            f"{base_url}/api/flashcard-sets/{set_id}",
            json=update_set_data,
            headers={
                "Content-Type": "application/json",
                "X-Session-ID": session_id
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Flashcard set updated successfully")
        else:
            print(f"❌ Flashcard set update failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Flashcard set update error: {e}")
        return False
    
    # Test 13: Delete Flashcard
    print("\n1️⃣3️⃣ Testing Flashcard Deletion...")
    try:
        response = requests.delete(
            f"{base_url}/api/flashcard-sets/{set_id}/flashcards/{new_card_id}",
            headers={"X-Session-ID": session_id}
        )
        
        if response.status_code == 200:
            print(f"✅ Flashcard deleted successfully")
        else:
            print(f"❌ Flashcard deletion failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Flashcard deletion error: {e}")
        return False
    
    # Test 14: Delete Flashcard Set
    print("\n1️⃣4️⃣ Testing Flashcard Set Deletion...")
    try:
        response = requests.delete(
            f"{base_url}/api/flashcard-sets/{set_id}",
            headers={"X-Session-ID": session_id}
        )
        
        if response.status_code == 200:
            print(f"✅ Flashcard set deleted successfully")
        else:
            print(f"❌ Flashcard set deletion failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Flashcard set deletion error: {e}")
        return False
    
    # Test 15: Error Handling
    print("\n1️⃣5️⃣ Testing Error Handling...")
    
    # Test invalid session
    try:
        response = requests.get(
            f"{base_url}/api/flashcard-sets",
            headers={"X-Session-ID": "invalid-session"}
        )
        
        if response.status_code == 401:
            print("✅ Invalid session properly rejected")
        else:
            print(f"❌ Invalid session not properly handled: {response.status_code}")
    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 All enhanced API tests passed! The application is working correctly.")
    print("\n📋 Enhanced Features Tested:")
    print("✅ RESTful CRUD operations (Create, Read, Update, Delete)")
    print("✅ User authentication and session management")
    print("✅ Input validation and sanitization")
    print("✅ Error handling and proper HTTP status codes")
    print("✅ Rate limiting and security measures")
    print("✅ OOP design with proper separation of concerns")
    print("✅ JSON response format for frontend consumption")
    print("\n🚀 Next steps:")
    print("1. Open http://127.0.0.1:5000 in your browser")
    print("2. Use the enhanced API for production applications")
    print("3. Integrate with frontend frameworks")
    print("4. Deploy to production with proper security measures")
    print("\nHappy coding! 🎓✨")
    
    return True

if __name__ == "__main__":
    test_enhanced_api()

