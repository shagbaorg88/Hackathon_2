from datetime import datetime, timezone
import hashlib
import secrets
import json

class User:
    def __init__(self, user_id: int, username: str, email: str, role: str = "user", permissions: list = None):
        self.id = user_id
        self.username = username
        self.email = email
        self.role = role
        self.permissions = permissions or self._get_default_permissions(role)
        self.created_at = datetime.now(timezone.utc)
        self.last_login = None
        self.is_active = True
        self.email_verified = False
        self.password_hash = None
        self.two_factor_enabled = False
        self.two_factor_secret = None

    def _get_default_permissions(self, role: str) -> list:
        """Get default permissions based on user role"""
        role_permissions = {
            "admin": [
                "read:all", "write:all", "delete:all", "manage:users", 
                "manage:subscriptions", "view:analytics", "manage:content",
                "export:data", "manage:community", "view:reports"
            ],
            "educator": [
                "read:flashcards", "write:flashcards", "read:analytics", 
                "view:student_progress", "export:own_data", "manage:own_content"
            ],
            "ngo_worker": [
                "read:community_data", "write:community_data", "view:impact_reports",
                "manage:participants", "export:community_data", "view:analytics"
            ],
            "community_leader": [
                "read:community_data", "write:community_data", "view:local_reports",
                "manage:local_participants", "export:local_data"
            ],
            "premium_user": [
                "read:premium_content", "write:flashcards", "export:own_data",
                "view:basic_analytics", "access:advanced_features"
            ],
            "user": [
                "read:basic_content", "write:own_flashcards", "export:own_data"
            ]
        }
        return role_permissions.get(role, ["read:basic_content"])

    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission"""
        return permission in self.permissions

    def has_any_permission(self, permissions: list) -> bool:
        """Check if user has any of the specified permissions"""
        return any(self.has_permission(perm) for perm in permissions)

    def has_all_permissions(self, permissions: list) -> bool:
        """Check if user has all of the specified permissions"""
        return all(self.has_permission(perm) for perm in permissions)

    def can_access_feature(self, feature: str) -> bool:
        """Check if user can access specific feature"""
        feature_permissions = {
            "flashcard_generation": ["read:basic_content", "read:premium_content"],
            "premium_content": ["read:premium_content"],
            "analytics_dashboard": ["view:analytics", "view:basic_analytics"],
            "community_impact": ["read:community_data", "view:impact_reports"],
            "user_management": ["manage:users"],
            "data_export": ["export:data", "export:own_data", "export:community_data"],
            "subscription_management": ["manage:subscriptions"]
        }
        required_permissions = feature_permissions.get(feature, [])
        return self.has_any_permission(required_permissions)

    def set_password(self, password: str):
        """Set password with secure hashing"""
        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        self.password_hash = f"{salt}:{password_hash.hex()}"

    def verify_password(self, password: str) -> bool:
        """Verify password against stored hash"""
        if not self.password_hash:
            return False
        try:
            salt, stored_hash = self.password_hash.split(':')
            password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
            return password_hash.hex() == stored_hash
        except:
            return False

    def generate_two_factor_secret(self) -> str:
        """Generate two-factor authentication secret"""
        self.two_factor_secret = secrets.token_hex(16)
        return self.two_factor_secret

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'permissions': self.permissions,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'is_active': self.is_active,
            'email_verified': self.email_verified,
            'two_factor_enabled': self.two_factor_enabled
        }

class Session:
    def __init__(self, session_id: str, user_id: int, expires_at: datetime, ip_address: str = None, user_agent: str = None):
        self.id = session_id
        self.user_id = user_id
        self.created_at = datetime.now(timezone.utc)
        self.expires_at = expires_at
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.is_active = True
        self.last_activity = datetime.now(timezone.utc)

    def is_expired(self) -> bool:
        """Check if session has expired"""
        return datetime.now(timezone.utc) > self.expires_at

    def refresh(self, new_expires_at: datetime):
        """Refresh session expiration"""
        self.expires_at = new_expires_at
        self.last_activity = datetime.now(timezone.utc)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'created_at': self.created_at.isoformat(),
            'expires_at': self.expires_at.isoformat(),
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'is_active': self.is_active,
            'last_activity': self.last_activity.isoformat()
        }

class Permission:
    def __init__(self, permission_id: int, name: str, description: str, category: str):
        self.id = permission_id
        self.name = name
        self.description = description
        self.category = category
        self.created_at = datetime.now(timezone.utc)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'created_at': self.created_at.isoformat()
        }

class Role:
    def __init__(self, role_id: int, name: str, description: str, permissions: list = None):
        self.id = role_id
        self.name = name
        self.description = description
        self.permissions = permissions or []
        self.created_at = datetime.now(timezone.utc)

    def add_permission(self, permission: str):
        """Add permission to role"""
        if permission not in self.permissions:
            self.permissions.append(permission)

    def remove_permission(self, permission: str):
        """Remove permission from role"""
        if permission in self.permissions:
            self.permissions.remove(permission)

    def has_permission(self, permission: str) -> bool:
        """Check if role has specific permission"""
        return permission in self.permissions

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'permissions': self.permissions,
            'created_at': self.created_at.isoformat()
        }

class FlashcardSet:
    def __init__(self, set_id: int, title: str, description: str, user_id: int, is_public: bool = False, access_level: str = "public"):
        self.id = set_id
        self.title = title
        self.description = description
        self.user_id = user_id
        self.is_public = is_public
        self.access_level = access_level  # public, private, premium, community
        self.created_at = datetime.now(timezone.utc)
        self.updated_at = datetime.now(timezone.utc)
        self.flashcards = {}
        self.tags = []
        self.difficulty_level = "beginner"
        self.study_count = 0
        self.rating = 0.0

    def can_user_access(self, user: User) -> bool:
        """Check if user can access this flashcard set"""
        if self.is_public or self.user_id == user.id:
            return True
        
        if self.access_level == "premium" and user.role in ["premium_user", "educator", "admin"]:
            return True
            
        if self.access_level == "community" and user.role in ["ngo_worker", "community_leader", "admin"]:
            return True
            
        return False

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'user_id': self.user_id,
            'is_public': self.is_public,
            'access_level': self.access_level,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'flashcard_count': len(self.flashcards),
            'tags': self.tags,
            'difficulty_level': self.difficulty_level,
            'study_count': self.study_count,
            'rating': self.rating
        }

class Flashcard:
    def __init__(self, card_id: int, set_id: int, question: str, answer: str, user_id: int):
        self.id = card_id
        self.set_id = set_id
        self.question = question
        self.answer = answer
        self.user_id = user_id
        self.created_at = datetime.now(timezone.utc)
        self.updated_at = datetime.now(timezone.utc)
        self.difficulty_rating = 0
        self.study_count = 0
        self.last_studied = None
        self.tags = []

    def to_dict(self):
        return {
            'id': self.id,
            'set_id': self.set_id,
            'question': self.question,
            'answer': self.answer,
            'user_id': self.user_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'difficulty_rating': self.difficulty_rating,
            'study_count': self.study_count,
            'last_studied': self.last_studied.isoformat() if self.last_studied else None,
            'tags': self.tags
        }

class Subscription:
    def __init__(self, subscription_id: int, user_id: int, plan_type: str, status: str = "active"):
        self.id = subscription_id
        self.user_id = user_id
        self.plan_type = plan_type  # basic, standard, premium
        self.status = status  # active, cancelled, expired
        self.created_at = datetime.now(timezone.utc)
        self.expires_at = None
        self.features = self._get_plan_features(plan_type)

    def _get_plan_features(self, plan_type: str) -> list:
        """Get features for subscription plan"""
        plan_features = {
            "basic": ["basic_flashcards", "standard_ai", "community_support"],
            "standard": ["nutrition_flashcards", "advanced_ai", "priority_support", "analytics_dashboard"],
            "premium": ["all_premium_content", "custom_ai_models", "priority_support", "full_analytics", "community_impact_tracking", "custom_flashcards"]
        }
        return plan_features.get(plan_type, [])

    def is_active(self) -> bool:
        """Check if subscription is active"""
        if self.status != "active":
            return False
        if self.expires_at and datetime.now(timezone.utc) > self.expires_at:
            return False
        return True

    def has_feature(self, feature: str) -> bool:
        """Check if subscription has specific feature"""
        return feature in self.features

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'plan_type': self.plan_type,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'features': self.features,
            'is_active': self.is_active()
        }

class Payment:
    def __init__(self, payment_id: int, user_id: int, amount: float, currency: str, status: str = "pending"):
        self.id = payment_id
        self.user_id = user_id
        self.amount = amount
        self.currency = currency
        self.status = status  # pending, completed, failed, refunded
        self.payment_method = "instablock"
        self.transaction_id = None
        self.created_at = datetime.now(timezone.utc)
        self.completed_at = None

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'amount': self.amount,
            'currency': self.currency,
            'status': self.status,
            'payment_method': self.payment_method,
            'transaction_id': self.transaction_id,
            'created_at': self.created_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

class CommunityParticipant:
    def __init__(self, participant_id: int, name: str, age_group: str, community: str, registered_by: int):
        self.id = participant_id
        self.name = name
        self.age_group = age_group
        self.community = community
        self.registered_by = registered_by
        self.registered_at = datetime.now(timezone.utc)
        self.is_active = True
        self.initial_knowledge_level = "beginner"
        self.current_knowledge_level = "beginner"
        self.assessments = []

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'age_group': self.age_group,
            'community': self.community,
            'registered_by': self.registered_by,
            'registered_at': self.registered_at.isoformat(),
            'is_active': self.is_active,
            'initial_knowledge_level': self.initial_knowledge_level,
            'current_knowledge_level': self.current_knowledge_level,
            'assessment_count': len(self.assessments)
        }

class Assessment:
    def __init__(self, assessment_id: int, participant_id: int, topic: str, score: int, recorded_by: int):
        self.id = assessment_id
        self.participant_id = participant_id
        self.topic = topic
        self.score = score
        self.recorded_by = recorded_by
        self.recorded_at = datetime.now(timezone.utc)
        self.notes = ""

    def to_dict(self):
        return {
            'id': self.id,
            'participant_id': self.participant_id,
            'topic': self.topic,
            'score': self.score,
            'recorded_by': self.recorded_by,
            'recorded_at': self.recorded_at.isoformat(),
            'notes': self.notes
        }

class Database:
    def __init__(self):
        # Initialize data storage
        self.users = {}
        self.sessions = {}
        self.flashcard_sets = {}
        self.flashcards = {}
        self.subscriptions = {}
        self.payments = {}
        self.community_participants = {}
        self.assessments = {}
        self.roles = {}
        self.permissions = {}
        
        # Initialize ID counters
        self.next_user_id = 1
        self.next_session_id = 1
        self.next_set_id = 1
        self.next_card_id = 1
        self.next_subscription_id = 1
        self.next_payment_id = 1
        self.next_participant_id = 1
        self.next_assessment_id = 1
        self.next_role_id = 1
        self.next_permission_id = 1
        
        # Initialize default roles and permissions
        self._initialize_default_data()

    def _initialize_default_data(self):
        """Initialize default roles and permissions"""
        # Create default permissions
        default_permissions = [
            ("read:basic_content", "Read basic content", "content"),
            ("read:premium_content", "Read premium content", "content"),
            ("write:flashcards", "Create and edit flashcards", "content"),
            ("write:own_flashcards", "Create and edit own flashcards", "content"),
            ("delete:own_content", "Delete own content", "content"),
            ("view:analytics", "View analytics dashboard", "analytics"),
            ("view:basic_analytics", "View basic analytics", "analytics"),
            ("export:own_data", "Export own data", "data"),
            ("export:data", "Export all data", "data"),
            ("manage:users", "Manage users", "administration"),
            ("manage:subscriptions", "Manage subscriptions", "administration"),
            ("read:community_data", "Read community data", "community"),
            ("write:community_data", "Write community data", "community"),
            ("view:impact_reports", "View impact reports", "community"),
            ("manage:participants", "Manage participants", "community")
        ]
        
        for name, description, category in default_permissions:
            permission = Permission(self.next_permission_id, name, description, category)
            self.permissions[permission.id] = permission
            self.next_permission_id += 1

        # Create default roles
        default_roles = [
            ("admin", "System Administrator", ["read:all", "write:all", "delete:all", "manage:users", "manage:subscriptions", "view:analytics", "export:data"]),
            ("educator", "Educator", ["read:flashcards", "write:flashcards", "read:analytics", "view:student_progress", "export:own_data"]),
            ("ngo_worker", "NGO Worker", ["read:community_data", "write:community_data", "view:impact_reports", "manage:participants", "export:community_data"]),
            ("community_leader", "Community Leader", ["read:community_data", "write:community_data", "view:local_reports", "manage:local_participants"]),
            ("premium_user", "Premium User", ["read:premium_content", "write:flashcards", "export:own_data", "view:basic_analytics"]),
            ("user", "Regular User", ["read:basic_content", "write:own_flashcards", "export:own_data"])
        ]
        
        for name, description, permissions in default_roles:
            role = Role(self.next_role_id, name, description, permissions)
            self.roles[role.id] = role
            self.next_role_id += 1

        # Create demo admin user
        admin_user = User(self.next_user_id, "admin", "admin@flashcards.com", "admin")
        admin_user.set_password("admin123")
        admin_user.email_verified = True
        self.users[admin_user.id] = admin_user
        self.next_user_id += 1

    def get_next_user_id(self):
        user_id = self.next_user_id
        self.next_user_id += 1
        return user_id

    def get_next_session_id(self):
        session_id = self.next_session_id
        self.next_session_id += 1
        return session_id

    def get_next_set_id(self):
        set_id = self.next_set_id
        self.next_set_id += 1
        return set_id

    def get_next_card_id(self):
        card_id = self.next_card_id
        self.next_card_id += 1
        return card_id

    def get_next_subscription_id(self):
        subscription_id = self.next_subscription_id
        self.next_subscription_id += 1
        return subscription_id

    def get_next_payment_id(self):
        payment_id = self.next_payment_id
        self.next_payment_id += 1
        return payment_id

    def get_next_participant_id(self):
        participant_id = self.next_participant_id
        self.next_participant_id += 1
        return participant_id

    def get_next_assessment_id(self):
        assessment_id = self.next_assessment_id
        self.next_assessment_id += 1
        return assessment_id

    def get_user_by_id(self, user_id: int):
        return self.users.get(user_id)

    def get_user_by_email(self, email: str):
        for user in self.users.values():
            if user.email == email:
                return user
        return None

    def get_user_by_username(self, username: str):
        for user in self.users.values():
            if user.username == username:
                return user
        return None

    def get_session_by_id(self, session_id: str):
        return self.sessions.get(session_id)

    def get_active_sessions_for_user(self, user_id: int):
        active_sessions = []
        for session in self.sessions.values():
            if session.user_id == user_id and session.is_active and not session.is_expired():
                active_sessions.append(session)
        return active_sessions

    def create_user(self, username: str, email: str, password: str, role: str = "user"):
        """Create a new user with secure password"""
        user_id = self.get_next_user_id()
        user = User(user_id, username, email, role)
        user.set_password(password)
        self.users[user_id] = user
        return user

    def create_session(self, user_id: int, expires_at: datetime, ip_address: str = None, user_agent: str = None):
        """Create a new session for user"""
        session_id = secrets.token_hex(32)
        session = Session(session_id, user_id, expires_at, ip_address, user_agent)
        self.sessions[session_id] = session
        return session

    def invalidate_session(self, session_id: str):
        """Invalidate a session"""
        if session_id in self.sessions:
            self.sessions[session_id].is_active = False

    def invalidate_all_user_sessions(self, user_id: int):
        """Invalidate all sessions for a user"""
        for session in self.sessions.values():
            if session.user_id == user_id:
                session.is_active = False

    def cleanup_expired_sessions(self):
        """Remove expired sessions"""
        expired_sessions = []
        for session_id, session in self.sessions.items():
            if session.is_expired():
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del self.sessions[session_id]

    def get_flashcard_sets_for_user(self, user_id: int):
        """Get flashcard sets accessible to user"""
        user = self.get_user_by_id(user_id)
        if not user:
            return []
        
        accessible_sets = []
        for flashcard_set in self.flashcard_sets.values():
            if flashcard_set.can_user_access(user):
                accessible_sets.append(flashcard_set)
        
        return accessible_sets

    def get_user_subscription(self, user_id: int):
        """Get active subscription for user"""
        for subscription in self.subscriptions.values():
            if subscription.user_id == user_id and subscription.is_active():
                return subscription
        return None

    def can_user_access_feature(self, user_id: int, feature: str) -> bool:
        """Check if user can access specific feature"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        
        # Check subscription for premium features
        if feature in ["premium_content", "advanced_ai", "full_analytics"]:
            subscription = self.get_user_subscription(user_id)
            if not subscription or not subscription.is_active():
                return False
        
        return user.can_access_feature(feature)
