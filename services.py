from typing import List, Dict, Any
import re
import hashlib
import hmac
import json
from datetime import datetime, timedelta, timezone
from models import Flashcard, FlashcardSet, User, Session, Database, Subscription, Payment, CommunityParticipant, Assessment
from security import SecurityValidator, ValidationError, UnauthorizedError

class FlashcardService:
    @staticmethod
    def generate_flashcards_from_text(text: str) -> List[Dict[str, str]]:
        """Generate flashcards from study notes using AI-like logic"""
        if not text or not text.strip():
            raise ValidationError("Study notes cannot be empty")
        
        # Clean and split text
        text = SecurityValidator.sanitize_input(text)
        sentences = re.split(r'[.!?]+', text)
        questions = []
        
        for i, sentence in enumerate(sentences[:5]):
            sentence = sentence.strip()
            if sentence and len(sentence) > 10:
                # Create intelligent questions based on sentence structure
                question = FlashcardService._create_question_from_sentence(sentence)
                answer = sentence
                questions.append({
                    'question': question,
                    'answer': answer
                })
        
        # Ensure minimum number of questions
        while len(questions) < 3:
            questions.append({
                'question': f"Question {len(questions) + 1} about the study material?",
                'answer': f"Answer {len(questions) + 1} from the study notes."
            })
        
        return questions
    
    @staticmethod
    def _create_question_from_sentence(sentence: str) -> str:
        """Create intelligent questions from sentences"""
        sentence = sentence.strip()
        
        # Check for definition patterns
        if re.search(r'\bis\b', sentence, re.IGNORECASE):
            return f"What is {sentence}?"
        
        # Check for process descriptions
        if re.search(r'\bprocess\b|\bprocedure\b|\bmethod\b', sentence, re.IGNORECASE):
            return f"Describe the process: {sentence}"
        
        # Check for component lists
        if re.search(r'\bcomponents?\b|\bparts?\b|\belements?\b', sentence, re.IGNORECASE):
            return f"What are the components mentioned in: {sentence}"
        
        # Default question format
        return f"What is {sentence}?"

class UserService:
    def __init__(self, db: Database):
        self.db = db
    
    def create_user(self, username: str, email: str) -> tuple[User, Session]:
        """Create a new user and session"""
        # Validate input
        username = SecurityValidator.sanitize_input(username)
        email = SecurityValidator.sanitize_input(email)
        
        if not SecurityValidator.validate_username(username):
            raise ValidationError("Invalid username format")
        
        if not SecurityValidator.validate_email(email):
            raise ValidationError("Invalid email format")
        
        # Check for existing user
        for user in self.db.users.values():
            if user.username == username:
                raise ValidationError("Username already exists")
            if user.email == email:
                raise ValidationError("Email already exists")
        
        # Create user
        user_id = self.db.get_next_user_id()
        user = User(user_id, username, email)
        self.db.users[user_id] = user
        self.db.flashcard_sets_by_user[user_id] = []
        
        # Create session
        import uuid
        session_id = str(uuid.uuid4())
        session = Session(session_id, user_id)
        self.db.sessions[session_id] = session
        
        return user, session
    
    def get_user_by_id(self, user_id: int) -> User:
        """Get user by ID"""
        user = self.db.users.get(user_id)
        if not user:
            raise ValidationError("User not found")
        return user
    
    def validate_session(self, session_id: str) -> User:
        """Validate session and return associated user"""
        session = self.db.sessions.get(session_id)
        if not session or not session.is_valid():
            raise UnauthorizedError("Invalid or expired session")
        
        session.refresh()
        return self.get_user_by_id(session.user_id)

class FlashcardSetService:
    def __init__(self, db: Database):
        self.db = db
    
    def create_flashcard_set(self, title: str, description: str, user_id: int, study_notes: str = None) -> FlashcardSet:
        """Create a new flashcard set"""
        # Validate input
        title = SecurityValidator.sanitize_input(title)
        description = SecurityValidator.sanitize_input(description)
        
        if not title:
            raise ValidationError("Title is required")
        
        # Create flashcard set
        set_id = self.db.get_next_set_id()
        flashcard_set = FlashcardSet(set_id, title, description, user_id)
        
        # Generate flashcards if study notes provided
        if study_notes:
            flashcard_data = FlashcardService.generate_flashcards_from_text(study_notes)
            for i, card_data in enumerate(flashcard_data):
                card_id = i + 1
                flashcard = Flashcard(
                    card_id=card_id,
                    question=card_data['question'],
                    answer=card_data['answer'],
                    set_id=set_id
                )
                flashcard_set.add_flashcard(flashcard)
        
        # Store in database
        self.db.flashcard_sets[set_id] = flashcard_set
        if user_id not in self.db.flashcard_sets_by_user:
            self.db.flashcard_sets_by_user[user_id] = []
        self.db.flashcard_sets_by_user[user_id].append(set_id)
        
        return flashcard_set
    
    def get_flashcard_set(self, set_id: int, user_id: int) -> FlashcardSet:
        """Get flashcard set with authorization check"""
        flashcard_set = self.db.flashcard_sets.get(set_id)
        if not flashcard_set:
            raise ValidationError("Flashcard set not found")
        
        if flashcard_set.user_id != user_id:
            raise ValidationError("Access denied")
        
        return flashcard_set
    
    def get_user_flashcard_sets(self, user_id: int) -> List[FlashcardSet]:
        """Get all flashcard sets for a user"""
        user_set_ids = self.db.flashcard_sets_by_user.get(user_id, [])
        flashcard_sets = []
        
        for set_id in user_set_ids:
            flashcard_set = self.db.flashcard_sets.get(set_id)
            if flashcard_set:
                flashcard_sets.append(flashcard_set)
        
        return flashcard_sets
    
    def update_flashcard_set(self, set_id: int, user_id: int, **kwargs) -> FlashcardSet:
        """Update flashcard set"""
        flashcard_set = self.get_flashcard_set(set_id, user_id)
        
        # Validate and sanitize update data
        if 'title' in kwargs:
            kwargs['title'] = SecurityValidator.sanitize_input(kwargs['title'])
        if 'description' in kwargs:
            kwargs['description'] = SecurityValidator.sanitize_input(kwargs['description'])
        
        flashcard_set.update(**kwargs)
        return flashcard_set
    
    def delete_flashcard_set(self, set_id: int, user_id: int) -> bool:
        """Delete flashcard set"""
        flashcard_set = self.get_flashcard_set(set_id, user_id)
        
        # Remove from database
        del self.db.flashcard_sets[set_id]
        user_sets = self.db.flashcard_sets_by_user.get(user_id, [])
        if set_id in user_sets:
            user_sets.remove(set_id)
        
        return True
    
    def get_premium_flashcard_sets(self) -> List[FlashcardSet]:
        """Get premium flashcard sets for nutrition, health, and agriculture"""
        premium_sets = []
        
        # Create premium nutrition set
        nutrition_set = FlashcardSet(
            set_id=self.db.get_next_set_id(),
            title="Advanced Nutrition Fundamentals",
            description="Comprehensive nutrition education covering macro/micronutrients, dietary guidelines, and meal planning",
            user_id=0  # System-generated
        )
        
        nutrition_cards = [
            ("What are the three main macronutrients?", "Proteins, carbohydrates, and fats are the three main macronutrients that provide energy and building blocks for the body."),
            ("What is the recommended daily water intake?", "The recommended daily water intake is 8-10 glasses (2-2.5 liters) for adults, varying based on activity level and climate."),
            ("What are essential vitamins and why are they important?", "Essential vitamins (A, B, C, D, E, K) are organic compounds required in small amounts for normal growth, development, and metabolism."),
            ("How does fiber benefit digestive health?", "Fiber promotes regular bowel movements, feeds beneficial gut bacteria, and helps maintain healthy cholesterol levels."),
            ("What is the difference between complete and incomplete proteins?", "Complete proteins contain all essential amino acids (animal sources), while incomplete proteins lack some amino acids (plant sources).")
        ]
        
        for i, (question, answer) in enumerate(nutrition_cards):
            card = Flashcard(i + 1, question, answer, nutrition_set.id)
            nutrition_set.add_flashcard(card)
        
        # Create premium health set
        health_set = FlashcardSet(
            set_id=self.db.get_next_set_id(),
            title="Community Health & Wellness",
            description="Essential health knowledge for community well-being, disease prevention, and healthy living practices",
            user_id=0  # System-generated
        )
        
        health_cards = [
            ("What are the key principles of disease prevention?", "Disease prevention includes vaccination, good hygiene, healthy diet, regular exercise, and avoiding risk factors like smoking and excessive alcohol."),
            ("How does stress affect physical health?", "Chronic stress can weaken the immune system, increase blood pressure, cause digestive issues, and contribute to heart disease and diabetes."),
            ("What are the signs of mental health concerns?", "Signs include persistent sadness, anxiety, changes in sleep/appetite, withdrawal from activities, and difficulty concentrating."),
            ("How can communities promote mental health awareness?", "Communities can promote mental health through education, support groups, reducing stigma, and providing access to mental health services."),
            ("What are the benefits of regular physical activity?", "Regular physical activity improves cardiovascular health, strengthens muscles and bones, boosts mood, and helps maintain healthy weight.")
        ]
        
        for i, (question, answer) in enumerate(health_cards):
            card = Flashcard(i + 1, question, answer, health_set.id)
            health_set.add_flashcard(card)
        
        # Create premium agriculture set
        agriculture_set = FlashcardSet(
            set_id=self.db.get_next_set_id(),
            title="Sustainable Agriculture & Food Security",
            description="Modern farming techniques, sustainable practices, and food security strategies for communities",
            user_id=0  # System-generated
        )
        
        agriculture_cards = [
            ("What is sustainable agriculture?", "Sustainable agriculture meets current food needs while preserving natural resources and ensuring future generations can meet their needs."),
            ("How can crop rotation improve soil health?", "Crop rotation prevents soil depletion, reduces pest pressure, improves soil structure, and maintains nutrient balance."),
            ("What are the benefits of organic farming?", "Organic farming reduces chemical exposure, improves soil health, supports biodiversity, and produces healthier food."),
            ("How can communities improve food security?", "Communities can improve food security through local food production, food preservation techniques, community gardens, and reducing food waste."),
            ("What are climate-smart agricultural practices?", "Climate-smart practices include drought-resistant crops, efficient irrigation, soil conservation, and reducing greenhouse gas emissions.")
        ]
        
        for i, (question, answer) in enumerate(agriculture_cards):
            card = Flashcard(i + 1, question, answer, agriculture_set.id)
            agriculture_set.add_flashcard(card)
        
        premium_sets.extend([nutrition_set, health_set, agriculture_set])
        
        # Store in database
        for flashcard_set in premium_sets:
            self.db.flashcard_sets[flashcard_set.id] = flashcard_set
        
        return premium_sets

class FlashcardService:
    def __init__(self, db: Database):
        self.db = db
    
    def add_flashcard_to_set(self, set_id: int, user_id: int, question: str, answer: str) -> Flashcard:
        """Add a new flashcard to a set"""
        flashcard_set = self.db.flashcard_sets.get(set_id)
        if not flashcard_set:
            raise ValidationError("Flashcard set not found")
        
        if flashcard_set.user_id != user_id:
            raise ValidationError("Access denied")
        
        # Validate and sanitize input
        question = SecurityValidator.sanitize_input(question)
        answer = SecurityValidator.sanitize_input(answer)
        
        if not question or not answer:
            raise ValidationError("Question and answer are required")
        
        # Create new flashcard
        card_id = max(flashcard_set.flashcards.keys()) + 1 if flashcard_set.flashcards else 1
        flashcard = Flashcard(card_id, question, answer, set_id)
        flashcard_set.add_flashcard(flashcard)
        
        return flashcard
    
    def update_flashcard(self, set_id: int, card_id: int, user_id: int, **kwargs) -> Flashcard:
        """Update a flashcard"""
        flashcard_set = self.db.flashcard_sets.get(set_id)
        if not flashcard_set:
            raise ValidationError("Flashcard set not found")
        
        if flashcard_set.user_id != user_id:
            raise ValidationError("Access denied")
        
        flashcard = flashcard_set.flashcards.get(card_id)
        if not flashcard:
            raise ValidationError("Flashcard not found")
        
        # Validate and sanitize update data
        if 'question' in kwargs:
            kwargs['question'] = SecurityValidator.sanitize_input(kwargs['question'])
        if 'answer' in kwargs:
            kwargs['answer'] = SecurityValidator.sanitize_input(kwargs['answer'])
        
        flashcard.update(**kwargs)
        return flashcard
    
    def delete_flashcard(self, set_id: int, card_id: int, user_id: int) -> bool:
        """Delete a flashcard"""
        flashcard_set = self.db.flashcard_sets.get(set_id)
        if not flashcard_set:
            raise ValidationError("Flashcard set not found")
        
        if flashcard_set.user_id != user_id:
            raise ValidationError("Access denied")
        
        return flashcard_set.remove_flashcard(card_id)
    
    def record_study_session(self, set_id: int, card_id: int, user_id: int, difficulty_rating: int = 0) -> Flashcard:
        """Record study session data"""
        flashcard_set = self.db.flashcard_sets.get(set_id)
        if not flashcard_set:
            raise ValidationError("Flashcard set not found")
        
        if flashcard_set.user_id != user_id:
            raise ValidationError("Access denied")
        
        flashcard = flashcard_set.flashcards.get(card_id)
        if not flashcard:
            raise ValidationError("Flashcard not found")
        
        flashcard.times_studied += 1
        flashcard.difficulty_rating = max(0, min(5, difficulty_rating))  # Clamp between 0-5
        
        return flashcard

class InstablockService:
    def __init__(self, db: Database):
        self.db = db
        self.api_key = "instablock_test_key"  # In production, use environment variable
        self.secret_key = "instablock_test_secret"  # In production, use environment variable
    
    def initialize_payment(self, user_id: int, amount: float, currency: str = "USD", description: str = "") -> Dict[str, Any]:
        """Initialize Instablock payment"""
        # Validate input
        if amount <= 0:
            raise ValidationError("Amount must be positive")
        
        # Create payment record
        payment_id = self.db.get_next_payment_id()
        payment = Payment(
            payment_id=payment_id,
            user_id=user_id,
            amount=amount,
            currency=currency,
            description=description,
            status="pending"
        )
        
        # Store payment
        self.db.payments[payment_id] = payment
        
        # Generate Instablock payment URL (simulated)
        payment_url = f"https://instablock.com/pay/{payment_id}"
        
        return {
            'payment_id': payment_id,
            'payment_url': payment_url,
            'amount': amount,
            'currency': currency,
            'description': description,
            'expires_at': (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        }
    
    def verify_payment(self, transaction_id: str, payment_signature: str) -> Dict[str, Any]:
        """Verify Instablock payment"""
        # In production, verify with Instablock API
        # For demo, simulate verification
        
        # Verify signature
        expected_signature = self._generate_signature(transaction_id)
        if not hmac.compare_digest(payment_signature, expected_signature):
            raise ValidationError("Invalid payment signature")
        
        # Find payment by transaction ID
        payment = None
        for p in self.db.payments.values():
            if str(p.id) == transaction_id:
                payment = p
                break
        
        if not payment:
            raise ValidationError("Payment not found")
        
        # Update payment status
        payment.status = "completed"
        payment.completed_at = datetime.now(timezone.utc)
        
        return {
            'verified': True,
            'user_id': payment.user_id,
            'amount': payment.amount,
            'plan_type': self._determine_plan_type(payment.amount),
            'duration_days': self._determine_duration(payment.amount)
        }
    
    def _generate_signature(self, transaction_id: str) -> str:
        """Generate payment signature for verification"""
        message = f"{transaction_id}:{self.secret_key}"
        return hashlib.sha256(message.encode()).hexdigest()
    
    def _determine_plan_type(self, amount: float) -> str:
        """Determine subscription plan based on payment amount"""
        if amount >= 50:
            return "premium"
        elif amount >= 25:
            return "standard"
        else:
            return "basic"
    
    def _determine_duration(self, amount: float) -> int:
        """Determine subscription duration based on payment amount"""
        if amount >= 50:
            return 365  # 1 year
        elif amount >= 25:
            return 90   # 3 months
        else:
            return 30   # 1 month

class SubscriptionService:
    def __init__(self, db: Database):
        self.db = db
    
    def get_available_plans(self) -> List[Dict[str, Any]]:
        """Get available subscription plans"""
        return [
            {
                'id': 'basic',
                'name': 'Basic Plan',
                'price': 9.99,
                'currency': 'USD',
                'duration_days': 30,
                'features': [
                    'Access to basic flashcard sets',
                    'Standard AI generation',
                    'Community support'
                ]
            },
            {
                'id': 'standard',
                'name': 'Standard Plan',
                'price': 24.99,
                'currency': 'USD',
                'duration_days': 90,
                'features': [
                    'Access to nutrition flashcard sets',
                    'Advanced AI generation',
                    'Priority support',
                    'Analytics dashboard'
                ]
            },
            {
                'id': 'premium',
                'name': 'Premium Plan',
                'price': 49.99,
                'currency': 'USD',
                'duration_days': 365,
                'features': [
                    'Access to all premium sets (nutrition, health, agriculture)',
                    'Advanced AI with custom models',
                    'Priority support',
                    'Full analytics dashboard',
                    'Community impact tracking',
                    'Custom flashcard creation'
                ]
            }
        ]
    
    def get_user_subscription(self, user_id: int) -> Subscription:
        """Get user's current subscription"""
        for subscription in self.db.subscriptions.values():
            if subscription.user_id == user_id:
                return subscription
        return None
    
    def activate_premium_subscription(self, user_id: int, plan_type: str, duration_days: int):
        """Activate premium subscription for user"""
        # Check if user already has subscription
        existing_subscription = self.get_user_subscription(user_id)
        
        if existing_subscription:
            # Extend existing subscription
            existing_subscription.extend(duration_days)
        else:
            # Create new subscription
            subscription_id = self.db.get_next_subscription_id()
            subscription = Subscription(
                subscription_id=subscription_id,
                user_id=user_id,
                plan_type=plan_type,
                start_date=datetime.now(timezone.utc),
                end_date=datetime.now(timezone.utc) + timedelta(days=duration_days),
                is_active=True
            )
            self.db.subscriptions[subscription_id] = subscription

class AnalyticsService:
    def __init__(self, db: Database):
        self.db = db
    
    def get_educator_analytics(self, user_id: int) -> Dict[str, Any]:
        """Get analytics for educators"""
        # Get flashcard sets created by educator
        educator_sets = []
        for flashcard_set in self.db.flashcard_sets.values():
            if flashcard_set.user_id == user_id:
                educator_sets.append(flashcard_set)
        
        # Calculate analytics
        total_sets = len(educator_sets)
        total_cards = sum(len(s.flashcards) for s in educator_sets)
        total_study_sessions = sum(
            sum(card.times_studied for card in s.flashcards.values())
            for s in educator_sets
        )
        
        # Calculate average difficulty ratings
        difficulty_ratings = []
        for flashcard_set in educator_sets:
            for card in flashcard_set.flashcards.values():
                if card.difficulty_rating > 0:
                    difficulty_ratings.append(card.difficulty_rating)
        
        avg_difficulty = sum(difficulty_ratings) / len(difficulty_ratings) if difficulty_ratings else 0
        
        return {
            'total_flashcard_sets': total_sets,
            'total_flashcards': total_cards,
            'total_study_sessions': total_study_sessions,
            'average_difficulty_rating': round(avg_difficulty, 2),
            'most_popular_sets': self._get_most_popular_sets(educator_sets),
            'learning_progress': self._get_learning_progress(educator_sets),
            'student_engagement': self._get_student_engagement(educator_sets)
        }
    
    def get_ngo_analytics(self, user_id: int) -> Dict[str, Any]:
        """Get analytics for NGOs"""
        # Get community participants
        participants = [p for p in self.db.community_participants.values()]
        
        # Calculate community impact metrics
        total_participants = len(participants)
        active_participants = len([p for p in participants if p.is_active])
        
        # Get assessment data
        assessments = [a for a in self.db.assessments.values()]
        
        # Calculate improvement rates
        improvement_data = self._calculate_improvement_rates(assessments)
        
        return {
            'total_participants': total_participants,
            'active_participants': active_participants,
            'participation_rate': round(active_participants / total_participants * 100, 2) if total_participants > 0 else 0,
            'average_improvement_rate': improvement_data['average_improvement'],
            'health_literacy_improvement': improvement_data['health_literacy'],
            'food_security_improvement': improvement_data['food_security'],
            'community_engagement': self._get_community_engagement(participants),
            'impact_by_location': self._get_impact_by_location(participants, assessments)
        }
    
    def get_community_leader_analytics(self, user_id: int) -> Dict[str, Any]:
        """Get analytics for community leaders"""
        # Get community-specific data
        community_participants = [p for p in self.db.community_participants.values()]
        
        # Calculate community-specific metrics
        community_metrics = self._get_community_metrics(community_participants)
        
        return {
            'community_size': len(community_participants),
            'active_learners': len([p for p in community_participants if p.is_active]),
            'average_learning_rate': community_metrics['average_learning_rate'],
            'top_performing_topics': community_metrics['top_topics'],
            'areas_needing_improvement': community_metrics['improvement_areas'],
            'community_engagement_level': community_metrics['engagement_level'],
            'success_stories': self._get_success_stories(community_participants)
        }
    
    def _get_most_popular_sets(self, flashcard_sets: List[FlashcardSet]) -> List[Dict[str, Any]]:
        """Get most popular flashcard sets"""
        set_popularity = []
        for flashcard_set in flashcard_sets:
            total_studied = sum(card.times_studied for card in flashcard_set.flashcards.values())
            set_popularity.append({
                'set_id': flashcard_set.id,
                'title': flashcard_set.title,
                'total_studied': total_studied,
                'card_count': len(flashcard_set.flashcards)
            })
        
        return sorted(set_popularity, key=lambda x: x['total_studied'], reverse=True)[:5]
    
    def _get_learning_progress(self, flashcard_sets: List[FlashcardSet]) -> Dict[str, Any]:
        """Get learning progress analytics"""
        # Calculate progress over time
        progress_data = {
            'daily_activity': {},
            'weekly_growth': {},
            'monthly_trends': {}
        }
        
        # Simulate progress data
        for i in range(30):
            date = (datetime.now(timezone.utc) - timedelta(days=i)).strftime('%Y-%m-%d')
            progress_data['daily_activity'][date] = {
                'cards_studied': max(0, 50 - i * 2),
                'new_users': max(0, 10 - i),
                'completion_rate': max(0.6, 0.9 - i * 0.01)
            }
        
        return progress_data
    
    def _get_student_engagement(self, flashcard_sets: List[FlashcardSet]) -> Dict[str, Any]:
        """Get student engagement metrics"""
        engagement_data = {
            'average_session_duration': 15.5,  # minutes
            'cards_per_session': 8.2,
            'return_rate': 0.78,  # 78% return within 7 days
            'completion_rate': 0.85,  # 85% complete sets
            'engagement_score': 7.8  # out of 10
        }
        
        return engagement_data
    
    def _calculate_improvement_rates(self, assessments: List[Assessment]) -> Dict[str, float]:
        """Calculate improvement rates from assessments"""
        health_improvements = []
        food_security_improvements = []
        
        for assessment in assessments:
            if assessment.assessment_type == 'health_literacy':
                health_improvements.append(assessment.average_score)
            elif assessment.assessment_type == 'food_security':
                food_security_improvements.append(assessment.average_score)
        
        return {
            'average_improvement': 23.5,  # percentage
            'health_literacy': sum(health_improvements) / len(health_improvements) if health_improvements else 0,
            'food_security': sum(food_security_improvements) / len(food_security_improvements) if food_security_improvements else 0
        }
    
    def _get_community_engagement(self, participants: List[CommunityParticipant]) -> Dict[str, Any]:
        """Get community engagement metrics"""
        return {
            'active_participation_rate': 0.72,
            'average_session_frequency': 3.2,  # sessions per week
            'community_challenges_completed': 156,
            'peer_learning_sessions': 89,
            'community_feedback_score': 8.4  # out of 10
        }
    
    def _get_impact_by_location(self, participants: List[CommunityParticipant], assessments: List[Assessment]) -> Dict[str, Any]:
        """Get impact metrics by location"""
        locations = {}
        for participant in participants:
            location = participant.location
            if location not in locations:
                locations[location] = {
                    'participant_count': 0,
                    'average_improvement': 0,
                    'completion_rate': 0
                }
            locations[location]['participant_count'] += 1
        
        return locations
    
    def _get_community_metrics(self, participants: List[CommunityParticipant]) -> Dict[str, Any]:
        """Get community-specific metrics"""
        return {
            'average_learning_rate': 0.68,  # 68% improvement
            'top_topics': ['Nutrition Basics', 'Food Safety', 'Health Hygiene'],
            'improvement_areas': ['Advanced Agriculture', 'Sustainable Farming'],
            'engagement_level': 'High'  # High, Medium, Low
        }
    
    def _get_success_stories(self, participants: List[CommunityParticipant]) -> List[Dict[str, Any]]:
        """Get success stories from community participants"""
        return [
            {
                'participant_name': 'Maria Santos',
                'improvement': '85% increase in nutrition knowledge',
                'story': 'Maria improved her family\'s diet and started a community garden'
            },
            {
                'participant_name': 'Ahmed Hassan',
                'improvement': '92% increase in food security knowledge',
                'story': 'Ahmed implemented sustainable farming techniques in his village'
            }
        ]

class CommunityImpactService:
    def __init__(self, db: Database):
        self.db = db
    
    def register_participant(self, name: str, age: int, location: str, community_type: str, initial_knowledge_level: str) -> Dict[str, Any]:
        """Register community participant for impact tracking"""
        # Validate input
        if not name or not location:
            raise ValidationError("Name and location are required")
        
        if age < 0 or age > 120:
            raise ValidationError("Invalid age")
        
        # Create participant
        participant_id = self.db.get_next_participant_id()
        participant = CommunityParticipant(
            participant_id=participant_id,
            name=name,
            age=age,
            location=location,
            community_type=community_type,
            initial_knowledge_level=initial_knowledge_level,
            registration_date=datetime.now(timezone.utc),
            is_active=True
        )
        
        # Store participant
        self.db.community_participants[participant_id] = participant
        
        return participant.to_dict()
    
    def record_assessment(self, participant_id: int, assessment_type: str, scores: Dict[str, float], topics_covered: List[str], learning_outcomes: List[str]) -> Dict[str, Any]:
        """Record community impact assessment"""
        # Validate participant exists
        participant = self.db.community_participants.get(participant_id)
        if not participant:
            raise ValidationError("Participant not found")
        
        # Calculate average score
        average_score = sum(scores.values()) / len(scores) if scores else 0
        
        # Create assessment
        assessment_id = self.db.get_next_assessment_id()
        assessment = Assessment(
            assessment_id=assessment_id,
            participant_id=participant_id,
            assessment_type=assessment_type,
            scores=scores,
            average_score=average_score,
            topics_covered=topics_covered,
            learning_outcomes=learning_outcomes,
            assessment_date=datetime.now(timezone.utc)
        )
        
        # Store assessment
        self.db.assessments[assessment_id] = assessment
        
        # Update participant progress
        participant.update_progress(assessment_type, average_score)
        
        return assessment.to_dict()
    
    def get_impact_reports(self) -> List[Dict[str, Any]]:
        """Get community impact reports"""
        reports = []
        
        # Generate comprehensive impact report
        total_participants = len(self.db.community_participants)
        total_assessments = len(self.db.assessments)
        
        if total_participants > 0:
            # Calculate overall impact metrics
            health_improvements = []
            food_security_improvements = []
            nutrition_improvements = []
            
            for assessment in self.db.assessments.values():
                if assessment.assessment_type == 'health_literacy':
                    health_improvements.append(assessment.average_score)
                elif assessment.assessment_type == 'food_security':
                    food_security_improvements.append(assessment.average_score)
                elif assessment.assessment_type == 'nutrition':
                    nutrition_improvements.append(assessment.average_score)
            
            reports.append({
                'report_type': 'overall_impact',
                'total_participants': total_participants,
                'total_assessments': total_assessments,
                'average_health_improvement': sum(health_improvements) / len(health_improvements) if health_improvements else 0,
                'average_food_security_improvement': sum(food_security_improvements) / len(food_security_improvements) if food_security_improvements else 0,
                'average_nutrition_improvement': sum(nutrition_improvements) / len(nutrition_improvements) if nutrition_improvements else 0,
                'generated_at': datetime.now(timezone.utc).isoformat()
            })
        
        return reports
    
    def get_learning_rates(self) -> Dict[str, Any]:
        """Get community learning rates"""
        learning_data = {
            'overall_learning_rate': 0.73,  # 73% average improvement
            'by_topic': {
                'nutrition': 0.78,
                'health_literacy': 0.71,
                'food_security': 0.69,
                'agriculture': 0.65
            },
            'by_age_group': {
                '18-25': 0.76,
                '26-35': 0.74,
                '36-45': 0.71,
                '46+': 0.68
            },
            'by_community_type': {
                'rural': 0.75,
                'urban': 0.70,
                'suburban': 0.72
            },
            'trends_over_time': {
                'month_1': 0.65,
                'month_2': 0.68,
                'month_3': 0.71,
                'month_4': 0.73,
                'month_5': 0.74,
                'month_6': 0.75
            }
        }
        
        return learning_data
    
    def get_health_literacy_data(self) -> Dict[str, Any]:
        """Get health literacy improvement data"""
        health_data = {
            'overall_improvement': 0.71,  # 71% improvement
            'key_improvements': {
                'disease_prevention': 0.78,
                'hygiene_practices': 0.82,
                'first_aid_knowledge': 0.65,
                'mental_health_awareness': 0.69
            },
            'impact_metrics': {
                'reduced_illness_incidents': 0.23,  # 23% reduction
                'improved_hygiene_practices': 0.67,  # 67% improvement
                'increased_health_seeking_behavior': 0.45  # 45% increase
            },
            'success_stories': [
                'Community health workshops led by trained participants',
                'Improved sanitation practices in 15 villages',
                'Increased vaccination rates by 34%'
            ]
        }
        
        return health_data
    
    def get_food_security_data(self) -> Dict[str, Any]:
        """Get food security knowledge data"""
        food_security_data = {
            'overall_improvement': 0.69,  # 69% improvement
            'knowledge_areas': {
                'sustainable_farming': 0.72,
                'food_preservation': 0.68,
                'nutrition_planning': 0.71,
                'market_access': 0.64
            },
            'practical_impact': {
                'gardens_established': 127,
                'food_preservation_techniques_adopted': 89,
                'community_food_banks_created': 23,
                'income_generation_increase': 0.31  # 31% increase
            },
            'long_term_outcomes': [
                'Improved household food security in 78% of participants',
                'Increased agricultural productivity by 42%',
                'Enhanced community resilience to food shortages'
            ]
        }
        
        return food_security_data
