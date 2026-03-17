const user = JSON.parse(sessionStorage.getItem('user'));
if (!user) {
    window.location.href = 'index.html';
}

let groups = [];
let currentGroup = null;
let currentGroupTasks = [];
let currentGroupMembers = [];

const elements = {
    groupsList: document.getElementById('groupsList'),
    createGroupBtn: document.getElementById('createGroupBtn'),
    createGroupModal: document.getElementById('createGroupModal'),
    closeCreateModal: document.getElementById('closeCreateModal'),
    createGroupForm: document.getElementById('createGroupForm'),
    
    groupTasksModal: document.getElementById('groupTasksModal'),
    closeGroupTasksModal: document.getElementById('closeGroupTasksModal'),
    backFromGroupTasks: document.getElementById('backFromGroupTasks'),
    groupNameHeader: document.getElementById('groupNameHeader'),
    groupOwnerName: document.getElementById('groupOwnerName'),
    membersList: document.getElementById('membersList'),
    addMemberContainer: document.getElementById('addMemberContainer'),
    newMemberEmail: document.getElementById('newMemberEmail'),
    addMemberBtn: document.getElementById('addMemberBtn'),
    addGroupTaskBtn: document.getElementById('addGroupTaskBtn'),
    groupTasksList: document.getElementById('groupTasksList'),
    
    groupTaskModal: document.getElementById('groupTaskModal'),
    closeGroupTaskModal: document.getElementById('closeGroupTaskModal'),
    groupTaskModalTitle: document.getElementById('groupTaskModalTitle'),
    groupTaskForm: document.getElementById('groupTaskForm'),
    groupTaskId: document.getElementById('groupTaskId'),
    currentGroupId: document.getElementById('currentGroupId'),
    groupTaskTitle: document.getElementById('groupTaskTitle'),
    groupTaskDescription: document.getElementById('groupTaskDescription'),
    groupTaskDeadline: document.getElementById('groupTaskDeadline'),
    groupTaskPriority: document.getElementById('groupTaskPriority'),
    groupTaskAssignedTo: document.getElementById('groupTaskAssignedTo')
};

function showModal(modal) {
    if (modal) modal.style.display = 'flex';
}

function hideModal(modal) {
    if (modal) modal.style.display = 'none';
}

if (elements.closeCreateModal) {
    elements.closeCreateModal.onclick = () => hideModal(elements.createGroupModal);
}

if (elements.closeGroupTasksModal) {
    elements.closeGroupTasksModal.onclick = () => hideModal(elements.groupTasksModal);
}

if (elements.closeGroupTaskModal) {
    elements.closeGroupTaskModal.onclick = () => hideModal(elements.groupTaskModal);
}

if (elements.backFromGroupTasks) {
    elements.backFromGroupTasks.onclick = () => hideModal(elements.groupTasksModal);
}

window.onclick = (e) => {
    if (e.target === elements.createGroupModal) hideModal(elements.createGroupModal);
    if (e.target === elements.groupTasksModal) hideModal(elements.groupTasksModal);
    if (e.target === elements.groupTaskModal) hideModal(elements.groupTaskModal);
};

if (elements.createGroupBtn) {
    elements.createGroupBtn.onclick = () => showModal(elements.createGroupModal);
}

async function loadGroups() {
    try {
        const response = await fetch(`http://127.0.0.1:5000/api/groups?user_id=${user.id}`);
        if (response.ok) {
            groups = await response.json();
            renderGroups();
        }
    } catch (err) {
        console.error('Ошибка загрузки групп:', err);
    }
}

function renderGroups() {
    if (!elements.groupsList) return;
    
    elements.groupsList.innerHTML = '';
    
    if (groups.length === 0) {
        elements.groupsList.innerHTML = '<div class="empty-state">У вас пока нет групп. Создайте первую!</div>';
        return;
    }

    groups.forEach(group => {
        const card = document.createElement('div');
        card.className = 'group-card';
        card.setAttribute('data-group-id', group.id);
        
        card.innerHTML = `
            <div class="group-info">
                <h3>${escapeHtml(group.name)}</h3>
                <span class="group-role-badge ${group.role === 'member' ? 'member' : ''}">
                    ${group.role === 'owner' ? 'Владелец' : 'Участник'}
                </span>
            </div>
            <div class="group-meta">
                <span>Создатель: ${escapeHtml(group.owner_name)}</span>
                <span>👥 ${group.members_count} участников</span>
            </div>
        `;
        
        card.addEventListener('click', () => openGroup(group.id));
        elements.groupsList.appendChild(card);
    });
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

async function openGroup(groupId) {
    currentGroup = groups.find(g => g.id === groupId);
    if (!currentGroup) return;

    await loadGroupMembers(groupId);
    await loadGroupTasks(groupId);
    
    displayGroupDetails();
    showModal(elements.groupTasksModal);
}

async function loadGroupMembers(groupId) {
    try {
        const response = await fetch(`http://127.0.0.1:5000/api/groups/${groupId}/members?user_id=${user.id}`);
        if (response.ok) {
            currentGroupMembers = await response.json();
            console.log('Загружены участники:', currentGroupMembers);
        } else {
            console.error('Ошибка загрузки участников, статус:', response.status);
            currentGroupMembers = [];
        }
    } catch (err) {
        console.error('Ошибка загрузки участников:', err);
        currentGroupMembers = [];
    }
}

async function loadGroupTasks(groupId) {
    try {
        const response = await fetch(`http://127.0.0.1:5000/api/groups/${groupId}/tasks?user_id=${user.id}`);
        if (response.ok) {
            currentGroupTasks = await response.json();
        } else {
            currentGroupTasks = [];
        }
    } catch (err) {
        console.error('Ошибка загрузки задач:', err);
        currentGroupTasks = [];
    }
}

function displayGroupDetails() {
    if (!currentGroup) return;
    
    if (elements.groupNameHeader) {
        elements.groupNameHeader.textContent = currentGroup.name;
    }
    
    if (elements.groupOwnerName) {
        elements.groupOwnerName.textContent = currentGroup.owner_name;
    }
    
    renderMembers();
    
    if (elements.addGroupTaskBtn) {
        elements.addGroupTaskBtn.style.display = currentGroup.role === 'owner' ? 'inline-block' : 'none';
    }
    
    if (elements.addMemberContainer) {
        elements.addMemberContainer.style.display = currentGroup.role === 'owner' ? 'flex' : 'none';
    }
    
    renderGroupTasks();
    fillAssigneesSelect();
}

function renderMembers() {
    if (!elements.membersList) return;
    
    elements.membersList.innerHTML = '';
    
    if (!currentGroupMembers || currentGroupMembers.length === 0) {
        elements.membersList.innerHTML = '<div class="empty-state">Нет участников</div>';
        return;
    }
    
    currentGroupMembers.forEach(member => {
        const chip = document.createElement('div');
        chip.className = 'member-chip';
        
        const isOwner = member.id === currentGroup.owner_id;
        
        chip.innerHTML = `
            <span>${escapeHtml(member.name)} (${escapeHtml(member.email)})</span>
            ${isOwner ? '<span class="owner-badge">Владелец</span>' : ''}
        `;
        
        elements.membersList.appendChild(chip);
    });
}

function renderGroupTasks() {
    if (!elements.groupTasksList) return;
    
    elements.groupTasksList.innerHTML = '';
    
    if (currentGroupTasks.length === 0) {
        elements.groupTasksList.innerHTML = '<div class="empty-state">В этой группе пока нет задач</div>';
        return;
    }

    currentGroupTasks.forEach(task => {
        const item = document.createElement('div');
        item.className = `task-item ${task.priority === 1 ? 'high' : task.priority === 2 ? 'medium' : 'low'}`;
        
        let assignedText = '→ Общая задача';
        if (task.assigned_to) {
            assignedText = `→ Назначено: ${task.assignee_name || 'пользователю'}`;
        }

        const canEdit = task.can_edit || currentGroup.role === 'owner';

        item.innerHTML = `
            <div class="task-info">
                <h4>${escapeHtml(task.title)}</h4>
                <div class="task-meta">
                    <span>${escapeHtml(task.category || 'Общая')}</span>
                    ${task.deadline ? `<span>до ${task.deadline}</span>` : ''}
                    <span>${assignedText}</span>
                    ${task.description ? `<br><small>${escapeHtml(task.description)}</small>` : ''}
                </div>
            </div>
            <div class="task-actions">
                <input type="checkbox" ${task.status ? 'checked' : ''} data-task-id="${task.id}">
                ${canEdit ? `
                    <button class="edit" data-task-id="${task.id}">✎</button>
                    <button class="delete" data-task-id="${task.id}">✖</button>
                ` : ''}
            </div>
        `;
        
        const checkbox = item.querySelector('input[type="checkbox"]');
        checkbox.addEventListener('change', (e) => {
            e.stopPropagation();
            updateTaskStatus(task.id, e.target.checked);
        });
        
        const editBtn = item.querySelector('.edit');
        if (editBtn) {
            editBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                openEditTaskModal(task);
            });
        }
        
        const deleteBtn = item.querySelector('.delete');
        if (deleteBtn) {
            deleteBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                deleteTask(task.id);
            });
        }
        
        elements.groupTasksList.appendChild(item);
    });
}

async function updateTaskStatus(taskId, status) {
    try {
        const response = await fetch(`http://127.0.0.1:5000/api/groups/${currentGroup.id}/tasks/${taskId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: user.id,
                status: status
            })
        });
        
        if (!response.ok) {
            console.error('Ошибка обновления статуса');
        }
    } catch (err) {
        console.error('Ошибка:', err);
    }
}

async function deleteTask(taskId) {
    if (!confirm('Удалить задачу?')) return;
    
    try {
        const response = await fetch(
            `http://127.0.0.1:5000/api/groups/${currentGroup.id}/tasks/${taskId}?user_id=${user.id}`,
            { method: 'DELETE' }
        );
        
        if (response.ok) {
            currentGroupTasks = currentGroupTasks.filter(t => t.id !== taskId);
            renderGroupTasks();
        }
    } catch (err) {
        console.error('Ошибка удаления:', err);
    }
}

if (elements.addGroupTaskBtn) {
    elements.addGroupTaskBtn.addEventListener('click', () => {
        openNewTaskModal();
    });
}

function openNewTaskModal() {
    if (elements.groupTaskModalTitle) {
        elements.groupTaskModalTitle.textContent = 'Новая задача в группе';
    }
    
    if (elements.groupTaskForm) {
        elements.groupTaskForm.reset();
    }
    
    if (elements.groupTaskId) {
        elements.groupTaskId.value = '';
    }
    
    if (elements.currentGroupId) {
        elements.currentGroupId.value = currentGroup.id;
    }
    
    fillAssigneesSelect();
    showModal(elements.groupTaskModal);
}

function openEditTaskModal(task) {
    if (elements.groupTaskModalTitle) {
        elements.groupTaskModalTitle.textContent = 'Редактировать задачу';
    }
    
    if (elements.groupTaskId) {
        elements.groupTaskId.value = task.id;
    }
    
    if (elements.currentGroupId) {
        elements.currentGroupId.value = currentGroup.id;
    }
    
    if (elements.groupTaskTitle) {
        elements.groupTaskTitle.value = task.title || '';
    }
    
    if (elements.groupTaskDescription) {
        elements.groupTaskDescription.value = task.description || '';
    }
    
    if (elements.groupTaskDeadline) {
        elements.groupTaskDeadline.value = task.deadline || '';
    }
    
    if (elements.groupTaskPriority) {
        elements.groupTaskPriority.value = task.priority || 2;
    }
    
    fillAssigneesSelect(task.assigned_to);
    showModal(elements.groupTaskModal);
}

function fillAssigneesSelect(selectedUserId = null) {
    if (!elements.groupTaskAssignedTo) return;
    
    elements.groupTaskAssignedTo.innerHTML = '<option value="">-- Общая задача --</option>';
    
    if (currentGroupMembers && currentGroupMembers.length > 0) {
        currentGroupMembers.forEach(member => {
            const option = document.createElement('option');
            option.value = member.id;
            option.textContent = `${member.name} (${member.email})`;
            if (selectedUserId && member.id === selectedUserId) {
                option.selected = true;
            }
            elements.groupTaskAssignedTo.appendChild(option);
        });
    }
}

if (elements.groupTaskForm) {
    elements.groupTaskForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const taskId = elements.groupTaskId.value;
        const groupId = elements.currentGroupId.value;
        
        const taskData = {
            title: elements.groupTaskTitle.value,
            description: elements.groupTaskDescription.value,
            deadline: elements.groupTaskDeadline.value,
            priority: parseInt(elements.groupTaskPriority.value),
            category: 'Общая',
            user_id: user.id
        };
        
        const assignedTo = elements.groupTaskAssignedTo.value;
        if (assignedTo) {
            taskData.assigned_to = parseInt(assignedTo);
        }
        
        const url = taskId
            ? `http://127.0.0.1:5000/api/groups/${groupId}/tasks/${taskId}`
            : `http://127.0.0.1:5000/api/groups/${groupId}/tasks`;
        
        const method = taskId ? 'PUT' : 'POST';
        
        try {
            const response = await fetch(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(taskData)
            });
            
            if (response.ok) {
                hideModal(elements.groupTaskModal);
                await loadGroupTasks(groupId);
                renderGroupTasks();
            } else {
                const error = await response.json();
                alert('Ошибка: ' + (error.error || 'Не удалось сохранить задачу'));
            }
        } catch (err) {
            console.error('Ошибка сохранения задачи:', err);
            alert('Ошибка сети');
        }
    });
}

if (elements.createGroupForm) {
    elements.createGroupForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const name = document.getElementById('groupName').value;
        const emailsStr = document.getElementById('memberEmails').value;
        const members = emailsStr
            .split(',')
            .map(e => e.trim())
            .filter(e => e.length > 0 && e.includes('@'));
        
        try {
            const response = await fetch('http://127.0.0.1:5000/api/groups', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: name,
                    owner_id: user.id,
                    members: members
                })
            });
            
            if (response.ok) {
                hideModal(elements.createGroupModal);
                elements.createGroupForm.reset();
                await loadGroups();
            } else {
                const error = await response.json();
                alert('Ошибка: ' + (error.error || 'Не удалось создать группу'));
            }
        } catch (err) {
            console.error('Ошибка создания группы:', err);
            alert('Ошибка сети');
        }
    });
}

if (elements.addMemberBtn) {
    elements.addMemberBtn.addEventListener('click', async () => {
        const email = elements.newMemberEmail.value.trim();
        if (!email) {
            alert('Введите email');
            return;
        }
        
        try {
            const response = await fetch(`http://127.0.0.1:5000/api/groups/${currentGroup.id}/members`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    email: email,
                    user_id: user.id
                })
            });
            
            if (response.ok) {
                elements.newMemberEmail.value = '';
                await loadGroupMembers(currentGroup.id);
                renderMembers();
                fillAssigneesSelect();
                alert('Участник успешно добавлен');
            } else {
                const error = await response.json();
                alert('Ошибка: ' + (error.error || 'Не удалось добавить участника'));
            }
        } catch (err) {
            console.error('Ошибка добавления участника:', err);
            alert('Ошибка сети');
        }
    });
}

loadGroups();