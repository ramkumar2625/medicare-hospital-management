// Core application utilities

const API_BASE = '/api';

const App = {
    // Get token from local storage
    getToken: function() {
        return localStorage.getItem('medicare_token');
    },
    
    // Set token to local storage
    setToken: function(token, user) {
        localStorage.setItem('medicare_token', token);
        localStorage.setItem('medicare_user', JSON.stringify(user));
    },
    
    // Clear token and user info
    clearToken: function() {
        localStorage.removeItem('medicare_token');
        localStorage.removeItem('medicare_user');
    },
    
    // Core API request wrapper
    apiCall: async function(endpoint, method = 'GET', data = null) {
        const url = `${API_BASE}${endpoint}`;
        const token = this.getToken();
        
        const headers = {
            'Content-Type': 'application/json'
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        const options = {
            method: method,
            headers: headers
        };
        
        if (data && (method === 'POST' || method === 'PUT')) {
            options.body = JSON.stringify(data);
        }
        
        try {
            const response = await fetch(url, options);
            
            // If unauthorized, redirect to login
            if (response.status === 401 && endpoint !== '/login') {
                this.clearToken();
                window.location.href = '/login.html';
                return null;
            }
            
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            return { success: false, message: 'Network error occurred' };
        }
    },
    
    showError: function(elementId, message) {
        const el = document.getElementById(elementId);
        if (el) {
            el.textContent = message;
            el.style.display = 'block';
        } else {
            alert(message);
        }
    },
    
    hideError: function(elementId) {
        const el = document.getElementById(elementId);
        if (el) {
            el.style.display = 'none';
        }
    }
};
