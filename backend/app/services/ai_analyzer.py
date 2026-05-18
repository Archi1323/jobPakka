"""
AI-powered resume analysis service
"""
import re
from collections import Counter
from app.config import Config

try:
    import language_tool_python
    GRAMMAR_CHECK_AVAILABLE = True
except:
    GRAMMAR_CHECK_AVAILABLE = False

try:
    import spacy
    nlp = spacy.load('en_core_web_sm')
    SPACY_AVAILABLE = True
except:
    SPACY_AVAILABLE = False


class AIAnalyzer:
    """AI Resume Analyzer class"""
    
    def __init__(self):
        self.ats_keywords = Config.ATS_KEYWORDS
        if GRAMMAR_CHECK_AVAILABLE:
            try:
                self.grammar_tool = language_tool_python.LanguageTool('en-US')
            except:
                self.grammar_tool = None
        else:
            self.grammar_tool = None
    
    def analyze(self, resume, job_description=''):
        """
        Perform comprehensive resume analysis
        
        Returns:
            dict: Analysis results including ATS score and suggestions
        """
        # Extract text from resume
        resume_text = self._get_resume_text(resume)
        
        # Perform various analyses
        keyword_analysis = self._analyze_keywords(resume_text, job_description)
        grammar_analysis = self._check_grammar(resume_text)
        format_analysis = self._analyze_formatting(resume)
        content_analysis = self._analyze_content(resume)
        
        # Calculate ATS score
        ats_score = self._calculate_ats_score(
            keyword_analysis,
            grammar_analysis,
            format_analysis,
            content_analysis
        )
        
        # Generate suggestions
        suggestions = self._generate_suggestions(
            keyword_analysis,
            grammar_analysis,
            format_analysis,
            content_analysis,
            job_description
        )
        
        return {
            'ats_score': ats_score,
            'analysis': {
                'keywords': keyword_analysis,
                'grammar': grammar_analysis,
                'formatting': format_analysis,
                'content': content_analysis,
                'suggestions': suggestions['improvements'],
                'missing_keywords': suggestions['missing_keywords'],
                'strengths': suggestions['strengths']
            }
        }
    
    def _get_resume_text(self, resume):
        """Extract all text from resume"""
        if resume.get('raw_text'):
            return resume['raw_text']
        
        text_parts = []
        
        # Personal info
        personal = resume.get('personal_info', {})
        text_parts.append(personal.get('summary', ''))
        
        # Experience
        for exp in resume.get('experience', []):
            text_parts.append(exp.get('title', ''))
            text_parts.append(exp.get('company', ''))
            text_parts.append(exp.get('description', ''))
            text_parts.extend(exp.get('achievements', []))
        
        # Education
        for edu in resume.get('education', []):
            text_parts.append(edu.get('degree', ''))
            text_parts.append(edu.get('institution', ''))
            text_parts.append(edu.get('field', ''))
        
        # Skills
        text_parts.extend(resume.get('skills', []))
        
        # Projects
        for proj in resume.get('projects', []):
            text_parts.append(proj.get('name', ''))
            text_parts.append(proj.get('description', ''))
            text_parts.extend(proj.get('technologies', []))
        
        return ' '.join(filter(None, text_parts))
    
    def _analyze_keywords(self, resume_text, job_description=''):
        """Analyze keyword presence and relevance"""
        resume_lower = resume_text.lower()
        
        # Find matching ATS keywords
        found_technical = []
        found_soft_skills = []
        found_action_verbs = []
        
        for keyword in self.ats_keywords['technical']:
            if keyword.lower() in resume_lower:
                found_technical.append(keyword)
        
        for keyword in self.ats_keywords['soft_skills']:
            if keyword.lower() in resume_lower:
                found_soft_skills.append(keyword)
        
        for keyword in self.ats_keywords['action_verbs']:
            if keyword.lower() in resume_lower:
                found_action_verbs.append(keyword)
        
        # Job description matching
        job_match_score = 0
        missing_from_job = []
        
        if job_description:
            job_keywords = self._extract_keywords(job_description)
            resume_keywords = self._extract_keywords(resume_text)
            
            matching = set(job_keywords) & set(resume_keywords)
            missing_from_job = list(set(job_keywords) - set(resume_keywords))[:10]
            
            if job_keywords:
                job_match_score = len(matching) / len(job_keywords) * 100
        
        return {
            'technical_keywords': found_technical,
            'soft_skills': found_soft_skills,
            'action_verbs': found_action_verbs,
            'technical_count': len(found_technical),
            'soft_skills_count': len(found_soft_skills),
            'action_verbs_count': len(found_action_verbs),
            'job_match_percentage': round(job_match_score, 1),
            'missing_from_job': missing_from_job
        }
    
    def _extract_keywords(self, text):
        """Extract important keywords from text"""
        if SPACY_AVAILABLE:
            doc = nlp(text.lower())
            keywords = []
            for token in doc:
                if token.pos_ in ['NOUN', 'PROPN', 'ADJ'] and len(token.text) > 2:
                    keywords.append(token.text)
            return list(set(keywords))
        else:
            # Fallback: simple word extraction
            words = re.findall(r'\b[a-z]{3,}\b', text.lower())
            # Remove common words
            stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 
                         'can', 'her', 'was', 'one', 'our', 'out', 'with', 'have'}
            return [w for w in set(words) if w not in stop_words]
    
    def _check_grammar(self, text):
        """Check grammar and spelling"""
        issues = []
        
        if self.grammar_tool:
            try:
                matches = self.grammar_tool.check(text)
                for match in matches[:10]:  # Limit to 10 issues
                    issues.append({
                        'message': match.message,
                        'context': match.context,
                        'suggestions': match.replacements[:3] if match.replacements else [],
                        'category': match.category
                    })
            except:
                pass
        
        # Basic checks even without language tool
        basic_issues = []
        
        # Check for common issues
        if '  ' in text:
            basic_issues.append('Multiple consecutive spaces detected')
        
        sentences = text.split('.')
        for sentence in sentences:
            if sentence.strip() and sentence.strip()[0].islower():
                basic_issues.append('Some sentences may not start with capital letters')
                break
        
        return {
            'grammar_issues': issues,
            'basic_issues': basic_issues,
            'issue_count': len(issues) + len(basic_issues),
            'score': max(0, 100 - (len(issues) * 5) - (len(basic_issues) * 2))
        }
    
    def _analyze_formatting(self, resume):
        """Analyze resume formatting and structure"""
        issues = []
        score = 100
        
        # Check for required sections
        required_sections = {
            'personal_info': 'Contact Information',
            'experience': 'Work Experience',
            'education': 'Education',
            'skills': 'Skills'
        }
        
        present_sections = []
        missing_sections = []
        
        for key, name in required_sections.items():
            if resume.get(key):
                present_sections.append(name)
            else:
                missing_sections.append(name)
                issues.append(f'Missing section: {name}')
                score -= 15
        
        # Check content quality
        if resume.get('personal_info'):
            personal = resume['personal_info']
            if not personal.get('email'):
                issues.append('Missing email address')
                score -= 10
            if not personal.get('phone'):
                issues.append('Missing phone number')
                score -= 5
        
        # Check experience details
        experiences = resume.get('experience', [])
        if experiences:
            for i, exp in enumerate(experiences):
                if not exp.get('achievements') and not exp.get('description'):
                    issues.append(f'Experience #{i+1} lacks description or achievements')
                    score -= 5
        
        return {
            'present_sections': present_sections,
            'missing_sections': missing_sections,
            'issues': issues,
            'score': max(0, score)
        }
    
    def _analyze_content(self, resume):
        """Analyze content quality and completeness"""
        metrics = {
            'has_summary': bool(resume.get('summary') or 
                               resume.get('personal_info', {}).get('summary')),
            'experience_count': len(resume.get('experience', [])),
            'education_count': len(resume.get('education', [])),
            'skills_count': len(resume.get('skills', [])),
            'projects_count': len(resume.get('projects', [])),
            'certifications_count': len(resume.get('certifications', []))
        }
        
        # Calculate content score
        score = 0
        
        if metrics['has_summary']:
            score += 15
        
        if metrics['experience_count'] > 0:
            score += min(30, metrics['experience_count'] * 10)
        
        if metrics['education_count'] > 0:
            score += min(20, metrics['education_count'] * 10)
        
        if metrics['skills_count'] >= 5:
            score += 20
        elif metrics['skills_count'] > 0:
            score += metrics['skills_count'] * 3
        
        if metrics['projects_count'] > 0:
            score += min(10, metrics['projects_count'] * 5)
        
        if metrics['certifications_count'] > 0:
            score += min(5, metrics['certifications_count'] * 2)
        
        metrics['score'] = min(100, score)
        
        return metrics
    
    def _calculate_ats_score(self, keywords, grammar, formatting, content):
        """Calculate overall ATS score"""
        # Weighted scoring
        weights = {
            'keywords': 0.30,
            'grammar': 0.15,
            'formatting': 0.25,
            'content': 0.30
        }
        
        # Calculate keyword score
        keyword_score = min(100, (
            keywords['technical_count'] * 5 +
            keywords['soft_skills_count'] * 5 +
            keywords['action_verbs_count'] * 3
        ))
        
        if keywords['job_match_percentage'] > 0:
            keyword_score = (keyword_score + keywords['job_match_percentage']) / 2
        
        # Combine scores
        total_score = (
            keyword_score * weights['keywords'] +
            grammar['score'] * weights['grammar'] +
            formatting['score'] * weights['formatting'] +
            content['score'] * weights['content']
        )
        
        return round(total_score)
    
    def _generate_suggestions(self, keywords, grammar, formatting, content, job_description):
        """Generate improvement suggestions"""
        improvements = []
        strengths = []
        
        # Keyword suggestions
        if keywords['technical_count'] < 5:
            improvements.append({
                'category': 'Keywords',
                'priority': 'high',
                'suggestion': 'Add more technical skills and tools relevant to your field',
                'example': 'Include specific technologies, frameworks, or methodologies you\'ve used'
            })
        else:
            strengths.append('Good coverage of technical keywords')
        
        if keywords['action_verbs_count'] < 5:
            improvements.append({
                'category': 'Language',
                'priority': 'medium',
                'suggestion': 'Use more action verbs to describe your achievements',
                'example': 'Start bullet points with words like "Achieved", "Implemented", "Led", "Developed"'
            })
        else:
            strengths.append('Good use of action verbs')
        
        # Grammar suggestions
        if grammar['issue_count'] > 0:
            improvements.append({
                'category': 'Grammar',
                'priority': 'high',
                'suggestion': f'Fix {grammar["issue_count"]} grammar or spelling issues detected',
                'example': 'Proofread carefully or use a grammar checking tool'
            })
        else:
            strengths.append('No major grammar issues detected')
        
        # Formatting suggestions
        for section in formatting['missing_sections']:
            improvements.append({
                'category': 'Structure',
                'priority': 'high',
                'suggestion': f'Add a {section} section to your resume',
                'example': f'Include relevant {section.lower()} to make your resume complete'
            })
        
        # Content suggestions
        if not content['has_summary']:
            improvements.append({
                'category': 'Content',
                'priority': 'medium',
                'suggestion': 'Add a professional summary at the top of your resume',
                'example': 'Write 2-3 sentences highlighting your key qualifications and career goals'
            })
        
        if content['skills_count'] < 5:
            improvements.append({
                'category': 'Skills',
                'priority': 'medium',
                'suggestion': 'Add more relevant skills to your resume',
                'example': 'Include both technical and soft skills relevant to your target role'
            })
        
        if content['experience_count'] == 0:
            improvements.append({
                'category': 'Experience',
                'priority': 'high',
                'suggestion': 'Add work experience or relevant projects',
                'example': 'Include internships, freelance work, or significant personal projects'
            })
        
        # Job-specific suggestions
        missing_keywords = keywords.get('missing_from_job', [])
        
        return {
            'improvements': improvements,
            'strengths': strengths,
            'missing_keywords': missing_keywords
        }
    
    def compare_with_job(self, resume, job_description):
        """Detailed comparison between resume and job description"""
        resume_text = self._get_resume_text(resume)
        
        # Extract keywords from both
        resume_keywords = set(self._extract_keywords(resume_text))
        job_keywords = set(self._extract_keywords(job_description))
        
        # Calculate matches
        matching = resume_keywords & job_keywords
        missing = job_keywords - resume_keywords
        extra = resume_keywords - job_keywords
        
        match_percentage = (len(matching) / len(job_keywords) * 100) if job_keywords else 0
        
        return {
            'match_percentage': round(match_percentage, 1),
            'matching_keywords': list(matching)[:20],
            'missing_keywords': list(missing)[:15],
            'additional_skills': list(extra)[:10],
            'recommendation': self._get_match_recommendation(match_percentage)
        }
    
    def _get_match_recommendation(self, percentage):
        """Get recommendation based on match percentage"""
        if percentage >= 80:
            return "Excellent match! Your resume aligns well with this job description."
        elif percentage >= 60:
            return "Good match. Consider adding a few missing keywords to improve your chances."
        elif percentage >= 40:
            return "Moderate match. Update your resume to include more relevant skills and experiences."
        else:
            return "Low match. This role may require skills you haven't highlighted. Consider tailoring your resume."
