"""
Application configuration
"""
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'jobpakka-secret-key-change-in-production')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # MongoDB configuration
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
    DATABASE_NAME = os.getenv('DATABASE_NAME', 'jobpakka')
    
    # OpenAI configuration (optional)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    
    # File upload configuration
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
    
    # ATS Keywords database
    ATS_KEYWORDS = {
        'technical': [
            'python', 'javascript', 'java', 'react', 'angular', 'vue', 'node.js',
            'sql', 'mongodb', 'aws', 'docker', 'kubernetes', 'git', 'api',
            'machine learning', 'data analysis', 'cloud computing', 'devops',
            'agile', 'scrum', 'ci/cd', 'microservices', 'rest', 'graphql'
        ],
        'soft_skills': [
            'leadership', 'communication', 'teamwork', 'problem-solving',
            'analytical', 'creative', 'adaptable', 'organized', 'detail-oriented',
            'collaborative', 'innovative', 'strategic', 'mentoring'
        ],
        'action_verbs': [
            'achieved', 'implemented', 'developed', 'designed', 'managed',
            'led', 'created', 'improved', 'increased', 'reduced', 'launched',
            'optimized', 'streamlined', 'coordinated', 'executed', 'delivered'
        ]
    }
