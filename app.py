from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import requests
import json
from config import config

app = Flask(__name__)

# Load configuration
config_name = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[config_name])

# Initialize extensions
db = SQLAlchemy(app)
CORS(app)

# Hugging Face API configuration
HUGGING_FACE_API_URL = app.config['HUGGING_FACE_API_URL']
HUGGING_FACE_API_KEY = app.config['HUGGING_FACE_API_KEY']

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    flashcard_sets = db.relationship('FlashcardSet', backref='user', lazy=True)

class FlashcardSet(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    flashcards = db.relationship('Flashcard', backref='flashcard_set', lazy=True, cascade='all, delete-orphan')

class Flashcard(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    flashcard_set_id = db.Column(db.Integer, db.ForeignKey('flashcard_set.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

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
        
        # Call Hugging Face API to generate questions
        questions = generate_questions_from_notes(study_notes)
        
        # Create flashcard set
        flashcard_set = FlashcardSet(
            title=f"Generated Set - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            description="AI-generated flashcards from study notes",
            user_id=1  # Default user for now
        )
        db.session.add(flashcard_set)
        db.session.commit()
        
        # Create flashcards
        flashcards = []
        for qa in questions:
            flashcard = Flashcard(
                question=qa['question'],
                answer=qa['answer'],
                flashcard_set_id=flashcard_set.id
            )
            db.session.add(flashcard)
            flashcards.append({
                'id': flashcard.id,
                'question': flashcard.question,
                'answer': flashcard.answer
            })
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'flashcard_set_id': flashcard_set.id,
            'flashcards': flashcards
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/flashcard-sets', methods=['GET'])
def get_flashcard_sets():
    try:
        sets = FlashcardSet.query.all()
        return jsonify([{
            'id': set.id,
            'title': set.title,
            'description': set.description,
            'created_at': set.created_at.isoformat(),
            'flashcard_count': len(set.flashcards)
        } for set in sets])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/flashcard-sets/<int:set_id>/flashcards', methods=['GET'])
def get_flashcards(set_id):
    try:
        flashcard_set = FlashcardSet.query.get_or_404(set_id)
        flashcards = [{
            'id': card.id,
            'question': card.question,
            'answer': card.answer
        } for card in flashcard_set.flashcards]
        
        return jsonify(flashcards)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_questions_from_notes(study_notes):
    """
    Generate questions from study notes using Hugging Face API
    """
    if not HUGGING_FACE_API_KEY:
        # Fallback to simple question generation if no API key
        return generate_simple_questions(study_notes)
    
    try:
        headers = {
            "Authorization": f"Bearer {HUGGING_FACE_API_KEY}",
            "Content-Type": "application/json"
        }
        
        # Create a prompt for question generation
        prompt = f"""
        Based on the following study notes, generate 5 quiz questions with answers:
        
        {study_notes}
        
        Generate questions in this format:
        1. Question: [question text]
           Answer: [answer text]
        2. Question: [question text]
           Answer: [answer text]
        ...
        """
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_length": 500,
                "temperature": 0.7
            }
        }
        
        response = requests.post(HUGGING_FACE_API_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            # Parse the response to extract questions and answers
            return parse_qa_response(result[0]['generated_text'])
        else:
            # Fallback to simple generation
            return generate_simple_questions(study_notes)
            
    except Exception as e:
        print(f"Error calling Hugging Face API: {e}")
        return generate_simple_questions(study_notes)

def generate_simple_questions(study_notes):
    """
    Simple fallback question generation
    """
    # Split notes into sentences and create basic questions
    sentences = study_notes.split('.')
    questions = []
    
    for i, sentence in enumerate(sentences[:5]):  # Take first 5 sentences
        if sentence.strip():
            # Create a simple question by asking "What is..." or "Define..."
            question = f"What is {sentence.strip()}?"
            answer = sentence.strip()
            questions.append({
                'question': question,
                'answer': answer
            })
    
    return questions

def parse_qa_response(response_text):
    """
    Parse the response from Hugging Face API to extract Q&A pairs
    """
    questions = []
    lines = response_text.split('\n')
    
    current_question = None
    for line in lines:
        line = line.strip()
        if line.startswith('Question:') or line.startswith('Q:'):
            current_question = line.replace('Question:', '').replace('Q:', '').strip()
        elif line.startswith('Answer:') or line.startswith('A:') and current_question:
            answer = line.replace('Answer:', '').replace('A:', '').strip()
            questions.append({
                'question': current_question,
                'answer': answer
            })
            current_question = None
    
    return questions

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
