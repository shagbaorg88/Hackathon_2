#!/usr/bin/env python3
"""
Demo script for AI Flashcard Generator
This script demonstrates the application functionality.
"""

import time
import webbrowser

def main():
    print("🎓 AI Flashcard Generator - Demo")
    print("=" * 50)
    print()
    
    print("✅ Flask application is running!")
    print("🌐 Opening application in your browser...")
    print()
    
    # Wait a moment for the app to fully start
    time.sleep(2)
    
    # Open the application in the default browser
    try:
        webbrowser.open('http://127.0.0.1:5000')
        print("🚀 Application opened in your browser!")
        print()
        print("📝 Try these features:")
        print("   1. Paste study notes in the textarea")
        print("   2. Click 'Generate Flashcards'")
        print("   3. Use the interactive flashcards:")
        print("      - Click cards to flip them")
        print("      - Use arrow keys to navigate")
        print("      - Press Spacebar to flip")
        print("      - Press Ctrl+S to shuffle")
        print()
        print("🎯 Example study notes to try:")
        print("   'Photosynthesis is the process by which plants convert")
        print("   sunlight into energy. The main components are chlorophyll,")
        print("   carbon dioxide, and water. This process produces oxygen")
        print("   as a byproduct.'")
        print()
        print("🎉 Happy studying!")
        
    except Exception as e:
        print(f"❌ Could not open browser automatically: {e}")
        print("📱 Please manually open: http://127.0.0.1:5000")

if __name__ == "__main__":
    main()
