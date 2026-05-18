"""
Resume model for storing and managing resumes
"""
from datetime import datetime
from bson import ObjectId

class Resume:
    """Resume model class"""
    
    def __init__(self, db):
        self.collection = db['resumes']
    
    def create_resume(self, user_id, resume_data):
        """Create a new resume"""
        resume_doc = {
            'user_id': user_id,
            'personal_info': resume_data.get('personal_info', {}),
            'education': resume_data.get('education', []),
            'experience': resume_data.get('experience', []),
            'skills': resume_data.get('skills', []),
            'projects': resume_data.get('projects', []),
            'certifications': resume_data.get('certifications', []),
            'summary': resume_data.get('summary', ''),
            'template': resume_data.get('template', 'professional'),
            'raw_text': resume_data.get('raw_text', ''),
            'analysis': None,
            'ats_score': None,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'version': 1,
            'is_active': True
        }
        
        result = self.collection.insert_one(resume_doc)
        return str(result.inserted_id)
    
    def get_resume_by_id(self, resume_id):
        """Get resume by ID"""
        try:
            resume = self.collection.find_one({'_id': ObjectId(resume_id)})
            if resume:
                resume['_id'] = str(resume['_id'])
                return resume
            return None
        except:
            return None
    
    def get_user_resumes(self, user_id):
        """Get all resumes for a user"""
        resumes = list(self.collection.find(
            {'user_id': user_id, 'is_active': True}
        ).sort('updated_at', -1))
        
        for resume in resumes:
            resume['_id'] = str(resume['_id'])
        
        return resumes
    
    def update_resume(self, resume_id, update_data):
        """Update an existing resume"""
        update_data['updated_at'] = datetime.utcnow()
        
        # Increment version
        current = self.collection.find_one({'_id': ObjectId(resume_id)})
        if current:
            update_data['version'] = current.get('version', 0) + 1
        
        result = self.collection.update_one(
            {'_id': ObjectId(resume_id)},
            {'$set': update_data}
        )
        return result.modified_count > 0
    
    def update_analysis(self, resume_id, analysis_data, ats_score):
        """Update resume analysis results"""
        result = self.collection.update_one(
            {'_id': ObjectId(resume_id)},
            {
                '$set': {
                    'analysis': analysis_data,
                    'ats_score': ats_score,
                    'updated_at': datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0
    
    def delete_resume(self, resume_id):
        """Soft delete a resume"""
        result = self.collection.update_one(
            {'_id': ObjectId(resume_id)},
            {'$set': {'is_active': False, 'updated_at': datetime.utcnow()}}
        )
        return result.modified_count > 0
