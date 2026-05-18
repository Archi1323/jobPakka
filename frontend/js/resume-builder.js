/**
 * Resume Builder Module
 */
const ResumeBuilder = {
    resumeData: {
        personal_info: {
            name: '',
            email: '',
            phone: '',
            location: '',
            linkedin: '',
            github: '',
            summary: ''
        },
        education: [],
        experience: [],
        skills: [],
        projects: [],
        certifications: []
    },
    
    /**
     * Initialize the builder
     */
    init() {
        if (!Auth.requireAuth()) return;
        
        this.bindEvents();
        this.loadDraft();
        this.updatePreview();
    },
    
    /**
     * Bind event listeners
     */
    bindEvents() {
        // Personal info inputs
        document.querySelectorAll('#personalInfoForm input, #personalInfoForm textarea').forEach(input => {
            input.addEventListener('input', (e) => {
                this.resumeData.personal_info[e.target.name] = e.target.value;
                this.updatePreview();
                this.saveDraft();
            });
        });
        
        // Skills input
        const skillsInput = document.getElementById('skillsInput');
        if (skillsInput) {
            skillsInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    this.addSkill(e.target.value.trim());
                    e.target.value = '';
                }
            });
        }
        
        // Add buttons
        document.getElementById('addEducation')?.addEventListener('click', () => this.addEducation());
        document.getElementById('addExperience')?.addEventListener('click', () => this.addExperience());
        document.getElementById('addProject')?.addEventListener('click', () => this.addProject());
        document.getElementById('addCertification')?.addEventListener('click', () => this.addCertification());
        
        // Save and Download buttons
        document.getElementById('saveResume')?.addEventListener('click', () => this.saveResume());
        document.getElementById('downloadResume')?.addEventListener('click', () => this.downloadResume());
        document.getElementById('analyzeResume')?.addEventListener('click', () => this.analyzeResume());
    },
    
    /**
     * Add skill
     */
    addSkill(skill) {
        if (!skill || this.resumeData.skills.includes(skill)) return;
        
        this.resumeData.skills.push(skill);
        this.renderSkills();
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Remove skill
     */
    removeSkill(index) {
        this.resumeData.skills.splice(index, 1);
        this.renderSkills();
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Render skills tags
     */
    renderSkills() {
        const container = document.getElementById('skillsContainer');
        if (!container) return;
        
        container.innerHTML = this.resumeData.skills.map((skill, index) => `
            <span class="tag tag-primary">
                ${skill}
                <button type="button" onclick="ResumeBuilder.removeSkill(${index})" class="tag-remove">&times;</button>
            </span>
        `).join('');
    },
    
    /**
     * Add education entry
     */
    addEducation() {
        this.resumeData.education.push({
            degree: '',
            field: '',
            institution: '',
            year: '',
            gpa: ''
        });
        this.renderEducation();
        this.saveDraft();
    },
    
    /**
     * Remove education entry
     */
    removeEducation(index) {
        this.resumeData.education.splice(index, 1);
        this.renderEducation();
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Render education entries
     */
    renderEducation() {
        const container = document.getElementById('educationContainer');
        if (!container) return;
        
        container.innerHTML = this.resumeData.education.map((edu, index) => `
            <div class="item-card">
                <div class="item-card-header">
                    <span class="item-card-title">Education #${index + 1}</span>
                    <div class="item-card-actions">
                        <button type="button" onclick="ResumeBuilder.removeEducation(${index})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
                <div class="form-group">
                    <input type="text" class="form-input" placeholder="Degree (e.g., Bachelor of Science)"
                           value="${edu.degree}" onchange="ResumeBuilder.updateEducation(${index}, 'degree', this.value)">
                </div>
                <div class="form-group">
                    <input type="text" class="form-input" placeholder="Field of Study"
                           value="${edu.field}" onchange="ResumeBuilder.updateEducation(${index}, 'field', this.value)">
                </div>
                <div class="form-group">
                    <input type="text" class="form-input" placeholder="Institution"
                           value="${edu.institution}" onchange="ResumeBuilder.updateEducation(${index}, 'institution', this.value)">
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div class="form-group">
                        <input type="text" class="form-input" placeholder="Year"
                               value="${edu.year}" onchange="ResumeBuilder.updateEducation(${index}, 'year', this.value)">
                    </div>
                    <div class="form-group">
                        <input type="text" class="form-input" placeholder="GPA (optional)"
                               value="${edu.gpa || ''}" onchange="ResumeBuilder.updateEducation(${index}, 'gpa', this.value)">
                    </div>
                </div>
            </div>
        `).join('');
    },
    
    /**
     * Update education field
     */
    updateEducation(index, field, value) {
        this.resumeData.education[index][field] = value;
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Add experience entry
     */
    addExperience() {
        this.resumeData.experience.push({
            title: '',
            company: '',
            duration: '',
            description: '',
            achievements: []
        });
        this.renderExperience();
        this.saveDraft();
    },
    
    /**
     * Remove experience entry
     */
    removeExperience(index) {
        this.resumeData.experience.splice(index, 1);
        this.renderExperience();
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Render experience entries
     */
    renderExperience() {
        const container = document.getElementById('experienceContainer');
        if (!container) return;
        
        container.innerHTML = this.resumeData.experience.map((exp, index) => `
            <div class="item-card">
                <div class="item-card-header">
                    <span class="item-card-title">Experience #${index + 1}</span>
                    <div class="item-card-actions">
                        <button type="button" onclick="ResumeBuilder.removeExperience(${index})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
                <div class="form-group">
                    <input type="text" class="form-input" placeholder="Job Title"
                           value="${exp.title}" onchange="ResumeBuilder.updateExperience(${index}, 'title', this.value)">
                </div>
                <div class="form-group">
                    <input type="text" class="form-input" placeholder="Company"
                           value="${exp.company}" onchange="ResumeBuilder.updateExperience(${index}, 'company', this.value)">
                </div>
                <div class="form-group">
                    <input type="text" class="form-input" placeholder="Duration (e.g., Jan 2020 - Present)"
                           value="${exp.duration}" onchange="ResumeBuilder.updateExperience(${index}, 'duration', this.value)">
                </div>
                <div class="form-group">
                    <textarea class="form-textarea" placeholder="Description and achievements (one per line)"
                              onchange="ResumeBuilder.updateExperience(${index}, 'description', this.value)">${exp.description}</textarea>
                </div>
            </div>
        `).join('');
    },
    
    /**
     * Update experience field
     */
    updateExperience(index, field, value) {
        this.resumeData.experience[index][field] = value;
        
        // Parse description into achievements if it contains line breaks
        if (field === 'description' && value.includes('\n')) {
            this.resumeData.experience[index].achievements = value.split('\n').filter(line => line.trim());
        }
        
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Add project entry
     */
    addProject() {
        this.resumeData.projects.push({
            name: '',
            description: '',
            technologies: [],
            link: ''
        });
        this.renderProjects();
        this.saveDraft();
    },
    
    /**
     * Remove project entry
     */
    removeProject(index) {
        this.resumeData.projects.splice(index, 1);
        this.renderProjects();
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Render project entries
     */
    renderProjects() {
        const container = document.getElementById('projectsContainer');
        if (!container) return;
        
        container.innerHTML = this.resumeData.projects.map((proj, index) => `
            <div class="item-card">
                <div class="item-card-header">
                    <span class="item-card-title">Project #${index + 1}</span>
                    <div class="item-card-actions">
                        <button type="button" onclick="ResumeBuilder.removeProject(${index})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
                <div class="form-group">
                    <input type="text" class="form-input" placeholder="Project Name"
                           value="${proj.name}" onchange="ResumeBuilder.updateProject(${index}, 'name', this.value)">
                </div>
                <div class="form-group">
                    <textarea class="form-textarea" placeholder="Description"
                              onchange="ResumeBuilder.updateProject(${index}, 'description', this.value)">${proj.description}</textarea>
                </div>
                <div class="form-group">
                    <input type="text" class="form-input" placeholder="Technologies (comma-separated)"
                           value="${proj.technologies.join(', ')}" 
                           onchange="ResumeBuilder.updateProject(${index}, 'technologies', this.value.split(',').map(t => t.trim()))">
                </div>
                <div class="form-group">
                    <input type="url" class="form-input" placeholder="Project Link (optional)"
                           value="${proj.link || ''}" onchange="ResumeBuilder.updateProject(${index}, 'link', this.value)">
                </div>
            </div>
        `).join('');
    },
    
    /**
     * Update project field
     */
    updateProject(index, field, value) {
        this.resumeData.projects[index][field] = value;
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Add certification
     */
    addCertification() {
        this.resumeData.certifications.push({
            name: '',
            issuer: '',
            date: ''
        });
        this.renderCertifications();
        this.saveDraft();
    },
    
    /**
     * Render certifications
     */
    renderCertifications() {
        const container = document.getElementById('certificationsContainer');
        if (!container) return;
        
        container.innerHTML = this.resumeData.certifications.map((cert, index) => `
            <div class="item-card">
                <div class="item-card-header">
                    <span class="item-card-title">Certification #${index + 1}</span>
                    <div class="item-card-actions">
                        <button type="button" onclick="ResumeBuilder.removeCertification(${index})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
                <div class="form-group">
                    <input type="text" class="form-input" placeholder="Certification Name"
                           value="${cert.name}" onchange="ResumeBuilder.updateCertification(${index}, 'name', this.value)">
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div class="form-group">
                        <input type="text" class="form-input" placeholder="Issuing Organization"
                               value="${cert.issuer}" onchange="ResumeBuilder.updateCertification(${index}, 'issuer', this.value)">
                    </div>
                    <div class="form-group">
                        <input type="text" class="form-input" placeholder="Date"
                               value="${cert.date}" onchange="ResumeBuilder.updateCertification(${index}, 'date', this.value)">
                    </div>
                </div>
            </div>
        `).join('');
    },
    
    /**
     * Remove certification
     */
    removeCertification(index) {
        this.resumeData.certifications.splice(index, 1);
        this.renderCertifications();
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Update certification field
     */
    updateCertification(index, field, value) {
        this.resumeData.certifications[index][field] = value;
        this.updatePreview();
        this.saveDraft();
    },
    
    /**
     * Update live preview
     */
    updatePreview() {
        const preview = document.getElementById('resumePreview');
        if (!preview) return;
        
        const data = this.resumeData;
        const personal = data.personal_info;
        
        let html = `
            <div class="resume-document">
                <h1>${personal.name || 'Your Name'}</h1>
                <div class="contact-info">
                    ${[personal.email, personal.phone, personal.location].filter(Boolean).join(' | ')}
                    ${personal.linkedin ? `<br>${personal.linkedin}` : ''}
                    ${personal.github ? ` | ${personal.github}` : ''}
                </div>
        `;
        
        // Summary
        if (personal.summary) {
            html += `
                <div class="section">
                    <div class="section-header">Professional Summary</div>
                    <p>${personal.summary}</p>
                </div>
            `;
        }
        
        // Experience
        if (data.experience.length > 0) {
            html += `<div class="section"><div class="section-header">Experience</div>`;
            data.experience.forEach(exp => {
                html += `
                    <div style="margin-bottom: 1rem;">
                        <div style="font-weight: 600;">${exp.title || 'Position'}</div>
                        <div style="color: #666; font-style: italic;">${exp.company || 'Company'} ${exp.duration ? `| ${exp.duration}` : ''}</div>
                        ${exp.description ? `<p style="margin-top: 0.5rem; font-size: 0.9rem;">${exp.description.replace(/\n/g, '<br>')}</p>` : ''}
                    </div>
                `;
            });
            html += `</div>`;
        }
        
        // Education
        if (data.education.length > 0) {
            html += `<div class="section"><div class="section-header">Education</div>`;
            data.education.forEach(edu => {
                html += `
                    <div style="margin-bottom: 0.75rem;">
                        <div style="font-weight: 600;">${edu.degree || 'Degree'}${edu.field ? ` in ${edu.field}` : ''}</div>
                        <div style="color: #666;">${edu.institution || 'Institution'}${edu.year ? ` | ${edu.year}` : ''}${edu.gpa ? ` | GPA: ${edu.gpa}` : ''}</div>
                    </div>
                `;
            });
            html += `</div>`;
        }
        
        // Skills
        if (data.skills.length > 0) {
            html += `
                <div class="section">
                    <div class="section-header">Skills</div>
                    <p>${data.skills.join(' • ')}</p>
                </div>
            `;
        }
        
        // Projects
        if (data.projects.length > 0) {
            html += `<div class="section"><div class="section-header">Projects</div>`;
            data.projects.forEach(proj => {
                html += `
                    <div style="margin-bottom: 0.75rem;">
                        <div style="font-weight: 600;">${proj.name || 'Project'}</div>
                        ${proj.description ? `<p style="font-size: 0.9rem; margin: 0.25rem 0;">${proj.description}</p>` : ''}
                        ${proj.technologies.length > 0 ? `<p style="font-size: 0.85rem; color: #666;"><em>Technologies: ${proj.technologies.join(', ')}</em></p>` : ''}
                    </div>
                `;
            });
            html += `</div>`;
        }
        
        // Certifications
        if (data.certifications.length > 0) {
            html += `<div class="section"><div class="section-header">Certifications</div>`;
            data.certifications.forEach(cert => {
                html += `
                    <div style="margin-bottom: 0.5rem;">
                        <span style="font-weight: 500;">${cert.name || 'Certification'}</span>
                        ${cert.issuer ? ` - ${cert.issuer}` : ''}
                        ${cert.date ? ` (${cert.date})` : ''}
                    </div>
                `;
            });
            html += `</div>`;
        }
        
        html += `</div>`;
        preview.innerHTML = html;
    },
    
    /**
     * Save draft to localStorage
     */
    saveDraft() {
        localStorage.setItem('jobpakka_resume_draft', JSON.stringify(this.resumeData));
    },
    
    /**
     * Load draft from localStorage
     */
    loadDraft() {
        const draft = localStorage.getItem('jobpakka_resume_draft');
        if (draft) {
            try {
                this.resumeData = JSON.parse(draft);
                this.populateForm();
                this.renderSkills();
                this.renderEducation();
                this.renderExperience();
                this.renderProjects();
                this.renderCertifications();
            } catch (e) {
                console.error('Failed to load draft:', e);
            }
        }
    },
    
    /**
     * Populate form with loaded data
     */
    populateForm() {
        const personal = this.resumeData.personal_info;
        Object.keys(personal).forEach(key => {
            const input = document.querySelector(`[name="${key}"]`);
            if (input) {
                input.value = personal[key];
            }
        });
    },
    
    /**
     * Save resume to server
     */
    async saveResume() {
        try {
            App.showLoading();
            
            const resumeId = localStorage.getItem('jobpakka_current_resume_id');
            
            let response;
            if (resumeId) {
                response = await API.resume.update(resumeId, this.resumeData);
            } else {
                response = await API.resume.create(this.resumeData);
                if (response.resume_id) {
                    localStorage.setItem('jobpakka_current_resume_id', response.resume_id);
                }
            }
            
            App.showToast('Resume saved successfully!', 'success');
        } catch (error) {
            App.showToast(error.message, 'error');
        } finally {
            App.hideLoading();
        }
    },
    
    /**
     * Download resume as PDF
     */
    async downloadResume() {
        const resumeId = localStorage.getItem('jobpakka_current_resume_id');
        
        if (!resumeId) {
            // Save first
            await this.saveResume();
        }
        
        const finalResumeId = localStorage.getItem('jobpakka_current_resume_id');
        if (finalResumeId) {
            const token = API.getToken();
            const url = `${API.baseUrl}/resume/${finalResumeId}/download`;
            
            // Create a temporary link and trigger download
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', 'resume.pdf');
            
            // Add auth header via fetch and blob
            try {
                App.showLoading();
                const response = await fetch(url, {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                
                if (!response.ok) throw new Error('Download failed');
                
                const blob = await response.blob();
                const blobUrl = URL.createObjectURL(blob);
                link.href = blobUrl;
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                URL.revokeObjectURL(blobUrl);
                
                App.showToast('Resume downloaded!', 'success');
            } catch (error) {
                App.showToast(error.message, 'error');
            } finally {
                App.hideLoading();
            }
        }
    },
    
    /**
     * Analyze current resume
     */
    async analyzeResume() {
        const resumeId = localStorage.getItem('jobpakka_current_resume_id');
        
        if (!resumeId) {
            await this.saveResume();
        }
        
        const finalResumeId = localStorage.getItem('jobpakka_current_resume_id');
        if (finalResumeId) {
            window.location.href = `analyzer.html?resume=${finalResumeId}`;
        }
    }
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('resumeBuilderForm')) {
        ResumeBuilder.init();
    }
});
