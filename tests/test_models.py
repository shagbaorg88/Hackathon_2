"""
Unit tests for models module.

This module contains comprehensive tests for all data models including:
- User class
- Flashcard class  
- FlashcardSet class
- Session class
- Database class

Tests cover:
- Object creation and initialization
- Method functionality
- Edge cases and error conditions
- Data validation
- Time-based operations
"""

import pytest
from datetime import datetime, timedelta, timezone
from models import User, Flashcard, FlashcardSet, Session, Database


class TestUser:
    """Test cases for User model."""
    
    def test_user_creation(self):
        """Test basic user creation with valid data."""
        user = User(1, "testuser", "test@example.com")
        
        assert user.id == 1
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.is_active is True
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.last_login, datetime)
    
    def test_user_to_dict(self):
        """Test user serialization to dictionary."""
        user = User(1, "testuser", "test@example.com")
        user_dict = user.to_dict()
        
        expected_keys = ['id', 'username', 'email', 'created_at', 'last_login', 'is_active']
        assert all(key in user_dict for key in expected_keys)
        assert user_dict['id'] == 1
        assert user_dict['username'] == "testuser"
        assert user_dict['email'] == "test@example.com"
        assert user_dict['is_active'] is True
        assert isinstance(user_dict['created_at'], str)
        assert isinstance(user_dict['last_login'], str)


class TestFlashcard:
    """Test cases for Flashcard model."""
    
    def test_flashcard_creation(self):
        """Test basic flashcard creation."""
        flashcard = Flashcard(1, "What is photosynthesis?", "Process of converting sunlight to energy", 1)
        
        assert flashcard.id == 1
        assert flashcard.question == "What is photosynthesis?"
        assert flashcard.answer == "Process of converting sunlight to energy"
        assert flashcard.flashcard_set_id == 1
        assert flashcard.times_studied == 0
        assert flashcard.difficulty_rating == 0
        assert isinstance(flashcard.created_at, datetime)
        assert isinstance(flashcard.updated_at, datetime)
    
    def test_flashcard_to_dict(self):
        """Test flashcard serialization to dictionary."""
        flashcard = Flashcard(1, "Test question?", "Test answer", 1)
        flashcard_dict = flashcard.to_dict()
        
        expected_keys = ['id', 'question', 'answer', 'flashcard_set_id', 
                        'created_at', 'updated_at', 'times_studied', 'difficulty_rating']
        assert all(key in flashcard_dict for key in expected_keys)
        assert flashcard_dict['question'] == "Test question?"
        assert flashcard_dict['answer'] == "Test answer"
    
    def test_flashcard_update(self):
        """Test flashcard update functionality."""
        flashcard = Flashcard(1, "Old question?", "Old answer", 1)
        original_updated_at = flashcard.updated_at
        
        # Update question only
        flashcard.update(question="New question?")
        assert flashcard.question == "New question?"
        assert flashcard.answer == "Old answer"
        assert flashcard.updated_at > original_updated_at
        
        # Update answer only
        flashcard.update(answer="New answer")
        assert flashcard.question == "New question?"
        assert flashcard.answer == "New answer"
        
        # Update both
        flashcard.update(question="Final question?", answer="Final answer")
        assert flashcard.question == "Final question?"
        assert flashcard.answer == "Final answer"


class TestFlashcardSet:
    """Test cases for FlashcardSet model."""
    
    def test_flashcard_set_creation(self):
        """Test basic flashcard set creation."""
        flashcard_set = FlashcardSet(1, "Biology Set", "Biology study materials", 1)
        
        assert flashcard_set.id == 1
        assert flashcard_set.title == "Biology Set"
        assert flashcard_set.description == "Biology study materials"
        assert flashcard_set.user_id == 1
        assert flashcard_set.is_public is False
        assert flashcard_set.tags == []
        assert isinstance(flashcard_set.flashcards, dict)
        assert len(flashcard_set.flashcards) == 0
    
    def test_flashcard_set_to_dict(self):
        """Test flashcard set serialization to dictionary."""
        flashcard_set = FlashcardSet(1, "Test Set", "Test description", 1)
        flashcard_set_dict = flashcard_set.to_dict()
        
        expected_keys = ['id', 'title', 'description', 'user_id', 'created_at', 
                        'updated_at', 'flashcard_count', 'is_public', 'tags']
        assert all(key in flashcard_set_dict for key in expected_keys)
        assert flashcard_set_dict['flashcard_count'] == 0
    
    def test_add_flashcard(self):
        """Test adding flashcards to a set."""
        flashcard_set = FlashcardSet(1, "Test Set", "Test description", 1)
        flashcard = Flashcard(1, "Test question?", "Test answer", 1)
        
        flashcard_set.add_flashcard(flashcard)
        assert len(flashcard_set.flashcards) == 1
        assert flashcard_set.flashcards[1] == flashcard
        assert flashcard_set.to_dict()['flashcard_count'] == 1
    
    def test_remove_flashcard(self):
        """Test removing flashcards from a set."""
        flashcard_set = FlashcardSet(1, "Test Set", "Test description", 1)
        flashcard = Flashcard(1, "Test question?", "Test answer", 1)
        
        flashcard_set.add_flashcard(flashcard)
        assert len(flashcard_set.flashcards) == 1
        
        # Remove existing flashcard
        result = flashcard_set.remove_flashcard(1)
        assert result is True
        assert len(flashcard_set.flashcards) == 0
        
        # Try to remove non-existent flashcard
        result = flashcard_set.remove_flashcard(999)
        assert result is False
    
    def test_flashcard_set_update(self):
        """Test flashcard set update functionality."""
        flashcard_set = FlashcardSet(1, "Old Title", "Old description", 1)
        original_updated_at = flashcard_set.updated_at
        
        # Update title only
        flashcard_set.update(title="New Title")
        assert flashcard_set.title == "New Title"
        assert flashcard_set.description == "Old description"
        assert flashcard_set.updated_at > original_updated_at
        
        # Update description only
        flashcard_set.update(description="New description")
        assert flashcard_set.title == "New Title"
        assert flashcard_set.description == "New description"
        
        # Update is_public
        flashcard_set.update(is_public=True)
        assert flashcard_set.is_public is True


class TestSession:
    """Test cases for Session model."""
    
    def test_session_creation(self):
        """Test basic session creation."""
        session = Session("test-session-id", 1)
        
        assert session.id == "test-session-id"
        assert session.user_id == 1
        assert isinstance(session.created_at, datetime)
        assert isinstance(session.last_activity, datetime)
        assert isinstance(session.expires_at, datetime)
        assert session.expires_at > session.created_at
    
    def test_session_validity(self):
        """Test session validity checking."""
        session = Session("test-session-id", 1)
        
        # Session should be valid immediately after creation
        assert session.is_valid() is True
        
        # Test expired session
        session.expires_at = datetime.now(timezone.utc) - timedelta(hours=1)
        assert session.is_valid() is False
    
    def test_session_refresh(self):
        """Test session refresh functionality."""
        session = Session("test-session-id", 1)
        original_expires_at = session.expires_at
        
        # Wait a moment to ensure time difference
        import time
        time.sleep(0.1)
        
        session.refresh()
        assert session.expires_at > original_expires_at
        assert session.is_valid() is True


class TestDatabase:
    """Test cases for Database model."""
    
    def test_database_initialization(self):
        """Test database initialization."""
        db = Database()
        
        assert isinstance(db.flashcard_sets, dict)
        assert isinstance(db.users, dict)
        assert isinstance(db.sessions, dict)
        assert isinstance(db.flashcard_sets_by_user, dict)
        assert db.next_set_id == 1
        assert db.next_user_id == 1
    
    def test_get_next_set_id(self):
        """Test ID generation for flashcard sets."""
        db = Database()
        
        assert db.get_next_set_id() == 1
        assert db.get_next_set_id() == 2
        assert db.get_next_set_id() == 3
        assert db.next_set_id == 4
    
    def test_get_next_user_id(self):
        """Test ID generation for users."""
        db = Database()
        
        assert db.get_next_user_id() == 1
        assert db.get_next_user_id() == 2
        assert db.get_next_user_id() == 3
        assert db.next_user_id == 4


class TestModelIntegration:
    """Integration tests for model interactions."""
    
    def test_user_flashcard_set_relationship(self):
        """Test the relationship between users and flashcard sets."""
        db = Database()
        
        # Create user
        user_id = db.get_next_user_id()
        user = User(user_id, "testuser", "test@example.com")
        db.users[user_id] = user
        db.flashcard_sets_by_user[user_id] = []
        
        # Create flashcard set
        set_id = db.get_next_set_id()
        flashcard_set = FlashcardSet(set_id, "Test Set", "Test description", user_id)
        db.flashcard_sets[set_id] = flashcard_set
        db.flashcard_sets_by_user[user_id].append(set_id)
        
        # Verify relationships
        assert user_id in db.users
        assert set_id in db.flashcard_sets
        assert set_id in db.flashcard_sets_by_user[user_id]
        assert db.flashcard_sets[set_id].user_id == user_id
    
    def test_flashcard_set_flashcard_relationship(self):
        """Test the relationship between flashcard sets and flashcards."""
        flashcard_set = FlashcardSet(1, "Test Set", "Test description", 1)
        
        # Add multiple flashcards
        for i in range(3):
            flashcard = Flashcard(i + 1, f"Question {i+1}?", f"Answer {i+1}", 1)
            flashcard_set.add_flashcard(flashcard)
        
        assert len(flashcard_set.flashcards) == 3
        assert flashcard_set.to_dict()['flashcard_count'] == 3
        
        # Remove a flashcard
        flashcard_set.remove_flashcard(2)
        assert len(flashcard_set.flashcards) == 2
        assert flashcard_set.to_dict()['flashcard_count'] == 2


class TestModelEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_empty_strings(self):
        """Test handling of empty strings."""
        user = User(1, "", "")
        assert user.username == ""
        assert user.email == ""
    
    def test_large_numbers(self):
        """Test handling of large ID numbers."""
        user = User(999999999, "testuser", "test@example.com")
        assert user.id == 999999999
    
    def test_special_characters(self):
        """Test handling of special characters in text fields."""
        flashcard = Flashcard(1, "What is 2+2?", "The answer is 4!", 1)
        assert flashcard.question == "What is 2+2?"
        assert flashcard.answer == "The answer is 4!"
    
    def test_session_id_format(self):
        """Test session ID with various formats."""
        session_ids = [
            "simple-id",
            "id-with-dashes",
            "id_with_underscores",
            "ID_WITH_CAPS",
            "1234567890",
            "mixed-123_format"
        ]
        
        for session_id in session_ids:
            session = Session(session_id, 1)
            assert session.id == session_id


if __name__ == "__main__":
    pytest.main([__file__])

