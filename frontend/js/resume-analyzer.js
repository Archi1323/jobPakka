/**
 * Resume Analyzer Module
 */
const ResumeAnalyzer = {
    currentResumeId: null,
    analysisResult: null,
    
    /**
     * Initialize the analyzer
     */
    init() {
        if (!Auth.requireAuth()) return;
        
        this.bindEvents();
        this.checkUrlParams();
    },
    
    /**
     * Bind event listeners
     */
    bindEvents() {
        // File upload
        const dropZone = document.getElementById('uploadDropZone');
        const fileInput = document.getElementById('resumeFileInput');
        
        if (dropZone && fileInput) {
            dropZone.addEventListener('click', () => fileInput.click());
            
            dropZone.addEventListener('dragover', (e) => {
                e.preventDefault();
                dropZone.classList.add('dragover');
            });
            
            dropZone.addEventListener('dragleave', () => {
                dropZone.classList.remove('dragover');
            });
            
            dropZone.addEventListener('drop', (e) => {
                e.preventDefault();
                dropZone.classList.remove('dragover');
                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    this.uploadResume(files[0]);
                }
            });
            
            fileInput.addEventListener('change', (e) => {
                if (e.target.files.length > 0) {
                    this.uploadResume(e.target.files[0]);
                }
            });
        }
        
        // Analyze button
        document.getElementById('analyzeBtn')?.addEventListener('click', () => this.analyze());
        
        // Job description comparison
        document.getElementById('compareBtn')?.addEventListener('click', () => this.compareWithJob());
        
        // Resume selector
        document.getElementById('resumeSelect')?.addEventListener('change', (e) => {
            this.currentResumeId = e.target.value;
            this.loadResumeDetails();
        });
    },
    
    /**
     * Check URL parameters for resume ID
     */
    async checkUrlParams() {
        const urlParams = new URLSearchParams(window.location.search);
        const resumeId = urlParams.get('resume');
        
        if (resumeId) {
            this.currentResumeId = resumeId;
            await this.loadResumeDetails();
            await this.analyze();
        }
        
        // Load user's resumes for selection
        this.loadResumeList();
    },
    
    /**
     * Load list of user's resumes
     */
    async loadResumeList() {
        try {
            const response = await API.resume.list();
            const select = document.getElementById('resumeSelect');
            
            if (select && response.resumes) {
                select.innerHTML = '<option value="">Select a resume...</option>' +
                    response.resumes.map(r => `
                        <option value="${r.id}" ${r.id === this.currentResumeId ? 'selected' : ''}>
                            ${r.name || 'Untitled'} - ${App.formatDate(r.updated_at)}
                        </option>
                    `).join('');
            }
        } catch (error) {
            console.error('Failed to load resumes:', error);
        }
    },
    
    /**
     * Upload resume file
     */
    async uploadResume(file) {
        // Validate file type
        const validTypes = ['application/pdf', 'application/msword', 
                           'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
        
        if (!validTypes.includes(file.type)) {
            App.showToast('Please upload a PDF or Word document', 'error');
            return;
        }
        
        try {
            App.showLoading();
            
            const response = await API.resume.upload(file);
            
            this.currentResumeId = response.resume_id;
            
            // Update UI
            document.getElementById('uploadStatus').innerHTML = `
                <div class="alert alert-success">
                    <i class="fas fa-check-circle"></i>
                    <span>Resume uploaded successfully!</span>
                </div>
            `;
            
            // Load parsed data
            await this.loadResumeDetails();
            await this.loadResumeList();
            
            App.showToast('Resume uploaded and parsed!', 'success');
        } catch (error) {
            App.showToast(error.message, 'error');
        } finally {
            App.hideLoading();
        }
    },
    
    /**
     * Load resume details
     */
    async loadResumeDetails() {
        if (!this.currentResumeId) return;
        
        try {
            const response = await API.resume.get(this.currentResumeId);
            const resume = response.resume;
            
            // Show parsed preview
            const previewContainer = document.getElementById('parsedPreview');
            if (previewContainer) {
                previewContainer.innerHTML = `
                    <div class="card">
                        <div class="card-header">
                            <h3>Resume Preview</h3>
                        </div>
                        <div class="card-body">
                            <h4>${resume.personal_info?.name || 'No name detected'}</h4>
                            <p class="text-secondary">${resume.personal_info?.email || ''} ${resume.personal_info?.phone ? '| ' + resume.personal_info.phone : ''}</p>
                            
                            ${resume.skills?.length ? `
                                <div class="mt-3">
                                    <strong>Skills:</strong>
                                    <div class="keyword-tags mt-2">
                                        ${resume.skills.map(s => `<span class="tag">${s}</span>`).join('')}
                                    </div>
                                </div>
                            ` : ''}
                            
                            ${resume.experience?.length ? `
                                <div class="mt-3">
                                    <strong>Experience:</strong> ${resume.experience.length} position(s)
                                </div>
                            ` : ''}
                            
                            ${resume.education?.length ? `
                                <div class="mt-3">
                                    <strong>Education:</strong> ${resume.education.length} entry(ies)
                                </div>
                            ` : ''}
                        </div>
                    </div>
                `;
            }
            
            // Show existing analysis if available
            if (resume.analysis) {
                this.displayResults({
                    ats_score: resume.ats_score,
                    analysis: resume.analysis
                });
            }
            
        } catch (error) {
            App.showToast(error.message, 'error');
        }
    },
    
    /**
     * Analyze the resume
     */
    async analyze() {
        if (!this.currentResumeId) {
            App.showToast('Please upload or select a resume first', 'warning');
            return;
        }
        
        try {
            App.showLoading();
            
            const jobDescription = document.getElementById('jobDescription')?.value || '';
            
            const response = await API.analyzer.analyze(this.currentResumeId, jobDescription);
            
            this.analysisResult = response.result;
            this.displayResults(response.result);
            
            App.showToast('Analysis complete!', 'success');
        } catch (error) {
            App.showToast(error.message, 'error');
        } finally {
            App.hideLoading();
        }
    },
    
    /**
     * Display analysis results
     */
    displayResults(result) {
        const resultsContainer = document.getElementById('analysisResults');
        if (!resultsContainer) return;
        
        const analysis = result.analysis;
        const atsScore = result.ats_score;
        
        // Determine score color
        let scoreClass = 'danger';
        if (atsScore >= 80) scoreClass = 'success';
        else if (atsScore >= 60) scoreClass = 'warning';
        
        resultsContainer.innerHTML = `
            <!-- ATS Score -->
            <div class="analysis-card">
                <div class="analysis-card-body" style="text-align: center; padding: 2rem;">
                    <div class="score-circle">
                        <span class="score-value">${atsScore}</span>
                        <span class="score-label">ATS Score</span>
                    </div>
                    <p class="mt-3 text-secondary">
                        ${atsScore >= 80 ? 'Excellent! Your resume is well-optimized.' :
                          atsScore >= 60 ? 'Good, but there\'s room for improvement.' :
                          'Your resume needs significant improvements.'}
                    </p>
                </div>
            </div>
            
            <!-- Keywords Analysis -->
            <div class="analysis-card">
                <div class="analysis-card-header">
                    <i class="fas fa-key"></i>
                    <h3>Keywords Analysis</h3>
                </div>
                <div class="analysis-card-body">
                    <div class="mb-3">
                        <strong>Technical Keywords Found (${analysis.keywords?.technical_count || 0}):</strong>
                        <div class="keyword-tags mt-2">
                            ${(analysis.keywords?.technical_keywords || []).map(k => 
                                `<span class="tag tag-primary">${k}</span>`
                            ).join('') || '<span class="text-muted">None detected</span>'}
                        </div>
                    </div>
                    <div class="mb-3">
                        <strong>Soft Skills (${analysis.keywords?.soft_skills_count || 0}):</strong>
                        <div class="keyword-tags mt-2">
                            ${(analysis.keywords?.soft_skills || []).map(k => 
                                `<span class="tag tag-success">${k}</span>`
                            ).join('') || '<span class="text-muted">None detected</span>'}
                        </div>
                    </div>
                    <div>
                        <strong>Action Verbs (${analysis.keywords?.action_verbs_count || 0}):</strong>
                        <div class="keyword-tags mt-2">
                            ${(analysis.keywords?.action_verbs || []).map(k => 
                                `<span class="tag">${k}</span>`
                            ).join('') || '<span class="text-muted">None detected</span>'}
                        </div>
                    </div>
                    ${analysis.keywords?.job_match_percentage ? `
                        <div class="mt-3">
                            <strong>Job Match:</strong>
                            <div class="progress-bar mt-2">
                                <div class="progress-fill" style="width: ${analysis.keywords.job_match_percentage}%"></div>
                            </div>
                            <span class="text-secondary">${analysis.keywords.job_match_percentage}% match with job description</span>
                        </div>
                    ` : ''}
                </div>
            </div>
            
            <!-- Suggestions -->
            <div class="analysis-card">
                <div class="analysis-card-header">
                    <i class="fas fa-lightbulb"></i>
                    <h3>Improvement Suggestions</h3>
                </div>
                <div class="analysis-card-body">
                    <div class="suggestion-list">
                        ${(analysis.suggestions || []).map(s => `
                            <div class="suggestion-item">
                                <div class="suggestion-icon ${s.priority || 'medium'}">
                                    <i class="fas fa-${s.priority === 'high' ? 'exclamation' : s.priority === 'low' ? 'info' : 'flag'}"></i>
                                </div>
                                <div class="suggestion-content">
                                    <h4>${s.category}: ${s.suggestion}</h4>
                                    ${s.example ? `<p>${s.example}</p>` : ''}
                                </div>
                            </div>
                        `).join('') || '<p class="text-muted">No suggestions at this time.</p>'}
                    </div>
                </div>
            </div>
            
            <!-- Strengths -->
            ${analysis.strengths?.length ? `
                <div class="analysis-card">
                    <div class="analysis-card-header">
                        <i class="fas fa-star"></i>
                        <h3>Strengths</h3>
                    </div>
                    <div class="analysis-card-body">
                        <ul style="list-style: none; padding: 0;">
                            ${analysis.strengths.map(s => `
                                <li style="padding: 0.5rem 0; display: flex; align-items: center; gap: 0.5rem;">
                                    <i class="fas fa-check-circle" style="color: var(--secondary);"></i>
                                    ${s}
                                </li>
                            `).join('')}
                        </ul>
                    </div>
                </div>
            ` : ''}
            
            <!-- Missing Keywords -->
            ${analysis.missing_keywords?.length ? `
                <div class="analysis-card">
                    <div class="analysis-card-header">
                        <i class="fas fa-search-minus"></i>
                        <h3>Missing Keywords</h3>
                    </div>
                    <div class="analysis-card-body">
                        <p class="text-secondary mb-2">Consider adding these keywords from the job description:</p>
                        <div class="keyword-tags">
                            ${analysis.missing_keywords.map(k => 
                                `<span class="tag tag-danger">${k}</span>`
                            ).join('')}
                        </div>
                    </div>
                </div>
            ` : ''}
            
            <!-- Grammar Issues -->
            ${analysis.grammar?.issue_count > 0 ? `
                <div class="analysis-card">
                    <div class="analysis-card-header">
                        <i class="fas fa-spell-check"></i>
                        <h3>Grammar & Spelling</h3>
                    </div>
                    <div class="analysis-card-body">
                        <p>${analysis.grammar.issue_count} issue(s) found</p>
                        ${analysis.grammar.grammar_issues?.slice(0, 5).map(issue => `
                            <div class="alert alert-warning mt-2">
                                <p><strong>${issue.message}</strong></p>
                                ${issue.context ? `<p class="text-secondary">"${issue.context}"</p>` : ''}
                                ${issue.suggestions?.length ? `<p>Suggestions: ${issue.suggestions.join(', ')}</p>` : ''}
                            </div>
                        `).join('') || ''}
                    </div>
                </div>
            ` : ''}
        `;
        
        resultsContainer.style.display = 'block';
    },
    
    /**
     * Compare resume with job description
     */
    async compareWithJob() {
        const jobDescription = document.getElementById('jobDescription')?.value;
        
        if (!jobDescription) {
            App.showToast('Please enter a job description', 'warning');
            return;
        }
        
        if (!this.currentResumeId) {
            App.showToast('Please upload or select a resume first', 'warning');
            return;
        }
        
        try {
            App.showLoading();
            
            const response = await API.analyzer.compareWithJob(this.currentResumeId, jobDescription);
            
            this.displayComparisonResults(response.result);
            
            App.showToast('Comparison complete!', 'success');
        } catch (error) {
            App.showToast(error.message, 'error');
        } finally {
            App.hideLoading();
        }
    },
    
    /**
     * Display comparison results
     */
    displayComparisonResults(result) {
        const container = document.getElementById('comparisonResults');
        if (!container) return;
        
        container.innerHTML = `
            <div class="card">
                <div class="card-header">
                    <h3>Job Match Analysis</h3>
                </div>
                <div class="card-body">
                    <div class="text-center mb-4">
                        <div class="score-circle" style="width: 120px; height: 120px;">
                            <span class="score-value" style="font-size: 2rem;">${result.match_percentage}%</span>
                            <span class="score-label">Match</span>
                        </div>
                        <p class="mt-3">${result.recommendation}</p>
                    </div>
                    
                    <div class="mb-3">
                        <strong>Matching Keywords:</strong>
                        <div class="keyword-tags mt-2">
                            ${result.matching_keywords.map(k => 
                                `<span class="tag tag-success">${k}</span>`
                            ).join('') || '<span class="text-muted">None</span>'}
                        </div>
                    </div>
                    
                    <div class="mb-3">
                        <strong>Missing Keywords:</strong>
                        <div class="keyword-tags mt-2">
                            ${result.missing_keywords.map(k => 
                                `<span class="tag tag-danger">${k}</span>`
                            ).join('') || '<span class="text-muted">None</span>'}
                        </div>
                    </div>
                    
                    ${result.additional_skills?.length ? `
                        <div>
                            <strong>Your Additional Skills:</strong>
                            <div class="keyword-tags mt-2">
                                ${result.additional_skills.map(k => 
                                    `<span class="tag">${k}</span>`
                                ).join('')}
                            </div>
                        </div>
                    ` : ''}
                </div>
            </div>
        `;
        
        container.style.display = 'block';
    }
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('analyzerPage')) {
        ResumeAnalyzer.init();
    }
});
