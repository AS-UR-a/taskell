const user = JSON.parse(sessionStorage.getItem('user'));
if (!user) {
    window.location.href = 'index.html';
}

let tasks = [];
const modal = document.getElementById('taskModal');
const addBtn = document.getElementById('addTaskBtn');
const closeBtn = document.querySelector('.close');
const taskForm = document.getElementById('taskForm');
const modalTitle = document.getElementById('modalTitle');
const taskIdField = document.getElementById('taskId');
const categoryFilter = document.getElementById('categoryFilter');
const exportBtn = document.getElementById('exportBtn'); // кнопка экспорта

addBtn.onclick = () => {
    modalTitle.textContent = 'Новая задача';
    taskForm.reset();
    taskIdField.value = '';
    modal.style.display = 'flex';
};

closeBtn.onclick = () => modal.style.display = 'none';
window.onclick = (e) => {
    if (e.target === modal) modal.style.display = 'none';
};

async function loadTasks() {
    try {
        const response = await fetch(`http://127.0.0.1:5000/api/tasks?user_id=${user.id}`);
        if (response.ok) {
            tasks = await response.json();
            renderTasks();
        }
    } catch (err) {
        console.error('Ошибка загрузки задач:', err);
    }
}

function renderTasks() {
    const list = document.getElementById('taskList');
    list.innerHTML = '';

    const filterValue = categoryFilter.value;
    let filtered = tasks;
    if (filterValue !== 'all') {
        filtered = tasks.filter(t => t.category === filterValue);
    }

    filtered.sort((a, b) => {
        if (a.status !== b.status) return a.status ? 1 : -1;
        if (a.deadline && b.deadline) return new Date(a.deadline) - new Date(b.deadline);
        if (a.deadline) return -1;
        if (b.deadline) return 1;
        return a.priority - b.priority;
    });

    filtered.forEach(task => {
        const item = document.createElement('div');
        item.className = `task-item ${task.priority === 1 ? 'high' : task.priority === 2 ? 'medium' : 'low'}`;
        item.innerHTML = `
            <div class="task-info">
                <h4>${escapeHtml(task.title)}</h4>
                <div class="task-meta">
                    ${task.category} | ${task.deadline ? 'до ' + task.deadline : 'без срока'}
                    ${task.description ? '<br><small>' + escapeHtml(task.description) + '</small>' : ''}
                </div>
            </div>
            <div class="task-actions">
                <input type="checkbox" ${task.status ? 'checked' : ''} data-id="${task.id}">
                <button class="edit" data-id="${task.id}">✎</button>
                <button class="delete" data-id="${task.id}">✖</button>
            </div>
        `;
        list.appendChild(item);
    });

    document.querySelectorAll('.task-actions input[type=checkbox]').forEach(chk => {
        chk.addEventListener('change', async (e) => {
            const id = e.target.dataset.id;
            const task = tasks.find(t => t.id == id);
            task.status = e.target.checked;
            try {
                await fetch(`http://127.0.0.1:5000/api/tasks/${id}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ status: task.status })
                });
            } catch (err) {
                console.error('Ошибка обновления статуса:', err);
            }
        });
    });

    document.querySelectorAll('.edit').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const id = e.target.dataset.id;
            const task = tasks.find(t => t.id == id);
            taskIdField.value = task.id;
            document.getElementById('taskTitle').value = task.title;
            document.getElementById('taskDescription').value = task.description || '';
            document.getElementById('taskDeadline').value = task.deadline || '';
            document.getElementById('taskPriority').value = task.priority;
            document.getElementById('taskCategory').value = task.category;
            modalTitle.textContent = 'Редактировать задачу';
            modal.style.display = 'flex';
        });
    });

    document.querySelectorAll('.delete').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            if (confirm('Удалить задачу?')) {
                const id = e.target.dataset.id;
                try {
                    await fetch(`http://127.0.0.1:5000/api/tasks/${id}`, { method: 'DELETE' });
                    tasks = tasks.filter(t => t.id != id);
                    renderTasks();
                } catch (err) {
                    console.error('Ошибка удаления:', err);
                }
            }
        });
    });
}

taskForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const taskData = {
        title: document.getElementById('taskTitle').value,
        description: document.getElementById('taskDescription').value,
        deadline: document.getElementById('taskDeadline').value,
        priority: parseInt(document.getElementById('taskPriority').value),
        category: document.getElementById('taskCategory').value,
        user_id: user.id
    };

    const id = taskIdField.value;
    let url = 'http://127.0.0.1:5000/api/tasks';
    let method = 'POST';
    if (id) {
        url += `/${id}`;
        method = 'PUT';
        delete taskData.user_id;
    }

    try {
        const response = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(taskData)
        });
        if (response.ok) {
            modal.style.display = 'none';
            loadTasks();
        }
    } catch (err) {
        console.error('Ошибка сохранения задачи:', err);
    }
});

// Обработчик экспорта
if (exportBtn) {
    exportBtn.addEventListener('click', async () => {
        try {
            const response = await fetch(`http://127.0.0.1:5000/api/export?user_id=${user.id}`);
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'tasks_export.csv';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
            } else {
                alert('Ошибка экспорта');
            }
        } catch (err) {
            console.error('Export error:', err);
            alert('Не удалось выполнить экспорт');
        }
    });
}

categoryFilter.addEventListener('change', renderTasks);

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>]/g, function(m) {
        if (m === '&') return '&amp;';
        if (m === '<') return '&lt;';
        if (m === '>') return '&gt;';
        return m;
    });
}

loadTasks();