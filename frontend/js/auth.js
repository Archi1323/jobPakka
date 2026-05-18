/**
 * Authentication Handler for jobPakka
 */
const Auth = {
    /**
     * Check if user is authenticated
     */
    isAuthenticated() {
        return !!API.getToken();
    },
    
    /**
     * Get current user
     */
    getCurrentUser() {
        return API.getUser();
    },
    
    /**
     * Update navigation based on auth state
     */
    updateNavigation() {
        const navAuth = document.getElementById('navAuth');
        const navUser = document.getElementById('navUser');
        
        if (!navAuth || !navUser) return;
        
        if (this.isAuthenticated()) {
            navAuth.style.display = 'none';
            navUser.style.display = 'flex';
            
            const user = this.getCurrentUser();
            if (user) {
                // Update user display if needed
            }
        } else {
            navAuth.style.display = 'flex';
            navUser.style.display = 'none';
        }
    },
    
    /**
     * Handle logout
     */
    logout() {
        API.auth.logout();
    },
    
    /**
     * Require authentication for a page
     */
    requireAuth() {
        if (!this.isAuthenticated()) {
            window.location.href = '/pages/login.html';
            return false;
        }
        return true;
    },
    
    /**
     * Redirect if already authenticated
     */
    redirectIfAuthenticated() {
        if (this.isAuthenticated()) {
            window.location.href = '/pages/dashboard.html';
            return true;
        }
        return false;
    }
};

// Initialize auth state on page load
document.addEventListener('DOMContentLoaded', () => {
    Auth.updateNavigation();
    
    // Handle logout button
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            Auth.logout();
        });
    }
});
