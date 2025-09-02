"""
Unit tests for security module.

This module contains comprehensive tests for all security features including:
- SecurityValidator class
- APIError exception classes
- RateLimiter class
- InputValidator class

Tests cover:
- Input sanitization and validation
- Error handling and custom exceptions
- Rate limiting functionality
- Edge cases and security vulnerabilities
"""

import pytest
import time
from security import (
    SecurityValidator, APIError, ValidationError, NotFoundError, 
    UnauthorizedError, ForbiddenError, RateLimitError, RateLimiter, InputValidator
)


class TestSecurityValidator:
    """Test cases for SecurityValidator class."""
    
    def test_sanitize_input_normal_text(self):
        """Test sanitization of normal text input."""
        normal_text = "Hello, this is normal text with numbers 123."
        sanitized = SecurityValidator.sanitize_input(normal_text)
        assert sanitized == normal_text
    
    def test_sanitize_input_sql_injection(self):
        """Test sanitization of SQL injection attempts."""
        malicious_input = "'; DROP TABLE users; --"
        sanitized = SecurityValidator.sanitize_input(malicious_input)
        # Should remove or escape dangerous characters
        assert "DROP TABLE" not in sanitized or sanitized != malicious_input
    
    def test_sanitize_input_xss_attempt(self):
        """Test sanitization of XSS attempts."""
        xss_input = "<script>alert('XSS')</script>"
        sanitized = SecurityValidator.sanitize_input(xss_input)
        # Should remove or escape script tags
        assert "<script>" not in sanitized or sanitized != xss_input
    
    def test_sanitize_input_empty_string(self):
        """Test sanitization of empty string."""
        sanitized = SecurityValidator.sanitize_input("")
        assert sanitized == ""
    
    def test_sanitize_input_none_value(self):
        """Test sanitization of None value."""
        sanitized = SecurityValidator.sanitize_input(None)
        assert sanitized == ""
    
    def test_validate_email_valid_emails(self):
        """Test validation of valid email addresses."""
        valid_emails = [
            "test@example.com",
            "user.name@domain.co.uk",
            "user+tag@example.org",
            "123@numbers.com",
            "user@subdomain.example.com"
        ]
        
        for email in valid_emails:
            assert SecurityValidator.validate_email(email) is True
    
    def test_validate_email_invalid_emails(self):
        """Test validation of invalid email addresses."""
        invalid_emails = [
            "invalid-email",
            "@example.com",
            "user@",
            "user@.com",
            "user..name@example.com",
            "user@example..com",
            "user name@example.com",
            "user@example com"
        ]
        
        for email in invalid_emails:
            assert SecurityValidator.validate_email(email) is False
    
    def test_validate_username_valid_usernames(self):
        """Test validation of valid usernames."""
        valid_usernames = [
            "user123",
            "user_name",
            "user-name",
            "User123",
            "user123name",
            "a" * 20  # 20 characters
        ]
        
        for username in valid_usernames:
            assert SecurityValidator.validate_username(username) is True
    
    def test_validate_username_invalid_usernames(self):
        """Test validation of invalid usernames."""
        invalid_usernames = [
            "",  # Empty
            "a",  # Too short
            "a" * 21,  # Too long
            "user name",  # Contains space
            "user@name",  # Contains special character
            "user.name",  # Contains dot
            "123user",  # Starts with number
            "_user",  # Starts with underscore
            "-user",  # Starts with dash
        ]
        
        for username in invalid_usernames:
            assert SecurityValidator.validate_username(username) is False
    
    def test_validate_password_valid_passwords(self):
        """Test validation of valid passwords."""
        valid_passwords = [
            "Password123",
            "MyPass1",
            "SecurePass2023",
            "Abc123def",
            "Test123!"
        ]
        
        for password in valid_passwords:
            assert SecurityValidator.validate_password(password) is True
    
    def test_validate_password_invalid_passwords(self):
        """Test validation of invalid passwords."""
        invalid_passwords = [
            "",  # Empty
            "password",  # No uppercase
            "PASSWORD",  # No lowercase
            "Password",  # No digit
            "pass123",  # No uppercase
            "PASS123",  # No lowercase
            "123456",  # No letters
            "pass",  # Too short
        ]
        
        for password in invalid_passwords:
            assert SecurityValidator.validate_password(password) is False


class TestAPIError:
    """Test cases for APIError exception classes."""
    
    def test_api_error_creation(self):
        """Test basic APIError creation."""
        error = APIError("Test error message", 400, "TEST_ERROR")
        
        assert error.message == "Test error message"
        assert error.status_code == 400
        assert error.error_code == "TEST_ERROR"
    
    def test_api_error_default_values(self):
        """Test APIError with default values."""
        error = APIError("Test error")
        
        assert error.message == "Test error"
        assert error.status_code == 400
        assert error.error_code is None
    
    def test_validation_error(self):
        """Test ValidationError creation."""
        error = ValidationError("Validation failed")
        
        assert error.message == "Validation failed"
        assert error.status_code == 400
        assert error.error_code == "VALIDATION_ERROR"
    
    def test_not_found_error(self):
        """Test NotFoundError creation."""
        error = NotFoundError("Resource not found")
        
        assert error.message == "Resource not found"
        assert error.status_code == 404
        assert error.error_code == "NOT_FOUND"
    
    def test_unauthorized_error(self):
        """Test UnauthorizedError creation."""
        error = UnauthorizedError("Access denied")
        
        assert error.message == "Access denied"
        assert error.status_code == 401
        assert error.error_code == "UNAUTHORIZED"
    
    def test_forbidden_error(self):
        """Test ForbiddenError creation."""
        error = ForbiddenError("Forbidden access")
        
        assert error.message == "Forbidden access"
        assert error.status_code == 403
        assert error.error_code == "FORBIDDEN"
    
    def test_rate_limit_error(self):
        """Test RateLimitError creation."""
        error = RateLimitError("Too many requests")
        
        assert error.message == "Too many requests"
        assert error.status_code == 429
        assert error.error_code == "RATE_LIMIT"
    
    def test_database_error(self):
        """Test DatabaseError creation."""
        error = DatabaseError("Database connection failed")
        
        assert error.message == "Database connection failed"
        assert error.status_code == 500
        assert error.error_code == "DB_ERROR"


class TestRateLimiter:
    """Test cases for RateLimiter class."""
    
    def test_rate_limiter_initialization(self):
        """Test RateLimiter initialization."""
        limiter = RateLimiter()
        assert isinstance(limiter.requests, dict)
        assert len(limiter.requests) == 0
    
    def test_rate_limiter_first_request(self):
        """Test rate limiter with first request."""
        limiter = RateLimiter()
        assert limiter.is_allowed("192.168.1.1", 10, 3600) is True
    
    def test_rate_limiter_within_limit(self):
        """Test rate limiter within allowed limits."""
        limiter = RateLimiter()
        
        # Make 5 requests (within limit of 10)
        for i in range(5):
            assert limiter.is_allowed("192.168.1.1", 10, 3600) is True
        
        # Check that requests are tracked
        assert len(limiter.requests["192.168.1.1"]) == 5
    
    def test_rate_limiter_exceed_limit(self):
        """Test rate limiter when limit is exceeded."""
        limiter = RateLimiter()
        
        # Make 10 requests (at limit)
        for i in range(10):
            assert limiter.is_allowed("192.168.1.1", 10, 3600) is True
        
        # 11th request should be denied
        assert limiter.is_allowed("192.168.1.1", 10, 3600) is False
    
    def test_rate_limiter_window_expiry(self):
        """Test rate limiter with window expiry."""
        limiter = RateLimiter()
        
        # Add old request (outside window)
        old_time = int(time.time()) - 7200  # 2 hours ago
        limiter.requests["192.168.1.1"] = [old_time]
        
        # New request should be allowed (old one expired)
        assert limiter.is_allowed("192.168.1.1", 10, 3600) is True
        assert len(limiter.requests["192.168.1.1"]) == 1  # Old one removed
    
    def test_rate_limiter_multiple_ips(self):
        """Test rate limiter with multiple IP addresses."""
        limiter = RateLimiter()
        
        # Each IP should have separate limits
        assert limiter.is_allowed("192.168.1.1", 5, 3600) is True
        assert limiter.is_allowed("192.168.1.2", 5, 3600) is True
        
        assert "192.168.1.1" in limiter.requests
        assert "192.168.1.2" in limiter.requests
        assert len(limiter.requests["192.168.1.1"]) == 1
        assert len(limiter.requests["192.168.1.2"]) == 1
    
    def test_rate_limiter_custom_limits(self):
        """Test rate limiter with custom limits."""
        limiter = RateLimiter()
        
        # Test with different limits
        assert limiter.is_allowed("192.168.1.1", 1, 3600) is True
        assert limiter.is_allowed("192.168.1.1", 1, 3600) is False  # Exceeded limit of 1
        
        # Test with different window
        limiter2 = RateLimiter()
        assert limiter2.is_allowed("192.168.1.1", 10, 60) is True  # 10 requests per minute


class TestInputValidator:
    """Test cases for InputValidator class."""
    
    def test_validate_flashcard_data_valid(self):
        """Test validation of valid flashcard data."""
        valid_data = {
            "question": "What is photosynthesis?",
            "answer": "The process of converting sunlight into energy."
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_data(valid_data)
        assert is_valid is True
        assert error_msg is None
    
    def test_validate_flashcard_data_missing_question(self):
        """Test validation of flashcard data with missing question."""
        invalid_data = {
            "answer": "The process of converting sunlight into energy."
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_data(invalid_data)
        assert is_valid is False
        assert "Question is required" in error_msg
    
    def test_validate_flashcard_data_missing_answer(self):
        """Test validation of flashcard data with missing answer."""
        invalid_data = {
            "question": "What is photosynthesis?"
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_data(invalid_data)
        assert is_valid is False
        assert "Answer is required" in error_msg
    
    def test_validate_flashcard_data_empty_strings(self):
        """Test validation of flashcard data with empty strings."""
        invalid_data = {
            "question": "",
            "answer": ""
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_data(invalid_data)
        assert is_valid is False
        assert "Question is required" in error_msg
    
    def test_validate_flashcard_data_too_long(self):
        """Test validation of flashcard data with too long content."""
        long_question = "a" * 1001  # Exceeds 1000 character limit
        long_answer = "b" * 2001    # Exceeds 2000 character limit
        
        # Test question too long
        invalid_data = {
            "question": long_question,
            "answer": "Normal answer"
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_data(invalid_data)
        assert is_valid is False
        assert "Question too long" in error_msg
        
        # Test answer too long
        invalid_data = {
            "question": "Normal question?",
            "answer": long_answer
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_data(invalid_data)
        assert is_valid is False
        assert "Answer too long" in error_msg
    
    def test_validate_flashcard_set_data_valid(self):
        """Test validation of valid flashcard set data."""
        valid_data = {
            "title": "Biology Study Set",
            "description": "Study materials for biology exam"
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_set_data(valid_data)
        assert is_valid is True
        assert error_msg is None
    
    def test_validate_flashcard_set_data_missing_title(self):
        """Test validation of flashcard set data with missing title."""
        invalid_data = {
            "description": "Study materials for biology exam"
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_set_data(invalid_data)
        assert is_valid is False
        assert "Title is required" in error_msg
    
    def test_validate_flashcard_set_data_too_long(self):
        """Test validation of flashcard set data with too long content."""
        long_title = "a" * 201      # Exceeds 200 character limit
        long_description = "b" * 1001  # Exceeds 1000 character limit
        
        # Test title too long
        invalid_data = {
            "title": long_title,
            "description": "Normal description"
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_set_data(invalid_data)
        assert is_valid is False
        assert "Title too long" in error_msg
        
        # Test description too long
        invalid_data = {
            "title": "Normal title",
            "description": long_description
        }
        
        is_valid, error_msg = InputValidator.validate_flashcard_set_data(invalid_data)
        assert is_valid is False
        assert "Description too long" in error_msg
    
    def test_validate_user_data_valid(self):
        """Test validation of valid user data."""
        valid_data = {
            "username": "testuser",
            "email": "test@example.com"
        }
        
        is_valid, error_msg = InputValidator.validate_user_data(valid_data)
        assert is_valid is True
        assert error_msg is None
    
    def test_validate_user_data_missing_fields(self):
        """Test validation of user data with missing fields."""
        # Missing username
        invalid_data = {
            "email": "test@example.com"
        }
        
        is_valid, error_msg = InputValidator.validate_user_data(invalid_data)
        assert is_valid is False
        assert "Username is required" in error_msg
        
        # Missing email
        invalid_data = {
            "username": "testuser"
        }
        
        is_valid, error_msg = InputValidator.validate_user_data(invalid_data)
        assert is_valid is False
        assert "Email is required" in error_msg
    
    def test_validate_user_data_invalid_format(self):
        """Test validation of user data with invalid format."""
        # Invalid username
        invalid_data = {
            "username": "user name",  # Contains space
            "email": "test@example.com"
        }
        
        is_valid, error_msg = InputValidator.validate_user_data(invalid_data)
        assert is_valid is False
        assert "Invalid username format" in error_msg
        
        # Invalid email
        invalid_data = {
            "username": "testuser",
            "email": "invalid-email"
        }
        
        is_valid, error_msg = InputValidator.validate_user_data(invalid_data)
        assert is_valid is False
        assert "Invalid email format" in error_msg


class TestSecurityEdgeCases:
    """Test edge cases and security vulnerabilities."""
    
    def test_sanitize_input_unicode_characters(self):
        """Test sanitization of Unicode characters."""
        unicode_input = "Hello 世界! 🌍"
        sanitized = SecurityValidator.sanitize_input(unicode_input)
        assert sanitized == unicode_input
    
    def test_sanitize_input_null_bytes(self):
        """Test sanitization of null bytes."""
        null_input = "Hello\x00World"
        sanitized = SecurityValidator.sanitize_input(null_input)
        assert "\x00" not in sanitized
    
    def test_rate_limiter_concurrent_requests(self):
        """Test rate limiter with concurrent-like requests."""
        limiter = RateLimiter()
        
        # Simulate rapid requests
        for i in range(10):
            limiter.is_allowed("192.168.1.1", 10, 3600)
        
        # Should be at limit
        assert limiter.is_allowed("192.168.1.1", 10, 3600) is False
    
    def test_email_validation_edge_cases(self):
        """Test email validation with edge cases."""
        edge_case_emails = [
            "test@test",  # Missing TLD
            "test@.com",  # Missing domain
            "test@com",   # Missing dot
            "test@@example.com",  # Double @
            "test@example..com",  # Double dots
            "test@example.com.",  # Trailing dot
            ".test@example.com",  # Leading dot
        ]
        
        for email in edge_case_emails:
            assert SecurityValidator.validate_email(email) is False
    
    def test_username_validation_edge_cases(self):
        """Test username validation with edge cases."""
        edge_case_usernames = [
            "",  # Empty
            "a",  # Single character
            "a" * 21,  # Too long
            " user",  # Leading space
            "user ",  # Trailing space
            "user\tname",  # Tab character
            "user\nname",  # Newline character
        ]
        
        for username in edge_case_usernames:
            assert SecurityValidator.validate_username(username) is False


if __name__ == "__main__":
    pytest.main([__file__])

