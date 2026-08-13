document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('loginForm');
    
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            const loginBtn = document.getElementById('loginBtn');
            
            App.hideError('loginAlert');
            
            // Basic validation
            if (!username || !password) {
                App.showError('loginAlert', 'Please enter both username and password.');
                return;
            }
            
            loginBtn.textContent = 'Logging in...';
            loginBtn.disabled = true;
            
            const response = await App.apiCall('/login', 'POST', { username, password });
            
            if (response && response.success) {
                App.setToken(response.token, response.user);
                window.location.href = '/dashboard.html';
            } else {
                App.showError('loginAlert', response ? response.message : 'Login failed');
                loginBtn.textContent = 'Login';
                loginBtn.disabled = false;
            }
        });
    }
    
    // Logout functionality for other pages
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            await App.apiCall('/logout', 'POST');
            App.clearToken();
            window.location.href = '/login.html';
        });
    }
});
