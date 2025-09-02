import jwt
import secrets
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
from models import User, Session, Database

class AuthService:
    def __init__(self, db: Database, secret_key: str = None):
        self.db = db
        self.secret_key = secret_key or secrets.token_hex(32)
        self.token_expiry_hours = 24
        self.refresh_token_expiry_days = 30
        self.max_login_attempts = 5
        self.lockout_duration_minutes = 15
        self.login_attempts = {}  # Track failed login attempts

    def register_user(self, username: str, email: str, password: str, role: str = "user") -> Dict[str, Any]:
        """Register a new user"""
        # Validate input
        if not username or not email or not password:
            return {"success": False, "error": "All fields are required"}
        
        if len(password) < 8:
            return {"success": False, "error": "Password must be at least 8 characters long"}
        
        # Check if user already exists
        if self.db.get_user_by_email(email):
            return {"success": False, "error": "Email already registered"}
        
        if self.db.get_user_by_username(username):
            return {"success": False, "error": "Username already taken"}
        
        # Create user
        try:
            user = self.db.create_user(username, email, password, role)
            return {
                "success": True,
                "user": user.to_dict(),
                "message": "User registered successfully"
            }
        except Exception as e:
            return {"success": False, "error": f"Registration failed: {str(e)}"}

    def login_user(self, email: str, password: str, ip_address: str = None, user_agent: str = None) -> Dict[str, Any]:
        """Authenticate user and create session"""
        # Check for account lockout
        if self._is_account_locked(email):
            return {"success": False, "error": "Account temporarily locked due to too many failed attempts"}
        
        # Find user
        user = self.db.get_user_by_email(email)
        if not user:
            self._record_failed_attempt(email)
            return {"success": False, "error": "Invalid email or password"}
        
        # Verify password
        if not user.verify_password(password):
            self._record_failed_attempt(email)
            return {"success": False, "error": "Invalid email or password"}
        
        # Check if user is active
        if not user.is_active:
            return {"success": False, "error": "Account is deactivated"}
        
        # Clear failed attempts on successful login
        self._clear_failed_attempts(email)
        
        # Update last login
        user.last_login = datetime.now(timezone.utc)
        
        # Create session
        session = self._create_session(user.id, ip_address, user_agent)
        
        # Generate tokens
        access_token = self._generate_access_token(user, session.id)
        refresh_token = self._generate_refresh_token(user.id, session.id)
        
        return {
            "success": True,
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token,
            "session_id": session.id,
            "expires_at": session.expires_at.isoformat()
        }

    def logout_user(self, session_id: str) -> Dict[str, Any]:
        """Logout user by invalidating session"""
        session = self.db.get_session_by_id(session_id)
        if session:
            self.db.invalidate_session(session_id)
            return {"success": True, "message": "Logged out successfully"}
        return {"success": False, "error": "Invalid session"}

    def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """Refresh access token using refresh token"""
        try:
            # Decode refresh token
            payload = jwt.decode(refresh_token, self.secret_key, algorithms=["HS256"])
            user_id = payload.get("user_id")
            session_id = payload.get("session_id")
            
            if not user_id or not session_id:
                return {"success": False, "error": "Invalid refresh token"}
            
            # Verify session exists and is valid
            session = self.db.get_session_by_id(session_id)
            if not session or not session.is_active or session.is_expired():
                return {"success": False, "error": "Session expired"}
            
            # Get user
            user = self.db.get_user_by_id(user_id)
            if not user or not user.is_active:
                return {"success": False, "error": "User not found or inactive"}
            
            # Generate new access token
            new_access_token = self._generate_access_token(user, session_id)
            
            return {
                "success": True,
                "access_token": new_access_token,
                "expires_at": session.expires_at.isoformat()
            }
            
        except jwt.ExpiredSignatureError:
            return {"success": False, "error": "Refresh token expired"}
        except jwt.InvalidTokenError:
            return {"success": False, "error": "Invalid refresh token"}

    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify access token and return user info"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            user_id = payload.get("user_id")
            session_id = payload.get("session_id")
            
            if not user_id or not session_id:
                return {"success": False, "error": "Invalid token"}
            
            # Verify session
            session = self.db.get_session_by_id(session_id)
            if not session or not session.is_active or session.is_expired():
                return {"success": False, "error": "Session expired"}
            
            # Get user
            user = self.db.get_user_by_id(user_id)
            if not user or not user.is_active:
                return {"success": False, "error": "User not found or inactive"}
            
            return {
                "success": True,
                "user": user.to_dict(),
                "session": session.to_dict()
            }
            
        except jwt.ExpiredSignatureError:
            return {"success": False, "error": "Token expired"}
        except jwt.InvalidTokenError:
            return {"success": False, "error": "Invalid token"}

    def change_password(self, user_id: int, current_password: str, new_password: str) -> Dict[str, Any]:
        """Change user password"""
        user = self.db.get_user_by_id(user_id)
        if not user:
            return {"success": False, "error": "User not found"}
        
        # Verify current password
        if not user.verify_password(current_password):
            return {"success": False, "error": "Current password is incorrect"}
        
        # Validate new password
        if len(new_password) < 8:
            return {"success": False, "error": "New password must be at least 8 characters long"}
        
        # Set new password
        user.set_password(new_password)
        
        # Invalidate all sessions for security
        self.db.invalidate_all_user_sessions(user_id)
        
        return {"success": True, "message": "Password changed successfully"}

    def enable_two_factor(self, user_id: int) -> Dict[str, Any]:
        """Enable two-factor authentication for user"""
        user = self.db.get_user_by_id(user_id)
        if not user:
            return {"success": False, "error": "User not found"}
        
        if user.two_factor_enabled:
            return {"success": False, "error": "Two-factor authentication already enabled"}
        
        # Generate secret
        secret = user.generate_two_factor_secret()
        user.two_factor_enabled = True
        
        return {
            "success": True,
            "secret": secret,
            "qr_code_url": f"otpauth://totp/FlashcardApp:{user.email}?secret={secret}&issuer=FlashcardApp",
            "message": "Two-factor authentication enabled"
        }

    def verify_two_factor(self, user_id: int, code: str) -> Dict[str, Any]:
        """Verify two-factor authentication code"""
        user = self.db.get_user_by_id(user_id)
        if not user or not user.two_factor_enabled:
            return {"success": False, "error": "Two-factor authentication not enabled"}
        
        # In a real implementation, you would use a TOTP library
        # For demo purposes, we'll use a simple verification
        if code == "123456":  # Demo code
            return {"success": True, "message": "Two-factor authentication verified"}
        else:
            return {"success": False, "error": "Invalid verification code"}

    def check_permission(self, user_id: int, permission: str) -> bool:
        """Check if user has specific permission"""
        user = self.db.get_user_by_id(user_id)
        if not user:
            return False
        return user.has_permission(permission)

    def check_feature_access(self, user_id: int, feature: str) -> bool:
        """Check if user can access specific feature"""
        return self.db.can_user_access_feature(user_id, feature)

    def get_user_permissions(self, user_id: int) -> Dict[str, Any]:
        """Get user permissions and role information"""
        user = self.db.get_user_by_id(user_id)
        if not user:
            return {"success": False, "error": "User not found"}
        
        return {
            "success": True,
            "role": user.role,
            "permissions": user.permissions,
            "features": {
                "flashcard_generation": user.can_access_feature("flashcard_generation"),
                "premium_content": user.can_access_feature("premium_content"),
                "analytics_dashboard": user.can_access_feature("analytics_dashboard"),
                "community_impact": user.can_access_feature("community_impact"),
                "user_management": user.can_access_feature("user_management"),
                "data_export": user.can_access_feature("data_export"),
                "subscription_management": user.can_access_feature("subscription_management")
            }
        }

    def _create_session(self, user_id: int, ip_address: str = None, user_agent: str = None) -> Session:
        """Create a new session for user"""
        expires_at = datetime.now(timezone.utc) + timedelta(hours=self.token_expiry_hours)
        session = self.db.create_session(user_id, expires_at, ip_address, user_agent)
        return session

    def _generate_access_token(self, user: User, session_id: str) -> str:
        """Generate JWT access token"""
        payload = {
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "session_id": session_id,
            "exp": datetime.now(timezone.utc) + timedelta(hours=self.token_expiry_hours),
            "iat": datetime.now(timezone.utc)
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")

    def _generate_refresh_token(self, user_id: int, session_id: str) -> str:
        """Generate JWT refresh token"""
        payload = {
            "user_id": user_id,
            "session_id": session_id,
            "exp": datetime.now(timezone.utc) + timedelta(days=self.refresh_token_expiry_days),
            "iat": datetime.now(timezone.utc)
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")

    def _record_failed_attempt(self, email: str):
        """Record failed login attempt"""
        if email not in self.login_attempts:
            self.login_attempts[email] = {"count": 0, "first_attempt": datetime.now(timezone.utc)}
        
        self.login_attempts[email]["count"] += 1
        self.login_attempts[email]["last_attempt"] = datetime.now(timezone.utc)

    def _clear_failed_attempts(self, email: str):
        """Clear failed login attempts"""
        if email in self.login_attempts:
            del self.login_attempts[email]

    def _is_account_locked(self, email: str) -> bool:
        """Check if account is locked due to too many failed attempts"""
        if email not in self.login_attempts:
            return False
        
        attempts = self.login_attempts[email]
        if attempts["count"] >= self.max_login_attempts:
            lockout_until = attempts["first_attempt"] + timedelta(minutes=self.lockout_duration_minutes)
            if datetime.now(timezone.utc) < lockout_until:
                return True
            else:
                # Reset attempts after lockout period
                self._clear_failed_attempts(email)
        
        return False

    def cleanup_expired_sessions(self):
        """Clean up expired sessions"""
        self.db.cleanup_expired_sessions()

    def get_active_sessions(self, user_id: int) -> list:
        """Get all active sessions for user"""
        return self.db.get_active_sessions_for_user(user_id)

    def revoke_session(self, session_id: str) -> bool:
        """Revoke a specific session"""
        session = self.db.get_session_by_id(session_id)
        if session:
            self.db.invalidate_session(session_id)
            return True
        return False

    def revoke_all_sessions(self, user_id: int) -> bool:
        """Revoke all sessions for a user"""
        user = self.db.get_user_by_id(user_id)
        if user:
            self.db.invalidate_all_user_sessions(user_id)
            return True
        return False
