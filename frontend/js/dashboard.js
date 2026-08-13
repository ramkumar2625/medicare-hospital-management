document.addEventListener('DOMContentLoaded', () => {
    // Check auth
    if (!App.getToken()) {
        window.location.href = '/login.html';
        return;
    }
    
    // Display user name
    const user = JSON.parse(localStorage.getItem('medicare_user') || '{}');
    const userNameDisplay = document.getElementById('userNameDisplay');
    if (userNameDisplay && user.username) {
        userNameDisplay.textContent = `Welcome, ${user.username} (${user.role})`;
    }
    
    // Fetch dashboard data
    fetchDashboardData();
    
    // Setup logout handler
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

async function fetchDashboardData() {
    const response = await App.apiCall('/dashboard', 'GET');
    if (response && response.success) {
        const data = response.data;
        document.getElementById('kpiPatients').textContent = data.total_patients;
        document.getElementById('kpiAppointments').textContent = data.todays_appointments;
        document.getElementById('kpiDoctors').textContent = data.available_doctors;
        document.getElementById('kpiAdmissions').textContent = data.active_admissions;
        document.getElementById('kpiLabs').textContent = data.pending_lab_tests;
        document.getElementById('kpiRevenue').textContent = '$' + data.todays_revenue;
    }
}
