"""
Utility functions
"""
import re
from datetime import datetime

def sanitize_input(text):
    """Sanitize user input"""
    if not text:
        return ''
    
    # Remove potentially harmful characters
    text = re.sub(r'[<>"\']', '', str(text))
    return text.strip()

def format_date(date_obj):
    """Format datetime object to string"""
    if isinstance(date_obj, datetime):
        return date_obj.strftime('%Y-%m-%d %H:%M:%S')
    return str(date_obj)

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def calculate_reading_time(text, words_per_minute=200):
    """Calculate estimated reading time"""
    word_count = len(text.split())
    minutes = word_count / words_per_minute
    return max(1, round(minutes))

def truncate_text(text, max_length=100, suffix='...'):
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)].rsplit(' ', 1)[0] + suffix
