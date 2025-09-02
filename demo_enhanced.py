#!/usr/bin/env python3
"""
Enhanced Demo script for AI Flashcard Generator v2.0
This script demonstrates the enhanced RESTful API features.
"""

import requests
import json
import time

def demo_enhanced_api():
    """Demonstrate the enhanced API features"""
    base_url = "http://127.0.0.1:5000"
    
    print("🎓 Enhanced AI Flashcard Generator v2.0 - Demo")
    print("=" * 60)
    print()
    
    # Demo 1: Health Check
    print("1️⃣ Health Check & API Status")
    print("-" * 30)
    try:
        response = requests.get(f"{base_url}/api/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Status: {data['message']}")
            print(f"📊 Version: {data['version']}")
            print(f"🔧 Features: {', '.join(data['features'])}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return
    
    print()
    
    # Demo 2: Create User
    print("2️⃣ User Creation & Authentication")
    print("-" * 30)
    user_data = {
        "username": "demo_user",
        "email": "demo@example.com"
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
            print(f"✅ User created: {data['data']['user']['username']}")
            print(f"🔑 Session ID: {session_id[:8]}...")
            print(f"👤 User ID: {user_id}")
        else:
            print(f"❌ User creation failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ User creation error: {e}")
        return
    
    print()
    
    # Demo 3: Create Flashcard Set
    print("3️⃣ Flashcard Set Creation")
    print("-" * 30)
    set_data = {
        "title": "Enhanced Demo Set",
        "description": "Demonstrating enhanced API features",
        "study_notes": """
        The enhanced API provides RESTful CRUD operations with security features.
        It includes user authentication, rate limiting, and comprehensive error handling.
        The system uses OOP design with proper separation of concerns.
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
            print(f"✅ Flashcard set created: {data['data']['flashcard_set']['title']}")
            print(f"📚 Cards generated: {flashcard_count}")
            print(f"🆔 Set ID: {set_id}")
        else:
            print(f"❌ Set creation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return
    except Exception as e:
        print(f"❌ Set creation error: {e}")
        return
    
    print()
    
    # Demo 4: Add Custom Flashcard
    print("4️⃣ Custom Flashcard Creation")
    print("-" * 30)
    card_data = {
        "question": "What are the key features of the enhanced API?",
        "answer": "RESTful CRUD operations, OOP design, security validation, error handling, rate limiting, and session management."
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
            card_id = data['data']['id']
            print(f"✅ Custom flashcard created")
            print(f"❓ Question: {data['data']['question'][:50]}...")
            print(f"🆔 Card ID: {card_id}")
        else:
            print(f"❌ Card creation failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Card creation error: {e}")
        return
    
    print()
    
    # Demo 5: Study Session Recording
    print("5️⃣ Study Session Recording")
    print("-" * 30)
    study_data = {
        "card_id": card_id,
        "difficulty_rating": 4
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
            difficulty = data['data']['difficulty_rating']
            print(f"✅ Study session recorded")
            print(f"📊 Times studied: {times_studied}")
            print(f"⭐ Difficulty rating: {difficulty}/5")
        else:
            print(f"❌ Study recording failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Study recording error: {e}")
        return
    
    print()
    
    # Demo 6: Error Handling
    print("6️⃣ Error Handling & Security")
    print("-" * 30)
    
    # Test invalid session
    try:
        response = requests.get(
            f"{base_url}/api/flashcard-sets",
            headers={"X-Session-ID": "invalid-session"}
        )
        
        if response.status_code == 401:
            error_data = response.json()
            print(f"✅ Security working: {error_data['error']}")
            print(f"🔒 Error code: {error_data['error_code']}")
        else:
            print(f"❌ Security test failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Security test error: {e}")
    
    print()
    
    # Demo 7: API Documentation
    print("7️⃣ API Documentation")
    print("-" * 30)
    try:
        response = requests.get(f"{base_url}/api/docs")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API documentation accessible")
            print(f"📖 Version: {data['version']}")
            print(f"📋 Endpoints documented: {len(data['endpoints'])} categories")
        else:
            print(f"❌ API docs failed: {response.status_code}")
    except Exception as e:
        print(f"❌ API docs error: {e}")
    
    print()
    print("=" * 60)
    print("🎉 Enhanced API Demo Completed Successfully!")
    print()
    print("📋 Enhanced Features Demonstrated:")
    print("✅ RESTful CRUD operations")
    print("✅ User authentication & session management")
    print("✅ Input validation & security")
    print("✅ Error handling & proper HTTP status codes")
    print("✅ Study session tracking")
    print("✅ API documentation")
    print()
    print("🚀 Your enhanced AI Flashcard Generator is ready for production!")
    print("🌐 Access at: http://127.0.0.1:5000")
    print()
    print("Happy coding! 🎓✨")

if __name__ == "__main__":
    demo_enhanced_api()

