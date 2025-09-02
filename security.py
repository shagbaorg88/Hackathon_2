import re
import logging
from typing import Optional
import time

logger = logging.getLogger(__name__)

class SecurityValidator:
    @staticmethod
    def sanitize_input(text: str) -> str:
        """Sanitize user input to prevent XSS and injection attacks"""
        if not text:
            return ""
        # Remove potentially dangerous characters
        text = re.sub(r'[<>"\']', '', text)
        return text.strip()
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_username(username: str) -> bool:
        """Validate username format"""
        if not username or len(username) < 3 or len(username) > 50:
            return False
        # Only allow alphanumeric characters and underscores
        return bool(re.match(r'^[a-zA-Z0-9_]+$', username))
    
    @staticmethod
    def validate_password(password: str) -> bool:
        """Validate password strength"""
        if not password or len(password) < 8:
            return False
        # Require at least one uppercase, one lowercase, one digit
        has_upper = re.search(r'[A-Z]', password)
        has_lower = re.search(r'[a-z]', password)
        has_digit = re.search(r'\d', password)
        return bool(has_upper and has_lower and has_digit)

class APIError(Exception):
    def __init__(self, message: str, status_code: int = 400, error_code: str = None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.message)

class DatabaseError(APIError):
    def __init__(self, message: str = "Database operation failed"):
        super().__init__(message, 500, "DB_ERROR")

class ValidationError(APIError):
    def __init__(self, message: str = "Validation failed"):
        super().__init__(message, 400, "VALIDATION_ERROR")

class NotFoundError(APIError):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, 404, "NOT_FOUND")

class UnauthorizedError(APIError):
    def __init__(self, message: str = "Unauthorized access"):
        super().__init__(message, 401, "UNAUTHORIZED")

class ForbiddenError(APIError):
    def __init__(self, message: str = "Access forbidden"):
        super().__init__(message, 403, "FORBIDDEN")

class RateLimitError(APIError):
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, 429, "RATE_LIMIT")

# Rate limiting
class RateLimiter:
    def __init__(self):
        self.requests = {}  # ip -> [timestamps]
    
    def is_allowed(self, ip: str, max_requests: int = 100, window: int = 3600) -> bool:
        """Check if request is within rate limit"""
        now = int(time.time())
        if ip not in self.requests:
            self.requests[ip] = []
        
        # Remove old requests outside the window
        self.requests[ip] = [t for t in self.requests[ip] if now - t < window]
        
        # Check if under limit
        if len(self.requests[ip]) >= max_requests:
            return False
        
        # Add current request
        self.requests[ip].append(now)
        return True

# Input validation
class InputValidator:
    @staticmethod
    def validate_flashcard_data(data: dict) -> tuple[bool, Optional[str]]:
        """Validate flashcard creation/update data"""
        if not data:
            return False, "Request body required"
        
        question = data.get('question', '').strip()
        answer = data.get('answer', '').strip()
        
        if not question:
            return False, "Question is required"
        
        if not answer:
            return False, "Answer is required"
        
        if len(question) > 1000:
            return False, "Question too long (max 1000 characters)"
        
        if len(answer) > 2000:
            return False, "Answer too long (max 2000 characters)"
        
        return True, None
    
    @staticmethod
    def validate_flashcard_set_data(data: dict) -> tuple[bool, Optional[str]]:
        """Validate flashcard set creation/update data"""
        if not data:
            return False, "Request body required"
        
        title = data.get('title', '').strip()
        description = data.get('description', '').strip()
        
        if not title:
            return False, "Title is required"
        
        if len(title) > 200:
            return False, "Title too long (max 200 characters)"
        
        if len(description) > 1000:
            return False, "Description too long (max 1000 characters)"
        
        return True, None
    
    @staticmethod
    def validate_user_data(data: dict) -> tuple[bool, Optional[str]]:
        """Validate user creation data"""
        if not data:
            return False, "Request body required"
        
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        
        if not username:
            return False, "Username is required"
        
        if not email:
            return False, "Email is required"
        
        if not SecurityValidator.validate_username(username):
            return False, "Invalid username format"
        
        if not SecurityValidator.validate_email(email):
            return False, "Invalid email format"
        
        return True, None
