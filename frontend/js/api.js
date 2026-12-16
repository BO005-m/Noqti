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

// Called when the backend rejects the token (expired / invalid).
// Clears the stored session and sends the user back to the login page.
function handleUnauthorized() {
    localStorage.removeItem('noqti_token');
    localStorage.removeItem('noqti_user');
    if (!window.location.pathname.endsWith('login.html')) {
        window.location.href = 'login.html';
    }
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
    
    if (response.status === 401) {
        handleUnauthorized();
        throw new Error('Session expirée. Veuillez vous reconnecter.');
    }
    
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
        
        const data = await response.json().catch(() => null);
        
        if (!response.ok) {
            throw new Error(data?.detail || 'Identifiants invalides');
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
    },

    async create(data) {
        return apiRequest('/classes', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
    },

    async update(id, data) {
        return apiRequest(`/classes/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
    },

    async delete(id) {
        return apiRequest(`/classes/${id}`, {
            method: 'DELETE'
        });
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
        
        const data = await response.json().catch(() => null);
        
        if (response.status === 401) {
            handleUnauthorized();
            throw new Error('Session expirée. Veuillez vous reconnecter.');
        }
        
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
    },

    async delete(id) {
        return apiRequest(`/grade-sheets/${id}`, {
            method: 'DELETE'
        });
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
        
        const data = await response.json().catch(() => null);

        if (response.status === 401) {
            handleUnauthorized();
            throw new Error('Session expirée. Veuillez vous reconnecter.');
        }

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
        
        if (response.status === 401) {
            handleUnauthorized();
            throw new Error('Session expirée. Veuillez vous reconnecter.');
        }
        
        if (!response.ok) {
            const errData = await response.json().catch(() => null);
            throw new Error(errData?.detail || 'Erreur lors de la génération du rapport');
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `class-report-${classId}.pdf`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
    },

    async downloadExamReport(classId, examLabel) {
        const token = getAuthToken();
        const url = `${API_BASE_URL}/reports/class/${classId}/exam/${encodeURIComponent(examLabel)}/pdf`;
        const response = await fetch(url, {
            method: 'POST',
            headers: token ? { 'Authorization': `Bearer ${token}` } : {}
        });

        if (response.status === 401) {
            handleUnauthorized();
            throw new Error('Session expirée. Veuillez vous reconnecter.');
        }

        if (!response.ok) {
            const errData = await response.json().catch(() => null);
            throw new Error(errData?.detail || 'Erreur lors de la génération du rapport');
        }

        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = `report-${classId}-${examLabel}.pdf`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(downloadUrl);
    }
};

window.authAPI = authAPI;
window.classesAPI = classesAPI;
window.gradeSheetsAPI = gradeSheetsAPI;
window.analyticsAPI = analyticsAPI;
window.reportsAPI = reportsAPI;
window.uploadsAPI = uploadsAPI;
