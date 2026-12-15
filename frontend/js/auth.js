/* ========================================
   Noqti - Authentication
   ======================================== */

// Note: In a real app, import from api.js. For simplicity, we'll define here.
// For vanilla JS without modules, we'll attach to window.

window.noqtiAuth = {
    user: null,
    token: null,
    
    init() {
        this.token = localStorage.getItem('noqti_token');
        this.user = JSON.parse(localStorage.getItem('noqti_user') || 'null');
    },
    
    isAuthenticated() {
        const token = this.token || localStorage.getItem('noqti_token');
        if (!token) return false;
        try {
            const parts = token.split('.');
            if (parts.length !== 3) return false;
            const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
            const payload = JSON.parse(atob(base64));
            if (payload && typeof payload.exp === 'number' && Date.now() >= payload.exp * 1000) {
                this.token = null;
                this.user = null;
                localStorage.removeItem('noqti_token');
                localStorage.removeItem('noqti_user');
                return false;
            }
            return true;
        } catch (e) {
            return false;
        }
    },
    
    async login(email, password) {
        try {
            const data = await window.authAPI.login(email, password);
            this.token = data.access_token;
            localStorage.setItem('noqti_token', this.token);
            
            // Fetch real user profile from backend
            const userData = await window.authAPI.getMe();
            this.user = userData;
            localStorage.setItem('noqti_user', JSON.stringify(this.user));
            
            // Redirect to dashboard after successful authentication
            window.location.href = 'dashboard.html';
            return { success: true };
        } catch (error) {
            throw error;
        }
    },
    
    async register(name, email, password) {
        try {
            await window.authAPI.register({ name, email, password });
            // Automatically log in to get session token and details
            return await this.login(email, password);
        } catch (error) {
            throw error;
        }
    },
    
    logout() {
        this.user = null;
        this.token = null;
        localStorage.removeItem('noqti_token');
        localStorage.removeItem('noqti_user');
        
        // Redirect to landing
        window.location.href = 'index.html';
    },
    
    getUser() {
        return this.user;
    }
};

// Initialize on load
document.addEventListener('DOMContentLoaded', () => {
    window.noqtiAuth.init();
});
