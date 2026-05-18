"""
Resume parsing service for PDF and DOC files
"""
import re
import os

try:
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


class ResumeParser:
    """Resume file parser"""
    
    def __init__(self):
        self.email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        self.phone_pattern = r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[(]?[0-9]{1,4}[)]?[-\s\.]?[0-9]{1,4}[-\s\.]?[0-9]{1,9}'
        self.linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        self.github_pattern = r'github\.com/[\w-]+'
    
    def parse(self, file_path):
        """Parse a resume file and extract structured data"""
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        
        if ext == '.pdf':
            raw_text = self._extract_pdf_text(file_path)
        elif ext in ['.doc', '.docx']:
            raw_text = self._extract_docx_text(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")
        
        # Parse the extracted text
        parsed_data = self._parse_text(raw_text)
        parsed_data['raw_text'] = raw_text
        
        return parsed_data
    
    def _extract_pdf_text(self, file_path):
        """Extract text from PDF file"""
        if not PDF_AVAILABLE:
            raise ImportError("pdfplumber is required for PDF parsing")
        
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
        
        return '\n'.join(text_parts)
    
    def _extract_docx_text(self, file_path):
        """Extract text from DOCX file"""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx is required for DOC/DOCX parsing")
        
        doc = Document(file_path)
        text_parts = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        return '\n'.join(text_parts)
    
    def _parse_text(self, text):
        """Parse raw text into structured resume data"""
        lines = text.split('\n')
        
        # Extract contact information
        personal_info = self._extract_contact_info(text, lines)
        
        # Extract sections
        sections = self._identify_sections(text)
        
        # Extract education
        education = self._extract_education(sections.get('education', ''))
        
        # Extract experience
        experience = self._extract_experience(sections.get('experience', ''))
        
        # Extract skills
        skills = self._extract_skills(sections.get('skills', '') + ' ' + text)
        
        # Extract projects
        projects = self._extract_projects(sections.get('projects', ''))
        
        return {
            'personal_info': personal_info,
            'education': education,
            'experience': experience,
            'skills': skills,
            'projects': projects,
            'summary': sections.get('summary', ''),
            'certifications': []
        }
    
    def _extract_contact_info(self, text, lines):
        """Extract contact information"""
        info = {
            'name': '',
            'email': '',
            'phone': '',
            'location': '',
            'linkedin': '',
            'github': ''
        }
        
        # Extract email
        email_match = re.search(self.email_pattern, text)
        if email_match:
            info['email'] = email_match.group()
        
        # Extract phone
        phone_match = re.search(self.phone_pattern, text)
        if phone_match:
            info['phone'] = phone_match.group()
        
        # Extract LinkedIn
        linkedin_match = re.search(self.linkedin_pattern, text, re.IGNORECASE)
        if linkedin_match:
            info['linkedin'] = 'https://' + linkedin_match.group()
        
        # Extract GitHub
        github_match = re.search(self.github_pattern, text, re.IGNORECASE)
        if github_match:
            info['github'] = 'https://' + github_match.group()
        
        # Try to extract name (usually first line or before email)
        if lines:
            potential_name = lines[0].strip()
            # Basic validation - name should be mostly letters
            if potential_name and re.match(r'^[A-Za-z\s\.]+$', potential_name):
                info['name'] = potential_name
        
        return info
    
    def _identify_sections(self, text):
        """Identify and extract different resume sections"""
        sections = {}
        
        section_headers = {
            'summary': ['summary', 'objective', 'profile', 'about'],
            'experience': ['experience', 'work history', 'employment', 'work experience', 'professional experience'],
            'education': ['education', 'academic', 'qualifications'],
            'skills': ['skills', 'technical skills', 'competencies', 'expertise'],
            'projects': ['projects', 'personal projects', 'portfolio'],
            'certifications': ['certifications', 'certificates', 'credentials']
        }
        
        lines = text.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # Check if this line is a section header
            found_section = None
            for section_name, keywords in section_headers.items():
                for keyword in keywords:
                    if keyword in line_lower and len(line_lower) < 50:
                        found_section = section_name
                        break
                if found_section:
                    break
            
            if found_section:
                # Save previous section
                if current_section:
                    sections[current_section] = '\n'.join(current_content)
                
                current_section = found_section
                current_content = []
            elif current_section:
                current_content.append(line)
        
        # Save last section
        if current_section:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def _extract_education(self, text):
        """Extract education entries"""
        if not text.strip():
            return []
        
        education = []
        
        # Common degree patterns
        degree_patterns = [
            r'(B\.?S\.?|Bachelor)',
            r'(M\.?S\.?|Master)',
            r'(Ph\.?D\.?|Doctor)',
            r'(B\.?Tech|M\.?Tech)',
            r'(MBA|BBA)',
            r'(B\.?E\.?|M\.?E\.?)'
        ]
        
        lines = text.split('\n')
        current_edu = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_edu:
                    education.append(current_edu)
                    current_edu = {}
                continue
            
            # Check for degree
            for pattern in degree_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    if current_edu:
                        education.append(current_edu)
                    current_edu = {'degree': line, 'institution': '', 'year': ''}
                    break
            
            # Check for year
            year_match = re.search(r'(19|20)\d{2}', line)
            if year_match and current_edu:
                current_edu['year'] = year_match.group()
            
            # If no degree found, might be institution name
            if not current_edu.get('degree') and line:
                if current_edu:
                    current_edu['institution'] = line
                else:
                    current_edu = {'institution': line, 'degree': '', 'year': ''}
        
        if current_edu:
            education.append(current_edu)
        
        return education
    
    def _extract_experience(self, text):
        """Extract work experience entries"""
        if not text.strip():
            return []
        
        experience = []
        lines = text.split('\n')
        
        current_exp = None
        current_achievements = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check for date patterns (likely indicates new position)
            date_pattern = r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|January|February|March|April|May|June|July|August|September|October|November|December)[\s,]*\d{4}'
            has_date = re.search(date_pattern, line, re.IGNORECASE)
            
            # Check for bullet points
            is_bullet = line.startswith(('-', '•', '*', '◦', '→'))
            
            if has_date and not is_bullet:
                # Save previous experience
                if current_exp:
                    current_exp['achievements'] = current_achievements
                    experience.append(current_exp)
                
                current_exp = {
                    'title': line,
                    'company': '',
                    'duration': has_date.group() if has_date else '',
                    'description': '',
                    'achievements': []
                }
                current_achievements = []
            elif is_bullet and current_exp:
                current_achievements.append(line.lstrip('-•*◦→ '))
            elif current_exp and not current_exp.get('company'):
                current_exp['company'] = line
        
        # Save last experience
        if current_exp:
            current_exp['achievements'] = current_achievements
            experience.append(current_exp)
        
        return experience
    
    def _extract_skills(self, text):
        """Extract skills from text"""
        skills = set()
        
        # Common technical skills to look for
        tech_skills = [
            'Python', 'JavaScript', 'Java', 'C++', 'C#', 'Ruby', 'PHP', 'Swift',
            'Kotlin', 'Go', 'Rust', 'TypeScript', 'SQL', 'NoSQL', 'MongoDB',
            'PostgreSQL', 'MySQL', 'React', 'Angular', 'Vue', 'Node.js', 'Django',
            'Flask', 'Spring', 'Express', 'FastAPI', 'AWS', 'Azure', 'GCP',
            'Docker', 'Kubernetes', 'Git', 'Linux', 'REST', 'GraphQL', 'HTML',
            'CSS', 'SASS', 'TailwindCSS', 'Bootstrap', 'Machine Learning',
            'Deep Learning', 'TensorFlow', 'PyTorch', 'NLP', 'Data Science',
            'Pandas', 'NumPy', 'Scikit-learn', 'Power BI', 'Tableau', 'Excel',
            'Agile', 'Scrum', 'JIRA', 'CI/CD', 'Jenkins', 'GitHub Actions'
        ]
        
        text_lower = text.lower()
        
        for skill in tech_skills:
            if skill.lower() in text_lower:
                skills.add(skill)
        
        # Also extract from skills section if present
        # Look for comma or pipe separated lists
        skill_list_pattern = r'[A-Za-z+#.]+(?:\s*[,|]\s*[A-Za-z+#.]+)+'
        matches = re.findall(skill_list_pattern, text)
        
        for match in matches:
            items = re.split(r'[,|]', match)
            for item in items:
                item = item.strip()
                if item and len(item) > 1 and len(item) < 30:
                    skills.add(item)
        
        return list(skills)
    
    def _extract_projects(self, text):
        """Extract project information"""
        if not text.strip():
            return []
        
        projects = []
        lines = text.split('\n')
        
        current_project = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if this looks like a project title (not a bullet)
            is_bullet = line.startswith(('-', '•', '*', '◦', '→'))
            
            if not is_bullet and len(line) < 100:
                # Might be a project name
                if current_project:
                    projects.append(current_project)
                
                current_project = {
                    'name': line,
                    'description': '',
                    'technologies': [],
                    'link': ''
                }
            elif is_bullet and current_project:
                bullet_content = line.lstrip('-•*◦→ ')
                if current_project['description']:
                    current_project['description'] += ' ' + bullet_content
                else:
                    current_project['description'] = bullet_content
        
        if current_project:
            projects.append(current_project)
        
        return projects
