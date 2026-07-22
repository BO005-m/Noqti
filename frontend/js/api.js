/* ========================================
   Noqti - API Helper
   ======================================== */

const API_BASE_URL = '/api';

// ========================================
// Helper Functions
// ========================================
function getAuthToken() {
    return localStorage.getItem('noqti_token');
}

async function apiRequest(endpoint, options = {}) {
    const token = getAuthToken();
    const headers = {
        ...options.headers
    };
    
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers
    });
    
    const data = await response.json().catch(() => null);
    
    if (!response.ok) {
        throw new Error(data?.detail || 'Request failed');
    }
    
    return data;
}

// ========================================
// Auth API
// ========================================
const authAPI = {
    async login(email, password) {
        const formData = new FormData();
        formData.append('username', email);
        formData.append('password', password);
        
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data?.detail || 'Login failed');
        }
        
        return data;
    },
    
    async register(userData) {
        return apiRequest('/auth/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(userData)
        });
    },
    
    async getMe() {
        return apiRequest('/users/me');
    }
};

// ========================================
// Classes API
// ========================================
const classesAPI = {
    async getAll() {
        return apiRequest('/classes');
    },

    async getOne(id) {
        return apiRequest(`/classes/${id}`);
    }
};

// ========================================
// Grade Sheets API
// ========================================
const gradeSheetsAPI = {
    async upload(classId, file) {
        const formData = new FormData();
        formData.append('class_id', classId);
        formData.append('file', file);
        
        const token = getAuthToken();
        const response = await fetch(`${API_BASE_URL}/grade-sheets/upload`, {
            method: 'POST',
            headers: token ? { 'Authorization': `Bearer ${token}` } : {},
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data?.detail || 'Upload failed');
        }
        
        return data;
    },
    
    async getAll() {
        return apiRequest('/grade-sheets');
    },
    
    async getOne(id) {
        return apiRequest(`/grade-sheets/${id}`);
    }
};

// ========================================
// Analytics API
// ========================================
const analyticsAPI = {
    async getClassAnalytics(classId) {
        return apiRequest(`/analytics/class/${classId}`);
    },
    
    async getDashboardStats() {
        return apiRequest('/analytics/dashboard');
    }
};

// ========================================
// Uploads API
// ========================================
const uploadsAPI = {
    async upload(file) {
        const formData = new FormData();
        formData.append('file', file);
        
        const token = getAuthToken();
        const response = await fetch(`${API_BASE_URL}/uploads`, {
            method: 'POST',
            headers: token ? { 'Authorization': `Bearer ${token}` } : {},
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data?.detail || 'Upload failed');
        }
        
        return data;
    },
    
    async getAll() {
        return apiRequest('/uploads');
    },
    
    async getOne(id) {
        return apiRequest(`/uploads/${id}`);
    },
    
    async delete(id) {
        return apiRequest(`/uploads/${id}`, {
            method: 'DELETE'
        });
    }
};

// ========================================
// Reports API
// ========================================
const reportsAPI = {
    async downloadClassReport(classId) {
        const token = getAuthToken();
        const response = await fetch(`${API_BASE_URL}/reports/class/${classId}/pdf`, {
            headers: token ? { 'Authorization': `Bearer ${token}` } : {}
        });
        
        if (!response.ok) {
            throw new Error('Failed to download report');
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `class-report-${classId}.pdf`;
        a.click();
        window.URL.revokeObjectURL(url);
    }
};

window.authAPI = authAPI;
window.classesAPI = classesAPI;
window.gradeSheetsAPI = gradeSheetsAPI;
window.analyticsAPI = analyticsAPI;
window.reportsAPI = reportsAPI;
window.uploadsAPI = uploadsAPI;
