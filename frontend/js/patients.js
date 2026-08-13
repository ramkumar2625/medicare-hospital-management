document.addEventListener('DOMContentLoaded', () => {
    if (!App.getToken()) {
        window.location.href = '/login.html';
        return;
    }

    // Modal elements
    const modal = document.getElementById('patientModal');
    const addBtn = document.getElementById('addPatientBtn');
    const closeBtn = document.getElementById('closeModal');
    const form = document.getElementById('patientForm');
    const searchBtn = document.getElementById('searchBtn');
    const searchInput = document.getElementById('searchInput');

    // Load initial data
    loadPatients();

    // Event Listeners
    addBtn.onclick = () => {
        document.getElementById('modalTitle').textContent = 'Add New Patient';
        document.getElementById('patientDbId').value = '';
        form.reset();
        modal.style.display = 'block';
    }

    closeBtn.onclick = () => {
        modal.style.display = 'none';
    }

    window.onclick = (event) => {
        if (event.target == modal) {
            modal.style.display = 'none';
        }
    }

    searchBtn.onclick = () => {
        loadPatients(searchInput.value);
    }
    
    searchInput.addEventListener('keypress', function (e) {
        if (e.key === 'Enter') {
            loadPatients(searchInput.value);
        }
    });

    form.onsubmit = async (e) => {
        e.preventDefault();
        
        const patientData = {
            full_name: document.getElementById('fullName').value,
            dob: document.getElementById('dob').value,
            gender: document.getElementById('gender').value,
            blood_group: document.getElementById('bloodGroup').value,
            phone: document.getElementById('phone').value,
            email: document.getElementById('email').value,
            address: document.getElementById('address').value,
            emergency_contact: document.getElementById('emergencyContact').value,
            emergency_phone: document.getElementById('emergencyPhone').value,
            insurance_number: document.getElementById('insuranceNumber').value
        };

        const id = document.getElementById('patientDbId').value;
        const method = id ? 'PUT' : 'POST';
        const url = id ? `/patients/${id}` : '/patients';

        const response = await App.apiCall(url, method, patientData);

        if (response && response.success) {
            modal.style.display = 'none';
            loadPatients();
        } else {
            alert('Error saving patient: ' + (response ? response.message : 'Unknown error'));
        }
    };
});

async function loadPatients(search = '') {
    const query = search ? `?search=${encodeURIComponent(search)}` : '';
    const response = await App.apiCall(`/patients${query}`);
    
    const tbody = document.getElementById('patientsTableBody');
    tbody.innerHTML = '';
    
    if (response && response.success) {
        if (response.data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="text-center">No patients found.</td></tr>';
            return;
        }
        
        response.data.forEach(p => {
            const tr = document.createElement('tr');
            const date = new Date(p.registration_date).toLocaleDateString();
            
            tr.innerHTML = `
                <td>${p.patient_id}</td>
                <td><strong>${p.full_name}</strong></td>
                <td>${p.gender || '-'}</td>
                <td>${p.phone}</td>
                <td>${p.blood_group || '-'}</td>
                <td>${date}</td>
                <td class="action-btns">
                    <button class="btn btn-primary btn-sm" onclick="editPatient(${p.id})">Edit</button>
                    <button class="btn btn-danger btn-sm" onclick="deletePatient(${p.id})">Delete</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }
}

async function editPatient(id) {
    const response = await App.apiCall(`/patients/${id}`);
    if (response && response.success) {
        const p = response.data;
        document.getElementById('modalTitle').textContent = 'Edit Patient';
        document.getElementById('patientDbId').value = p.id;
        document.getElementById('fullName').value = p.full_name || '';
        document.getElementById('dob').value = p.dob || '';
        document.getElementById('gender').value = p.gender || 'Male';
        document.getElementById('bloodGroup').value = p.blood_group || '';
        document.getElementById('phone').value = p.phone || '';
        document.getElementById('email').value = p.email || '';
        document.getElementById('address').value = p.address || '';
        document.getElementById('emergencyContact').value = p.emergency_contact || '';
        document.getElementById('emergencyPhone').value = p.emergency_phone || '';
        document.getElementById('insuranceNumber').value = p.insurance_number || '';
        
        document.getElementById('patientModal').style.display = 'block';
    }
}

async function deletePatient(id) {
    if (confirm('Are you sure you want to delete this patient?')) {
        const response = await App.apiCall(`/patients/${id}`, 'DELETE');
        if (response && response.success) {
            loadPatients();
        } else {
            alert('Failed to delete patient.');
        }
    }
}
