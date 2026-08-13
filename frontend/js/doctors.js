document.addEventListener('DOMContentLoaded', () => {
    if (!App.getToken()) {
        window.location.href = '/login.html';
        return;
    }

    const modal = document.getElementById('doctorModal');
    const addBtn = document.getElementById('addDoctorBtn');
    const closeBtn = document.getElementById('closeModal');
    const form = document.getElementById('doctorForm');
    const searchBtn = document.getElementById('searchBtn');
    const searchInput = document.getElementById('searchInput');

    loadDoctors();

    addBtn.onclick = () => {
        document.getElementById('modalTitle').textContent = 'Add New Doctor';
        document.getElementById('doctorDbId').value = '';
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
        loadDoctors(searchInput.value);
    }
    
    searchInput.addEventListener('keypress', function (e) {
        if (e.key === 'Enter') {
            loadDoctors(searchInput.value);
        }
    });

    form.onsubmit = async (e) => {
        e.preventDefault();
        
        const data = {
            name: document.getElementById('name').value,
            department: document.getElementById('department').value,
            specialization: document.getElementById('specialization').value,
            qualification: document.getElementById('qualification').value,
            phone: document.getElementById('phone').value,
            email: document.getElementById('email').value,
            experience: document.getElementById('experience').value,
            consultation_fee: document.getElementById('consultationFee').value,
            availability: document.getElementById('availability').value
        };

        const id = document.getElementById('doctorDbId').value;
        const method = id ? 'PUT' : 'POST';
        const url = id ? `/doctors/${id}` : '/doctors';

        const response = await App.apiCall(url, method, data);

        if (response && response.success) {
            modal.style.display = 'none';
            loadDoctors();
        } else {
            alert('Error saving doctor: ' + (response ? response.message : 'Unknown error'));
        }
    };
});

async function loadDoctors(search = '') {
    const query = search ? `?search=${encodeURIComponent(search)}` : '';
    const response = await App.apiCall(`/doctors${query}`);
    
    const tbody = document.getElementById('doctorsTableBody');
    tbody.innerHTML = '';
    
    if (response && response.success) {
        if (response.data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="text-center">No doctors found.</td></tr>';
            return;
        }
        
        response.data.forEach(d => {
            const tr = document.createElement('tr');
            
            let availBadge = 'badge-success';
            if (d.availability !== 'Available') availBadge = 'badge-warning';
            
            tr.innerHTML = `
                <td>${d.doctor_id}</td>
                <td><strong>${d.name}</strong></td>
                <td>${d.department}</td>
                <td>${d.specialization || '-'}</td>
                <td>${d.phone}</td>
                <td><span class="badge ${availBadge}">${d.availability}</span></td>
                <td class="action-btns">
                    <button class="btn btn-primary btn-sm" onclick="editDoctor(${d.id})">Edit</button>
                    <button class="btn btn-danger btn-sm" onclick="deleteDoctor(${d.id})">Delete</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }
}

async function editDoctor(id) {
    const response = await App.apiCall(`/doctors/${id}`);
    if (response && response.success) {
        const d = response.data;
        document.getElementById('modalTitle').textContent = 'Edit Doctor';
        document.getElementById('doctorDbId').value = d.id;
        document.getElementById('name').value = d.name || '';
        document.getElementById('department').value = d.department || 'General Medicine';
        document.getElementById('specialization').value = d.specialization || '';
        document.getElementById('qualification').value = d.qualification || '';
        document.getElementById('phone').value = d.phone || '';
        document.getElementById('email').value = d.email || '';
        document.getElementById('experience').value = d.experience || '';
        document.getElementById('consultationFee').value = d.consultation_fee || '';
        document.getElementById('availability').value = d.availability || 'Available';
        
        document.getElementById('doctorModal').style.display = 'block';
    }
}

async function deleteDoctor(id) {
    if (confirm('Are you sure you want to delete this doctor?')) {
        const response = await App.apiCall(`/doctors/${id}`, 'DELETE');
        if (response && response.success) {
            loadDoctors();
        } else {
            alert('Failed to delete doctor.');
        }
    }
}
