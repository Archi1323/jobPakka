"""
PDF generation service for resumes
"""
import tempfile
import os
from datetime import datetime

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, ListFlowable, ListItem
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


class PDFGenerator:
    """Resume PDF Generator"""
    
    def __init__(self):
        if not REPORTLAB_AVAILABLE:
            raise ImportError("reportlab is required for PDF generation")
        
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Name style
        self.styles.add(ParagraphStyle(
            name='Name',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=6,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#1a1a2e')
        ))
        
        # Contact info style
        self.styles.add(ParagraphStyle(
            name='ContactInfo',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#4a4a4a'),
            spaceAfter=12
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceBefore=16,
            spaceAfter=8,
            textColor=colors.HexColor('#16213e'),
            borderPadding=4
        ))
        
        # Job title style
        self.styles.add(ParagraphStyle(
            name='JobTitle',
            parent=self.styles['Normal'],
            fontSize=12,
            fontName='Helvetica-Bold',
            spaceAfter=2,
            textColor=colors.HexColor('#1a1a2e')
        ))
        
        # Company style
        self.styles.add(ParagraphStyle(
            name='Company',
            parent=self.styles['Normal'],
            fontSize=11,
            fontName='Helvetica-Oblique',
            textColor=colors.HexColor('#4a4a4a'),
            spaceAfter=4
        ))
        
        # Bullet point style
        self.styles.add(ParagraphStyle(
            name='BulletPoint',
            parent=self.styles['Normal'],
            fontSize=10,
            leftIndent=20,
            spaceAfter=3,
            alignment=TA_JUSTIFY
        ))
        
        # Summary style
        self.styles.add(ParagraphStyle(
            name='Summary',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            textColor=colors.HexColor('#333333')
        ))
    
    def generate(self, resume_data, template='professional'):
        """Generate PDF from resume data"""
        # Create temp file
        temp_dir = tempfile.mkdtemp()
        pdf_path = os.path.join(temp_dir, 'resume.pdf')
        
        # Create document
        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        # Build content
        story = []
        
        # Add header (name and contact)
        story.extend(self._build_header(resume_data))
        
        # Add summary
        summary = resume_data.get('summary') or resume_data.get('personal_info', {}).get('summary')
        if summary:
            story.extend(self._build_summary(summary))
        
        # Add experience
        if resume_data.get('experience'):
            story.extend(self._build_experience(resume_data['experience']))
        
        # Add education
        if resume_data.get('education'):
            story.extend(self._build_education(resume_data['education']))
        
        # Add skills
        if resume_data.get('skills'):
            story.extend(self._build_skills(resume_data['skills']))
        
        # Add projects
        if resume_data.get('projects'):
            story.extend(self._build_projects(resume_data['projects']))
        
        # Add certifications
        if resume_data.get('certifications'):
            story.extend(self._build_certifications(resume_data['certifications']))
        
        # Build PDF
        doc.build(story)
        
        return pdf_path
    
    def _build_header(self, resume_data):
        """Build resume header with name and contact info"""
        elements = []
        personal = resume_data.get('personal_info', {})
        
        # Name
        name = personal.get('name', 'Your Name')
        elements.append(Paragraph(name, self.styles['Name']))
        
        # Contact info line
        contact_parts = []
        
        if personal.get('email'):
            contact_parts.append(personal['email'])
        
        if personal.get('phone'):
            contact_parts.append(personal['phone'])
        
        if personal.get('location'):
            contact_parts.append(personal['location'])
        
        if personal.get('linkedin'):
            contact_parts.append(personal['linkedin'])
        
        if contact_parts:
            contact_line = '  |  '.join(contact_parts)
            elements.append(Paragraph(contact_line, self.styles['ContactInfo']))
        
        # Horizontal line
        elements.append(HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor('#16213e'),
            spaceBefore=6,
            spaceAfter=12
        ))
        
        return elements
    
    def _build_summary(self, summary):
        """Build summary section"""
        elements = []
        elements.append(Paragraph('PROFESSIONAL SUMMARY', self.styles['SectionHeader']))
        elements.append(Paragraph(summary, self.styles['Summary']))
        return elements
    
    def _build_experience(self, experiences):
        """Build experience section"""
        elements = []
        elements.append(Paragraph('WORK EXPERIENCE', self.styles['SectionHeader']))
        
        for exp in experiences:
            # Job title and duration
            title = exp.get('title', 'Position')
            duration = exp.get('duration', '')
            
            if duration:
                title_line = f"{title} <font size=10 color='#666666'>({duration})</font>"
            else:
                title_line = title
            
            elements.append(Paragraph(title_line, self.styles['JobTitle']))
            
            # Company
            company = exp.get('company', '')
            if company:
                elements.append(Paragraph(company, self.styles['Company']))
            
            # Description
            if exp.get('description'):
                elements.append(Paragraph(exp['description'], self.styles['BulletPoint']))
            
            # Achievements
            for achievement in exp.get('achievements', []):
                bullet_text = f"• {achievement}"
                elements.append(Paragraph(bullet_text, self.styles['BulletPoint']))
            
            elements.append(Spacer(1, 8))
        
        return elements
    
    def _build_education(self, education):
        """Build education section"""
        elements = []
        elements.append(Paragraph('EDUCATION', self.styles['SectionHeader']))
        
        for edu in education:
            degree = edu.get('degree', '')
            institution = edu.get('institution', '')
            year = edu.get('year', '')
            field = edu.get('field', '')
            
            if degree:
                degree_line = degree
                if field:
                    degree_line += f" in {field}"
                if year:
                    degree_line += f" <font size=10 color='#666666'>({year})</font>"
                
                elements.append(Paragraph(degree_line, self.styles['JobTitle']))
            
            if institution:
                elements.append(Paragraph(institution, self.styles['Company']))
            
            elements.append(Spacer(1, 6))
        
        return elements
    
    def _build_skills(self, skills):
        """Build skills section"""
        elements = []
        elements.append(Paragraph('SKILLS', self.styles['SectionHeader']))
        
        # Format skills as a wrapped line
        skills_text = '  •  '.join(skills)
        elements.append(Paragraph(skills_text, self.styles['Summary']))
        
        return elements
    
    def _build_projects(self, projects):
        """Build projects section"""
        elements = []
        elements.append(Paragraph('PROJECTS', self.styles['SectionHeader']))
        
        for project in projects:
            name = project.get('name', 'Project')
            elements.append(Paragraph(name, self.styles['JobTitle']))
            
            if project.get('description'):
                elements.append(Paragraph(project['description'], self.styles['BulletPoint']))
            
            if project.get('technologies'):
                tech_line = f"Technologies: {', '.join(project['technologies'])}"
                elements.append(Paragraph(tech_line, self.styles['BulletPoint']))
            
            if project.get('link'):
                elements.append(Paragraph(f"Link: {project['link']}", self.styles['BulletPoint']))
            
            elements.append(Spacer(1, 6))
        
        return elements
    
    def _build_certifications(self, certifications):
        """Build certifications section"""
        elements = []
        elements.append(Paragraph('CERTIFICATIONS', self.styles['SectionHeader']))
        
        for cert in certifications:
            if isinstance(cert, dict):
                cert_line = cert.get('name', '')
                if cert.get('issuer'):
                    cert_line += f" - {cert['issuer']}"
                if cert.get('date'):
                    cert_line += f" ({cert['date']})"
            else:
                cert_line = str(cert)
            
            elements.append(Paragraph(f"• {cert_line}", self.styles['BulletPoint']))
        
        return elements
