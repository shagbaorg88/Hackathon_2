from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import json
import os
import logging
from datetime import datetime, timezone

# Import our modules
from models import Database, FlashcardSet
from security import APIError, ValidationError, NotFoundError, UnauthorizedError, SecurityValidator, InputValidator, RateLimiter
from services import UserService, FlashcardSetService, FlashcardService
from simple_auth_service import SimpleAuthService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize CORS with security headers
CORS(app, origins=['http://127.0.0.1:5000', 'http://localhost:5000'])

# Initialize database and services
db = Database()
user_service = UserService(db)
flashcard_set_service = FlashcardSetService(db)
flashcard_service = FlashcardService(db)
auth_service = SimpleAuthService(db, app.config['SECRET_KEY'])
rate_limiter = RateLimiter()

# Global variable to store current user
current_user = None

# Error handling decorator
def handle_errors(f):
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except APIError as e:
            logger.error(f"API Error: {e.message}")
            return jsonify({
                'error': e.message,
                'error_code': e.error_code,
                'status': 'error',
                'timestamp': datetime.now(timezone.utc).isoformat()
            }), e.status_code
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'error_code': 'INTERNAL_ERROR',
                'status': 'error',
                'timestamp': datetime.now(timezone.utc).isoformat()
            }), 500
    wrapper.__name__ = f.__name__
    return wrapper

# Authentication decorator
def require_auth(f):
    def wrapper(*args, **kwargs):
        global current_user
        
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            raise UnauthorizedError("Authorization header required")
        
        token = auth_header.split(' ')[1]
        
        # Verify token
        result = auth_service.verify_token(token)
        if not result['success']:
            raise UnauthorizedError(result['error'])
        
        # Set current user
        current_user = result['user']
        request.user_id = current_user['id']
        request.user_role = current_user['role']
        request.user_permissions = current_user.get('permissions', [])
        
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

# Permission-based authorization decorator
def require_permission(permission):
    def decorator(f):
        def wrapper(*args, **kwargs):
            if not current_user:
                raise UnauthorizedError("Authentication required")
            
            if not auth_service.check_permission(current_user['id'], permission):
                raise UnauthorizedError(f"Permission '{permission}' required")
            
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

# Feature access decorator
def require_feature_access(feature):
    def decorator(f):
        def wrapper(*args, **kwargs):
            if not current_user:
                raise UnauthorizedError("Authentication required")
            
            if not auth_service.check_feature_access(current_user['id'], feature):
                raise UnauthorizedError(f"Access to feature '{feature}' not allowed")
            
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

# Role-based authorization decorator
def require_role(role):
    def decorator(f):
        def wrapper(*args, **kwargs):
            if not current_user:
                raise UnauthorizedError("Authentication required")
            
            if current_user['role'] != role and current_user['role'] != 'admin':
                raise UnauthorizedError(f"Role '{role}' required")
            
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

# Rate limiting decorator
def rate_limit(max_requests=100, window=3600):
    def decorator(f):
        def wrapper(*args, **kwargs):
            client_ip = request.remote_addr
            if not rate_limiter.is_allowed(client_ip, max_requests, window):
                raise ValidationError("Rate limit exceeded", 429)
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

# Routes
@app.route('/')
def index():
    """Serve the main application page"""
    return render_template('index.html')

# Authentication Endpoints
@app.route('/api/auth/register', methods=['POST'])
@handle_errors
@rate_limit(max_requests=10, window=3600)  # 10 registrations per hour
def register():
    """Register a new user - POST /api/auth/register"""
    data = request.get_json()
    
    if not data:
        raise ValidationError("Request body required")
    
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'user')
    
    # Validate input
    if not username or not email or not password:
        raise ValidationError("Username, email, and password are required")
    
    # Register user
    result = auth_service.register_user(username, email, password, role)
    
    if result['success']:
        return jsonify({
            'status': 'success',
            'message': result['message'],
            'data': {
                'user': result['user']
            }
        }), 201
    else:
        raise ValidationError(result['error'])

@app.route('/api/auth/login', methods=['POST'])
@handle_errors
@rate_limit(max_requests=20, window=3600)  # 20 login attempts per hour
def login():
    """Login user - POST /api/auth/login"""
    data = request.get_json()
    
    if not data:
        raise ValidationError("Request body required")
    
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        raise ValidationError("Email and password are required")
    
    # Get client information
    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent')
    
    # Login user
    result = auth_service.login_user(email, password, ip_address, user_agent)
    
    if result['success']:
        return jsonify({
            'status': 'success',
            'message': 'Login successful',
            'data': {
                'user': result['user'],
                'access_token': result['access_token'],
                'refresh_token': result['refresh_token'],
                'session_id': result['session_id'],
                'expires_at': result['expires_at']
            }
        })
    else:
        raise UnauthorizedError(result['error'])

@app.route('/api/auth/logout', methods=['POST'])
@handle_errors
@require_auth
def logout():
    """Logout user - POST /api/auth/logout"""
    session_id = request.headers.get('X-Session-ID')
    
    if not session_id:
        raise ValidationError("Session ID required")
    
    result = auth_service.logout_user(session_id)
    
    if result['success']:
        return jsonify({
            'status': 'success',
            'message': result['message']
        })
    else:
        raise ValidationError(result['error'])

@app.route('/api/auth/refresh', methods=['POST'])
@handle_errors
def refresh_token():
    """Refresh access token - POST /api/auth/refresh"""
    data = request.get_json()
    
    if not data or not data.get('refresh_token'):
        raise ValidationError("Refresh token required")
    
    refresh_token = data.get('refresh_token')
    result = auth_service.refresh_token(refresh_token)
    
    if result['success']:
        return jsonify({
            'status': 'success',
            'message': 'Token refreshed successfully',
            'data': {
                'access_token': result['access_token'],
                'expires_at': result['expires_at']
            }
        })
    else:
        raise UnauthorizedError(result['error'])

@app.route('/api/auth/me', methods=['GET'])
@handle_errors
@require_auth
def get_current_user():
    """Get current user information - GET /api/auth/me"""
    return jsonify({
        'status': 'success',
        'data': {
            'user': current_user,
            'permissions': auth_service.get_user_permissions(current_user['id'])
        }
    })

@app.route('/api/auth/change-password', methods=['POST'])
@handle_errors
@require_auth
def change_password():
    """Change user password - POST /api/auth/change-password"""
    data = request.get_json()
    
    if not data:
        raise ValidationError("Request body required")
    
    current_password = data.get('current_password')
    new_password = data.get('new_password')
    
    if not current_password or not new_password:
        raise ValidationError("Current password and new password are required")
    
    result = auth_service.change_password(current_user['id'], current_password, new_password)
    
    if result['success']:
        return jsonify({
            'status': 'success',
            'message': result['message']
        })
    else:
        raise ValidationError(result['error'])

@app.route('/api/auth/two-factor/enable', methods=['POST'])
@handle_errors
@require_auth
def enable_two_factor():
    """Enable two-factor authentication - POST /api/auth/two-factor/enable"""
    result = auth_service.enable_two_factor(current_user['id'])
    
    if result['success']:
        return jsonify({
            'status': 'success',
            'message': result['message'],
            'data': {
                'secret': result['secret'],
                'qr_code_url': result['qr_code_url']
            }
        })
    else:
        raise ValidationError(result['error'])

@app.route('/api/auth/two-factor/verify', methods=['POST'])
@handle_errors
@require_auth
def verify_two_factor():
    """Verify two-factor authentication - POST /api/auth/two-factor/verify"""
    data = request.get_json()
    
    if not data or not data.get('code'):
        raise ValidationError("Verification code required")
    
    code = data.get('code')
    result = auth_service.verify_two_factor(current_user['id'], code)
    
    if result['success']:
        return jsonify({
            'status': 'success',
            'message': result['message']
        })
    else:
        raise ValidationError(result['error'])

@app.route('/api/auth/sessions', methods=['GET'])
@handle_errors
@require_auth
def get_user_sessions():
    """Get user's active sessions - GET /api/auth/sessions"""
    sessions = auth_service.get_active_sessions(current_user['id'])
    
    return jsonify({
        'status': 'success',
        'data': {
            'sessions': [session.to_dict() for session in sessions]
        }
    })

@app.route('/api/auth/sessions/<session_id>', methods=['DELETE'])
@handle_errors
@require_auth
def revoke_session(session_id):
    """Revoke a specific session - DELETE /api/auth/sessions/{session_id}"""
    success = auth_service.revoke_session(session_id)
    
    if success:
        return jsonify({
            'status': 'success',
            'message': 'Session revoked successfully'
        })
    else:
        raise NotFoundError("Session not found")

@app.route('/api/auth/sessions', methods=['DELETE'])
@handle_errors
@require_auth
def revoke_all_sessions():
    """Revoke all user sessions - DELETE /api/auth/sessions"""
    success = auth_service.revoke_all_sessions(current_user['id'])
    
    if success:
        return jsonify({
            'status': 'success',
            'message': 'All sessions revoked successfully'
        })
    else:
        raise ValidationError("Failed to revoke sessions")

# Flashcard Generation Endpoint (with authorization)
@app.route('/api/generate-flashcards', methods=['POST'])
@handle_errors
@require_auth
@require_feature_access('flashcard_generation')
@rate_limit(max_requests=50, window=3600)  # 50 generations per hour
def generate_flashcards():
    """Generate flashcards from study notes - POST /api/generate-flashcards"""
    data = request.get_json()
    
    if not data or not data.get('study_notes'):
        raise ValidationError("Study notes are required")
    
    study_notes = data.get('study_notes')
    
    # Generate flashcards using AI service
    flashcard_data = FlashcardService.generate_flashcards_from_text(study_notes)
    
    # Create a temporary flashcard set for demo
    set_id = db.get_next_set_id()
    flashcard_set = FlashcardSet(set_id, "Generated Set", "AI-generated flashcards", current_user['id'])
    
    # Convert to frontend format
    flashcards = []
    for i, card_data in enumerate(flashcard_data):
        flashcards.append({
            'id': i + 1,
            'question': card_data['question'],
            'answer': card_data['answer']
        })
    
    return jsonify({
        'success': True,
        'flashcards': flashcards,
        'flashcard_set_id': set_id
    })

# Demo API endpoints for new features (with authorization)
@app.route('/api/subscriptions/plans', methods=['GET'])
@handle_errors
@require_auth
def get_subscription_plans():
    """Get available subscription plans - GET /api/subscriptions/plans"""
    plans = [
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
    
    return jsonify({
        'status': 'success',
        'data': plans
    })

@app.route('/api/analytics/educator', methods=['GET'])
@handle_errors
@require_auth
@require_feature_access('analytics_dashboard')
def get_educator_analytics():
    """Get analytics for educators - GET /api/analytics/educator"""
    analytics_data = {
        'total_flashcard_sets': 12,
        'total_flashcards': 156,
        'total_study_sessions': 892,
        'average_difficulty_rating': 3.2,
        'most_popular_sets': [
            {'set_id': 1, 'title': 'Biology Basics', 'total_studied': 245, 'card_count': 15},
            {'set_id': 2, 'title': 'Chemistry Fundamentals', 'total_studied': 189, 'card_count': 12}
        ],
        'learning_progress': {
            'daily_activity': {'2024-01-15': {'cards_studied': 45, 'new_users': 8, 'completion_rate': 0.85}}
        },
        'student_engagement': {
            'average_session_duration': 15.5,
            'cards_per_session': 8.2,
            'return_rate': 0.78,
            'completion_rate': 0.85,
            'engagement_score': 7.8
        }
    }
    
    return jsonify({
        'status': 'success',
        'data': analytics_data
    })

@app.route('/api/community-impact/learning-rates', methods=['GET'])
@handle_errors
@require_auth
@require_feature_access('community_impact')
def get_learning_rates():
    """Get community learning rates - GET /api/community-impact/learning-rates"""
    learning_data = {
        'overall_learning_rate': 0.73,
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
        'trends_over_time': {
            'month_1': 0.65,
            'month_2': 0.68,
            'month_3': 0.71,
            'month_4': 0.73,
            'month_5': 0.74,
            'month_6': 0.75
        }
    }
    
    return jsonify({
        'status': 'success',
        'data': learning_data
    })

# Admin-only endpoints
@app.route('/api/admin/users', methods=['GET'])
@handle_errors
@require_auth
@require_permission('manage:users')
def get_all_users():
    """Get all users (admin only) - GET /api/admin/users"""
    users = list(db.users.values())
    
    return jsonify({
        'status': 'success',
        'data': {
            'users': [user.to_dict() for user in users]
        }
    })

@app.route('/api/admin/users/<int:user_id>', methods=['PUT'])
@handle_errors
@require_auth
@require_permission('manage:users')
def update_user_role(user_id):
    """Update user role (admin only) - PUT /api/admin/users/{user_id}"""
    data = request.get_json()
    
    if not data or not data.get('role'):
        raise ValidationError("Role is required")
    
    user = db.get_user_by_id(user_id)
    if not user:
        raise NotFoundError("User not found")
    
    new_role = data.get('role')
    user.role = new_role
    user.permissions = user._get_default_permissions(new_role)
    
    return jsonify({
        'status': 'success',
        'message': 'User role updated successfully',
        'data': {
            'user': user.to_dict()
        }
    })

# Health Check Endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint - GET /api/health"""
    return jsonify({
        'status': 'success',
        'message': 'Service is healthy',
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'version': '2.0.0',
        'features': [
            'RESTful API',
            'OOP Design',
            'Error Handling',
            'Security Validation',
            'Rate Limiting',
            'Session Management',
            'JWT Authentication',
            'Role-Based Access Control',
            'Permission System',
            'Two-Factor Authentication',
            'AI Flashcard Generation',
            'Subscription Management',
            'Analytics Dashboard',
            'Community Impact Tracking'
        ]
    })

if __name__ == '__main__':
    print("🎓 Starting Enhanced AI Flashcard Generator v2.0...")
    print("🌐 Application will be available at: http://127.0.0.1:5000")
    print("🔒 Security features enabled")
    print("🔐 JWT Authentication with role-based access control")
    print("🛡️ Advanced authorization and permission system")
    print("📊 RESTful API with full CRUD operations")
    print("⚡ Rate limiting and error handling")
    print("🏗️ OOP design with proper separation of concerns")
    print()
    app.run(debug=True, host='127.0.0.1', port=5000)
