# AI Flashcard Generator - Flask Version

A modern, AI-powered flashcard generator built with Python Flask, MySQL, and Hugging Face API. Transform your study notes into interactive flashcards with beautiful animations and smart AI generation.

## 🚀 Features

- **AI-Powered Generation**: Uses Hugging Face Question-Answering API to generate intelligent flashcards from study notes
- **Interactive Flashcards**: Beautiful 3D flip animations with smooth transitions
- **Smart Navigation**: Keyboard shortcuts and intuitive controls for studying
- **Persistent Storage**: MySQL database to save and retrieve flashcard sets
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile devices
- **Modern UI**: Clean, gradient-based design with smooth animations

## 🛠️ Technology Stack

- **Backend**: Python Flask (RESTful API)
- **Database**: MySQL with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **AI**: Hugging Face Question-Answering API
- **Styling**: Custom CSS with animations and responsive design

## 📋 Prerequisites

Before running this application, make sure you have:

- Python 3.7 or higher
- MySQL Server
- Hugging Face API key (optional, has fallback generation)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd hackathon_2

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# Start MySQL server
# Create database
mysql -u root -p
CREATE DATABASE flashcard_generator;
exit;
```

### 4. Environment Configuration

Create a `.env` file in the root directory:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
FLASK_DEBUG=True

# Database Configuration
DATABASE_URL=mysql://root:your_password@localhost/flashcard_generator

# Hugging Face API Configuration (Optional)
HUGGING_FACE_API_KEY=your-hugging-face-api-key-here
```

### 5. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 📖 How to Use

### Generating Flashcards

1. **Paste Study Notes**: Enter your study material in the textarea
2. **Generate**: Click "Generate Flashcards" or press Ctrl+Enter
3. **Study**: Use the interactive flashcards to study

### Flashcard Controls

- **Flip Card**: Click the card or press Spacebar
- **Navigate**: Use arrow keys or Previous/Next buttons
- **Shuffle**: Click shuffle button or press Ctrl+S
- **Keyboard Shortcuts**:
  - `←` / `→`: Previous/Next card
  - `Space`: Flip card
  - `Ctrl+S`: Shuffle cards

## 🏗️ Project Structure

```
hackathon_2/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── README_FLASK.md      # This file
├── templates/
│   └── index.html       # Main HTML template
└── static/
    ├── css/
    │   └── style.css    # Styles and animations
    └── js/
        └── app.js       # JavaScript functionality
```

## 🔧 API Endpoints

### Generate Flashcards
- **POST** `/api/generate-flashcards`
- **Body**: `{"study_notes": "your study material"}`
- **Response**: Generated flashcards with set ID

### Get Flashcard Sets
- **GET** `/api/flashcard-sets`
- **Response**: List of all flashcard sets

### Get Flashcards in Set
- **GET** `/api/flashcard-sets/<set_id>/flashcards`
- **Response**: Flashcards in the specified set

## 🎨 Features in Detail

### AI Generation
- Uses Hugging Face's Question-Answering model
- Fallback to simple generation if API is unavailable
- Intelligent parsing of AI responses
- Structured Q&A format

### Interactive UI
- 3D card flip animations
- Smooth transitions and hover effects
- Responsive grid layout for flashcard sets
- Loading states and error handling

### Database Schema
- **Users**: User accounts and preferences
- **FlashcardSets**: Collections of flashcards
- **Flashcards**: Individual Q&A pairs

## 🔒 Security Features

- CORS enabled for cross-origin requests
- Input validation and sanitization
- Error handling with user-friendly messages
- Secure database connections

## 🚀 Deployment

### Local Development
```bash
python app.py
```

### Production Deployment
1. Set `FLASK_ENV=production`
2. Configure production database
3. Set up proper SECRET_KEY
4. Use a production WSGI server (Gunicorn, uWSGI)

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Ensure MySQL is running
   - Check database credentials in `.env`
   - Verify database exists

2. **Hugging Face API Errors**
   - Check API key configuration
   - Application will fallback to simple generation

3. **Port Already in Use**
   - Change port in `app.py` or kill existing process

### Debug Mode
Set `FLASK_DEBUG=True` in your `.env` file for detailed error messages.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Hugging Face for providing the AI models
- Flask community for the excellent framework
- CSS animations inspired by modern web design trends

---

**Happy Studying! 🎓**
