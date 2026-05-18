"""
User model for authentication and profile management
"""
from datetime import datetime
from bson import ObjectId
import bcrypt

class User:
    """User model class"""
    
    def __init__(self, db):
        self.collection = db['users']
    
    def create_user(self, email, password, name):
        """Create a new user"""
        # Check if user already exists
        if self.collection.find_one({'email': email.lower()}):
            return None, "Email already registered"
        
        # Hash password
        hashed_password = bcrypt.hashpw(
            password.encode('utf-8'), 
            bcrypt.gensalt()
        ).decode('utf-8')
        
        user_doc = {
            'email': email.lower(),
            'password': hashed_password,
            'name': name,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'resumes': [],
            'settings': {
                'dark_mode': False,
                'email_notifications': True
            }
        }
        
        result = self.collection.insert_one(user_doc)
        return str(result.inserted_id), None
    
    def authenticate(self, email, password):
        """Authenticate user credentials"""
        user = self.collection.find_one({'email': email.lower()})
        
        if not user:
            return None, "Invalid email or password"
        
        if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
            return {
                'id': str(user['_id']),
                'email': user['email'],
                'name': user['name']
            }, None
        
        return None, "Invalid email or password"
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        try:
            user = self.collection.find_one({'_id': ObjectId(user_id)})
            if user:
                user['_id'] = str(user['_id'])
                del user['password']
                return user
            return None
        except:
            return None
    
    def update_user(self, user_id, update_data):
        """Update user profile"""
        update_data['updated_at'] = datetime.utcnow()
        result = self.collection.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': update_data}
        )
        return result.modified_count > 0
    
    def add_resume_to_user(self, user_id, resume_id):
        """Add resume reference to user"""
        result = self.collection.update_one(
            {'_id': ObjectId(user_id)},
            {'$push': {'resumes': resume_id}}
        )
        return result.modified_count > 0
