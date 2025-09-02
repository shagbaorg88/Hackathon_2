from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import json
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Initialize CORS
CORS(app)

# Simple in-memory storage (no database required)
flashcard_sets = []
next_set_id = 1

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate-flashcards', methods=['POST'])
def generate_flashcards():
    try:
        data = request.get_json()
        study_notes = data.get('study_notes')
        
        if not study_notes:
            return jsonify({'error': 'Study notes are required'}), 400
        
        # Generate simple questions from study notes
        questions = generate_simple_questions(study_notes)
        
        # Create flashcard set
        global next_set_id
        flashcard_set = {
            'id': next_set_id,
            'title': f"Generated Set - {len(flashcard_sets) + 1}",
            'description': "AI-generated flashcards from study notes",
            'flashcards': questions,
            'created_at': '2024-01-01T00:00:00'
        }
        
        flashcard_sets.append(flashcard_set)
        next_set_id += 1
        
        return jsonify({
            'success': True,
            'flashcard_set_id': flashcard_set['id'],
            'flashcards': questions
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/flashcard-sets', methods=['GET'])
def get_flashcard_sets():
    try:
        sets = []
        for set_data in flashcard_sets:
            sets.append({
                'id': set_data['id'],
                'title': set_data['title'],
                'description': set_data['description'],
                'created_at': set_data['created_at'],
                'flashcard_count': len(set_data['flashcards'])
            })
        return jsonify(sets)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/flashcard-sets/<int:set_id>/flashcards', methods=['GET'])
def get_flashcards(set_id):
    try:
        for set_data in flashcard_sets:
            if set_data['id'] == set_id:
                return jsonify(set_data['flashcards'])
        return jsonify({'error': 'Flashcard set not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_simple_questions(study_notes):
    """
    Generate simple questions from study notes
    """
    # Split notes into sentences and create basic questions
    sentences = study_notes.split('.')
    questions = []
    
    for i, sentence in enumerate(sentences[:5]):  # Take first 5 sentences
        sentence = sentence.strip()
        if sentence and len(sentence) > 10:  # Only use meaningful sentences
            # Create a simple question by asking "What is..." or "Define..."
            question = f"What is {sentence}?"
            answer = sentence
            questions.append({
                'id': i + 1,
                'question': question,
                'answer': answer
            })
    
    # If we don't have enough questions, create some generic ones
    while len(questions) < 3:
        questions.append({
            'id': len(questions) + 1,
            'question': f"Question {len(questions) + 1} about the study material?",
            'answer': f"Answer {len(questions) + 1} from the study notes."
        })
    
    return questions

if __name__ == '__main__':
    print("🎓 Starting AI Flashcard Generator...")
    print("🌐 Application will be available at: http://127.0.0.1:5000")
    print("📝 Paste study notes to generate interactive flashcards!")
    print()
    app.run(debug=True, host='127.0.0.1', port=5000)
