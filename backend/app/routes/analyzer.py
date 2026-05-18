"""
Resume analysis routes
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app import get_db
from app.models.resume import Resume
from app.services.ai_analyzer import AIAnalyzer

analyzer_bp = Blueprint('analyzer', __name__)

@analyzer_bp.route('/analyze/<resume_id>', methods=['POST'])
@jwt_required()
def analyze_resume(resume_id):
    """Analyze a resume and generate ATS score"""
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    
    # Get job description if provided
    job_description = data.get('job_description', '')
    
    resume_model = Resume(get_db())
    resume = resume_model.get_resume_by_id(resume_id)
    
    if not resume:
        return jsonify({'error': 'Resume not found'}), 404
    
    if resume['user_id'] != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        # Perform AI analysis
        analyzer = AIAnalyzer()
        analysis_result = analyzer.analyze(resume, job_description)
        
        # Update resume with analysis
        resume_model.update_analysis(
            resume_id,
            analysis_result['analysis'],
            analysis_result['ats_score']
        )
        
        return jsonify({
            'message': 'Analysis complete',
            'result': analysis_result
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@analyzer_bp.route('/quick-analyze', methods=['POST'])
@jwt_required()
def quick_analyze():
    """Quick analysis without saving to database"""
    data = request.get_json()
    
    if not data.get('resume_text'):
        return jsonify({'error': 'Resume text is required'}), 400
    
    job_description = data.get('job_description', '')
    
    try:
        # Create temporary resume structure
        temp_resume = {
            'raw_text': data['resume_text'],
            'personal_info': {},
            'skills': [],
            'experience': [],
            'education': []
        }
        
        analyzer = AIAnalyzer()
        analysis_result = analyzer.analyze(temp_resume, job_description)
        
        return jsonify({
            'message': 'Quick analysis complete',
            'result': analysis_result
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@analyzer_bp.route('/suggestions/<resume_id>', methods=['GET'])
@jwt_required()
def get_suggestions(resume_id):
    """Get improvement suggestions for a resume"""
    user_id = get_jwt_identity()
    
    resume_model = Resume(get_db())
    resume = resume_model.get_resume_by_id(resume_id)
    
    if not resume:
        return jsonify({'error': 'Resume not found'}), 404
    
    if resume['user_id'] != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Return cached analysis if available
    if resume.get('analysis'):
        return jsonify({
            'suggestions': resume['analysis'].get('suggestions', []),
            'improvements': resume['analysis'].get('improvements', []),
            'missing_keywords': resume['analysis'].get('missing_keywords', [])
        }), 200
    
    return jsonify({'error': 'No analysis available. Please analyze the resume first.'}), 400

@analyzer_bp.route('/compare', methods=['POST'])
@jwt_required()
def compare_with_job():
    """Compare resume with job description"""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data.get('resume_id') or not data.get('job_description'):
        return jsonify({'error': 'Resume ID and job description are required'}), 400
    
    resume_model = Resume(get_db())
    resume = resume_model.get_resume_by_id(data['resume_id'])
    
    if not resume:
        return jsonify({'error': 'Resume not found'}), 404
    
    if resume['user_id'] != user_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        analyzer = AIAnalyzer()
        comparison = analyzer.compare_with_job(resume, data['job_description'])
        
        return jsonify({
            'message': 'Comparison complete',
            'result': comparison
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Comparison failed: {str(e)}'}), 500
