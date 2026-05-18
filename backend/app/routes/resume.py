"""
Resume management routes
"""
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
import tempfile
import os

from app import get_db
from app.models.resume import Resume
from app.models.user import User
from app.services.resume_parser import ResumeParser
from app.services.pdf_generator import PDFGenerator

resume_bp = Blueprint('resume', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@resume_bp.route('/create', methods=['POST'])
@jwt_required()
def create_resume():
    """Create a new resume from form data"""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No resume data provided'}), 400
    
    resume_model = Resume(get_db())
    resume_id = resume_model.create_resume(user_id, data)
    
    # Add resume reference to user
    user_model = User(get_db())
    user_model.add_resume_to_user(user_id, resume_id)
    
    return jsonify({
        'message': 'Resume created successfully',
        'resume_id': resume_id
    }), 201

@resume_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_resume():
    """Upload and parse a resume file"""
    user_id = get_jwt_identity()
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: PDF, DOC, DOCX'}), 400
    
    # Save file temporarily
    filename = secure_filename(file.filename)
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, filename)
    file.save(file_path)
    
    try:
        # Parse the resume
        parser = ResumeParser()
        parsed_data = parser.parse(file_path)
        
        # Create resume in database
        resume_model = Resume(get_db())
        resume_id = resume_model.create_resume(user_id, parsed_data)
        
        # Add resume reference to user
        user_model = User(get_db())
        user_model.add_resume_to_user(user_id, resume_id)
        
        return jsonify({
            'message': 'Resume uploaded and parsed successfully',
            'resume_id': resume_id,
            'parsed_data': parsed_data
        }), 201
        
    except Exception as e:
        return jsonify({'error': f'Failed to parse resume: {str(e)}'}), 500
    finally:
        # Clean up temp file
        if os.path.exists(file_path):
            os.remove(file_path)
        os.rmdir(temp_dir)

@resume_bp.route('/list', methods=['GET'])
@jwt_required()
def list_resumes():
    """Get all resumes for current user"""
    user_id = get_jwt_identity()
    
    resume_model = Resume(get_db())
    resumes = resume_model.get_user_resumes(user_id)
    
    # Return summary data for list view
    resume_list = []
    for r in resumes:
        resume_list.append({
            'id': r['_id'],
            'name': r.get('personal_info', {}).get('name', 'Untitled Resume'),
            'template': r.get('template', 'professional'),
            'ats_score': r.get('ats_score'),
            'updated_at': r.get('updated_at').isoformat() if r.get('updated_at') else None,
            'version': r.get('version', 1)
        })
    
    return jsonify({'resumes': resume_list}), 200

@resume_bp.route('/<resume_id>', methods=['GET'])
@jwt_required()
def get_resume(resume_id):
    """Get a specific resume"""
    user_id = get_jwt_identity()
    
    resume_model = Resume(get_db())
    resume = resume_model.get_resume_by_id(resume_id)
    
    if not resume:
        return jsonify({'error': 'Resume not found'}), 404
    
    if resume['user_id'] != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    return jsonify({'resume': resume}), 200

@resume_bp.route('/<resume_id>', methods=['PUT'])
@jwt_required()
def update_resume(resume_id):
    """Update an existing resume"""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    resume_model = Resume(get_db())
    resume = resume_model.get_resume_by_id(resume_id)
    
    if not resume:
        return jsonify({'error': 'Resume not found'}), 404
    
    if resume['user_id'] != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Update resume
    success = resume_model.update_resume(resume_id, data)
    
    if success:
        return jsonify({'message': 'Resume updated successfully'}), 200
    return jsonify({'error': 'Failed to update resume'}), 500

@resume_bp.route('/<resume_id>', methods=['DELETE'])
@jwt_required()
def delete_resume(resume_id):
    """Delete a resume"""
    user_id = get_jwt_identity()
    
    resume_model = Resume(get_db())
    resume = resume_model.get_resume_by_id(resume_id)
    
    if not resume:
        return jsonify({'error': 'Resume not found'}), 404
    
    if resume['user_id'] != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    success = resume_model.delete_resume(resume_id)
    
    if success:
        return jsonify({'message': 'Resume deleted successfully'}), 200
    return jsonify({'error': 'Failed to delete resume'}), 500

@resume_bp.route('/<resume_id>/download', methods=['GET'])
@jwt_required()
def download_resume(resume_id):
    """Generate and download resume as PDF"""
    user_id = get_jwt_identity()
    
    resume_model = Resume(get_db())
    resume = resume_model.get_resume_by_id(resume_id)
    
    if not resume:
        return jsonify({'error': 'Resume not found'}), 404
    
    if resume['user_id'] != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        # Generate PDF
        pdf_generator = PDFGenerator()
        pdf_path = pdf_generator.generate(resume)
        
        # Send file
        response = send_file(
            pdf_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"resume_{resume_id}.pdf"
        )
        
        return response
        
    except Exception as e:
        return jsonify({'error': f'Failed to generate PDF: {str(e)}'}), 500
