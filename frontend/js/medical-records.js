document.addEventListener('DOMContentLoaded', () => {
    if (!App.getToken()) { window.location.href = '/login.html'; return; }
    
    loadData();

    document.getElementById('addBtn').onclick = () => {
        document.getElementById('modalTitle').textContent = 'Add Record';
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
            patient_id: document.getElementById('field1').value,
            details: document.getElementById('field2').value
        };

        const id = document.getElementById('dbId').value;
        const method = id ? 'PUT' : 'POST';
        const url = id ? `/medical-records/${{id}}` : '/medical-records';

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
    const response = await App.apiCall('/medical-records');
    const tbody = document.getElementById('tableBody');
    tbody.innerHTML = '';
    
    if (response && response.success) {
        if (response.data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="3" class="text-center">No records found.</td></tr>';
            return;
        }
        
        response.data.forEach(item => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${{item.id}}</td>
                <td>Data for record #${{item.id}}</td>
                <td>
                    <button class="btn btn-danger btn-sm" onclick="deleteItem(${{item.id}})">Del</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }
}

async function deleteItem(id) {
    if (confirm('Delete this record?')) {
        await App.apiCall(`/medical-records/${{id}}`, 'DELETE');
        loadData();
    }
}