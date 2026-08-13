document.addEventListener('DOMContentLoaded', () => {
    if (!App.getToken()) { window.location.href = '/login.html'; return; }
    
    loadData();

    document.getElementById('addBtn').onclick = () => {
        document.getElementById('modalTitle').textContent = 'Schedule Appointment';
        document.getElementById('dbId').value = '';
        document.getElementById('form').reset();
        document.getElementById('modal').style.display = 'block';
    }

    document.getElementById('closeModal').onclick = () => {
        document.getElementById('modal').style.display = 'none';
    }

    document.getElementById('form').onsubmit = async (e) => {
        e.preventDefault();
        
        const data = {
            patient_id: document.getElementById('patientId').value,
            doctor_id: document.getElementById('doctorId').value,
            department: document.getElementById('department').value,
            appointment_date: document.getElementById('date').value,
            appointment_time: document.getElementById('time').value,
            reason: document.getElementById('reason').value,
            status: document.getElementById('status').value
        };

        const id = document.getElementById('dbId').value;
        const method = id ? 'PUT' : 'POST';
        const url = id ? `/appointments/${id}` : '/appointments';

        const response = await App.apiCall(url, method, data);
        if (response && response.success) {
            document.getElementById('modal').style.display = 'none';
            loadData();
        } else {
            alert('Error: ' + (response ? response.message : 'Unknown'));
        }
    };
});

async function loadData() {
    const response = await App.apiCall('/appointments');
    const tbody = document.getElementById('tableBody');
    tbody.innerHTML = '';
    
    if (response && response.success) {
        if (response.data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center">No appointments found.</td></tr>';
            return;
        }
        
        response.data.forEach(item => {
            let badgeClass = 'badge-scheduled';
            if(item.status === 'Completed') badgeClass = 'badge-completed';
            if(item.status === 'Cancelled') badgeClass = 'badge-cancelled';
            
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${item.appointment_date} ${item.appointment_time}</td>
                <td>${item.patient_name || item.patient_id}</td>
                <td>${item.doctor_name || item.doctor_id}</td>
                <td>${item.department}</td>
                <td><span class="badge ${badgeClass}">${item.status}</span></td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="editItem(${item.id})">Edit</button>
                    <button class="btn btn-danger btn-sm" onclick="deleteItem(${item.id})">Del</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }
}

async function editItem(id) {
    const response = await App.apiCall(`/appointments/${id}`);
    if (response && response.success) {
        const d = response.data;
        document.getElementById('modalTitle').textContent = 'Edit Appointment';
        document.getElementById('dbId').value = d.id;
        document.getElementById('patientId').value = d.patient_id;
        document.getElementById('doctorId').value = d.doctor_id;
        document.getElementById('department').value = d.department;
        document.getElementById('date').value = d.appointment_date;
        document.getElementById('time').value = d.appointment_time;
        document.getElementById('reason').value = d.reason || '';
        document.getElementById('status').value = d.status || 'Scheduled';
        
        document.getElementById('modal').style.display = 'block';
    }
}

async function deleteItem(id) {
    if (confirm('Delete this appointment?')) {
        await App.apiCall(`/appointments/${id}`, 'DELETE');
        loadData();
    }
}
