# 🚀 Enhanced AI Flashcard Generator API v2.0

## 📋 Overview

The Enhanced AI Flashcard Generator is a production-ready RESTful API built with Python Flask, featuring:

- **RESTful CRUD Operations**: Complete Create, Read, Update, Delete functionality
- **Object-Oriented Design**: Clean separation of concerns with proper OOP principles
- **Security & Validation**: Input sanitization, SQL injection protection, rate limiting
- **Error Handling**: Comprehensive error handling with proper HTTP status codes
- **Session Management**: Secure user authentication and session handling
- **JSON Response Format**: Standardized JSON responses for frontend consumption

## 🏗️ Architecture

### Core Components

```
enhanced_app.py          # Main Flask application with RESTful endpoints
├── models.py            # OOP classes: User, Flashcard, FlashcardSet, Session, Database
├── security.py          # Security validation, error handling, rate limiting
├── services.py          # Business logic services
└── templates/           # Frontend templates
    └── index.html       # Main application interface
```

### Design Patterns

- **Service Layer Pattern**: Business logic separated from controllers
- **Repository Pattern**: Data access abstraction
- **Decorator Pattern**: Authentication, error handling, rate limiting
- **Factory Pattern**: Object creation and management

## 🔐 Security Features

### Input Validation & Sanitization
- **XSS Protection**: HTML tag removal and character escaping
- **SQL Injection Protection**: Parameterized queries and input validation
- **Input Length Limits**: Prevents buffer overflow attacks
- **Email & Username Validation**: Regex-based format validation

### Authentication & Authorization
- **Session-based Authentication**: Secure session management with expiration
- **Authorization Checks**: Users can only access their own resources
- **Rate Limiting**: Prevents abuse and DoS attacks

### Error Handling
- **Custom Exception Classes**: Structured error handling
- **HTTP Status Codes**: Proper RESTful status code responses
- **Error Logging**: Comprehensive error tracking and logging

## 📡 API Endpoints

### Base URL
```
http://127.0.0.1:5000
```

### Authentication
Most endpoints require authentication via the `X-Session-ID` header:
```
X-Session-ID: your-session-id-here
```

### 1. User Management

#### Create User
```http
POST /api/users
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com"
}
```

**Response (201 Created):**
```json
{
  "status": "success",
  "message": "User created successfully",
  "data": {
    "user": {
      "id": 1,
      "username": "john_doe",
      "email": "john@example.com",
      "created_at": "2024-01-01T00:00:00",
      "last_login": "2024-01-01T00:00:00",
      "is_active": true
    },
    "session_id": "uuid-session-id"
  }
}
```

#### Get User Information
```http
GET /api/users/{user_id}
X-Session-ID: your-session-id
```

**Response (200 OK):**
```json
{
  "status": "success",
  "data": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "created_at": "2024-01-01T00:00:00",
    "last_login": "2024-01-01T00:00:00",
    "is_active": true
  }
}
```

### 2. Flashcard Set Management

#### Create Flashcard Set
```http
POST /api/flashcard-sets
X-Session-ID: your-session-id
Content-Type: application/json

{
  "title": "Biology Study Set",
  "description": "Study materials for biology exam",
  "study_notes": "Photosynthesis is the process by which plants convert sunlight into energy..."
}
```

**Response (201 Created):**
```json
{
  "status": "success",
  "message": "Flashcard set created successfully",
  "data": {
    "flashcard_set": {
      "id": 1,
      "title": "Biology Study Set",
      "description": "Study materials for biology exam",
      "user_id": 1,
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00",
      "flashcard_count": 4,
      "is_public": false,
      "tags": []
    },
    "flashcards": [
      {
        "id": 1,
        "question": "What is photosynthesis?",
        "answer": "Photosynthesis is the process by which plants convert sunlight into energy.",
        "flashcard_set_id": 1,
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00",
        "times_studied": 0,
        "difficulty_rating": 0
      }
    ]
  }
}
```

#### Get All Flashcard Sets
```http
GET /api/flashcard-sets
X-Session-ID: your-session-id
```

#### Get Specific Flashcard Set
```http
GET /api/flashcard-sets/{set_id}
X-Session-ID: your-session-id
```

#### Update Flashcard Set
```http
PUT /api/flashcard-sets/{set_id}
X-Session-ID: your-session-id
Content-Type: application/json

{
  "title": "Updated Biology Set",
  "description": "Updated description",
  "is_public": true
}
```

#### Delete Flashcard Set
```http
DELETE /api/flashcard-sets/{set_id}
X-Session-ID: your-session-id
```

### 3. Flashcard Management

#### Add Flashcard to Set
```http
POST /api/flashcard-sets/{set_id}/flashcards
X-Session-ID: your-session-id
Content-Type: application/json

{
  "question": "What is the powerhouse of the cell?",
  "answer": "The mitochondria is the powerhouse of the cell."
}
```

#### Get Specific Flashcard
```http
GET /api/flashcard-sets/{set_id}/flashcards/{card_id}
X-Session-ID: your-session-id
```

#### Update Flashcard
```http
PUT /api/flashcard-sets/{set_id}/flashcards/{card_id}
X-Session-ID: your-session-id
Content-Type: application/json

{
  "question": "Updated question?",
  "answer": "Updated answer."
}
```

#### Delete Flashcard
```http
DELETE /api/flashcard-sets/{set_id}/flashcards/{card_id}
X-Session-ID: your-session-id
```

### 4. Study Session Management

#### Record Study Session
```http
POST /api/flashcard-sets/{set_id}/study
X-Session-ID: your-session-id
Content-Type: application/json

{
  "card_id": 1,
  "difficulty_rating": 3
}
```

**Response (200 OK):**
```json
{
  "status": "success",
  "message": "Study session recorded",
  "data": {
    "id": 1,
    "question": "What is photosynthesis?",
    "answer": "Photosynthesis is the process...",
    "flashcard_set_id": 1,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00",
    "times_studied": 1,
    "difficulty_rating": 3
  }
}
```

### 5. System Endpoints

#### Health Check
```http
GET /api/health
```

**Response (200 OK):**
```json
{
  "status": "success",
  "message": "Service is healthy",
  "timestamp": "2024-01-01T00:00:00",
  "version": "2.0.0",
  "features": [
    "RESTful API",
    "OOP Design",
    "Error Handling",
    "Security Validation",
    "Rate Limiting",
    "Session Management"
  ]
}
```

#### API Documentation
```http
GET /api/docs
```

## 🔒 Rate Limiting

The API implements rate limiting to prevent abuse:

- **User Creation**: 10 requests per hour
- **Flashcard Set Creation**: 50 requests per hour
- **Flashcard Creation**: 100 requests per hour
- **Study Sessions**: 200 requests per hour
- **General Endpoints**: 100 requests per hour

## 📊 Error Responses

### Standard Error Format
```json
{
  "error": "Error message description",
  "error_code": "ERROR_TYPE",
  "status": "error",
  "timestamp": "2024-01-01T00:00:00"
}
```

### Common Error Codes

| Status Code | Error Code | Description |
|-------------|------------|-------------|
| 400 | VALIDATION_ERROR | Input validation failed |
| 401 | UNAUTHORIZED | Authentication required or invalid |
| 403 | FORBIDDEN | Access denied |
| 404 | NOT_FOUND | Resource not found |
| 429 | RATE_LIMIT | Rate limit exceeded |
| 500 | INTERNAL_ERROR | Server error |

## 🛠️ Usage Examples

### Python Requests Example
```python
import requests

# Create user
response = requests.post('http://127.0.0.1:5000/api/users', json={
    'username': 'testuser',
    'email': 'test@example.com'
})
session_id = response.json()['data']['session_id']

# Create flashcard set
headers = {'X-Session-ID': session_id}
response = requests.post('http://127.0.0.1:5000/api/flashcard-sets', 
    json={
        'title': 'My Study Set',
        'description': 'Study materials',
        'study_notes': 'Your study notes here...'
    },
    headers=headers
)
```

### JavaScript Fetch Example
```javascript
// Create user
const userResponse = await fetch('http://127.0.0.1:5000/api/users', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        username: 'testuser',
        email: 'test@example.com'
    })
});

const userData = await userResponse.json();
const sessionId = userData.data.session_id;

// Create flashcard set
const setResponse = await fetch('http://127.0.0.1:5000/api/flashcard-sets', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'X-Session-ID': sessionId
    },
    body: JSON.stringify({
        title: 'My Study Set',
        description: 'Study materials',
        study_notes: 'Your study notes here...'
    })
});
```

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**:
   ```bash
   export SECRET_KEY="your-secure-secret-key"
   export FLASK_ENV="production"
   ```

2. **Database**: Replace in-memory storage with persistent database (PostgreSQL, MySQL)

3. **Security Headers**: Add additional security headers
4. **HTTPS**: Use SSL/TLS in production
5. **Load Balancing**: Implement load balancing for high availability

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "enhanced_app.py"]
```

## 📈 Performance Optimization

### Database Indexing
- User ID indexes for fast lookups
- Session ID indexes for authentication
- Flashcard set ID indexes for relationships

### Caching Strategy
- Session caching for authentication
- Flashcard set caching for frequently accessed data
- Study session data caching

### Query Optimization
- Efficient data retrieval patterns
- Minimal database queries
- Proper relationship management

## 🔧 Testing

Run the comprehensive test suite:
```bash
python test_enhanced_api.py
```

This tests all CRUD operations, error handling, and security features.

## 📝 License

This project is open source and available under the MIT License.

---

## 🎉 Conclusion

The Enhanced AI Flashcard Generator API v2.0 provides a robust, secure, and scalable foundation for building flashcard applications. With its RESTful design, comprehensive security features, and production-ready architecture, it's ready for deployment in any environment.

**Happy coding! 🎓✨**

