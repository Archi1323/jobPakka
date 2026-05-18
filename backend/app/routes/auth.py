"""
Authentication routes
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, 
    jwt_required, 
    get_jwt_identity
)
from app import get_db
from app.models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['email', 'password', 'name']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Validate email format
    email = data['email'].strip()
    if '@' not in email or '.' not in email:
        return jsonify({'error': 'Invalid email format'}), 400
    
    # Validate password strength
    password = data['password']
    if len(password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters'}), 400
    
    # Create user
    user_model = User(get_db())
    user_id, error = user_model.create_user(
        email=email,
        password=password,
        name=data['name'].strip()
    )
    
    if error:
        return jsonify({'error': error}), 400
    
    # Generate access token
    access_token = create_access_token(identity=user_id)
    
    return jsonify({
        'message': 'Registration successful',
        'access_token': access_token,
        'user': {
            'id': user_id,
            'email': email,
            'name': data['name'].strip()
        }
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user and return token"""
    data = request.get_json()
    
    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400
    
    user_model = User(get_db())
    user, error = user_model.authenticate(
        email=data['email'],
        password=data['password']
    )
    
    if error:
        return jsonify({'error': error}), 401
    
    access_token = create_access_token(identity=user['id'])
    
    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'user': user
    }), 200

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile"""
    user_id = get_jwt_identity()
    user_model = User(get_db())
    user = user_model.get_user_by_id(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({'user': user}), 200

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Only allow certain fields to be updated
    allowed_fields = ['name', 'settings']
    update_data = {k: v for k, v in data.items() if k in allowed_fields}
    
    if not update_data:
        return jsonify({'error': 'No valid fields to update'}), 400
    
    user_model = User(get_db())
    success = user_model.update_user(user_id, update_data)
    
    if success:
        return jsonify({'message': 'Profile updated successfully'}), 200
    return jsonify({'error': 'Failed to update profile'}), 500
