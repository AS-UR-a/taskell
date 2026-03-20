const user = JSON.parse(sessionStorage.getItem('user'));
if (!user) window.location.href = 'index.html';

const methodSelect = document.getElementById('methodSelect');
const refreshBtn = document.getElementById('refreshMethod');
const resultDiv = document.getElementById('methodResult');
const rule135DayControl = document.getElementById('rule135DayControl');
const rule135DayInput = document.getElementById('rule135Day');
const applyRule135Day = document.getElementById('applyRule135Day');

let currentMethod = 'eisenhower';
let currentRule135Day = null;

const today = new Date().toISOString().slice(0,10);
rule135DayInput.value = today;
currentRule135Day = today;

methodSelect.addEventListener('change', () => {
    currentMethod = methodSelect.value;
    if (currentMethod === 'rule135') {
        rule135DayControl.style.display = 'flex';
    } else {
        rule135DayControl.style.display = 'none';
    }
    loadMethodData();
});

refreshBtn.addEventListener('click', () => {
    loadMethodData();
});

applyRule135Day.addEventListener('click', () => {
    currentRule135Day = rule135DayInput.value;
    if (currentMethod === 'rule135') {
        loadMethodData();
    }
});

async function loadMethodData() {
    if (!user || !user.id) return;
    resultDiv.innerHTML = '<p>Загрузка...</p>';

    let url = '';
    switch (currentMethod) {
        case 'eisenhower':
            url = `http://127.0.0.1:5000/api/tasks/eisenhower?user_id=${user.id}`;
            break;
        case 'pareto':
            url = `http://127.0.0.1:5000/api/tasks/pareto?user_id=${user.id}`;
            break;
        case 'smart':
            url = `http://127.0.0.1:5000/api/tasks/smart?user_id=${user.id}`;
            break;
        case 'rule135':
            url = `http://127.0.0.1:5000/api/tasks/rule135?user_id=${user.id}&day=${currentRule135Day}`;
            break;
    }

    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error('Ошибка загрузки');
        const data = await response.json();

        switch (currentMethod) {
            case 'eisenhower':
                renderEisenhower(data);
                break;
            case 'pareto':
                renderPareto(data);
                break;
            case 'smart':
                renderSmart(data);
                break;
            case 'rule135':
                renderRule135(data);
                break;
        }
    } catch (err) {
        console.error(err);
        resultDiv.innerHTML = '<p>Ошибка загрузки данных</p>';
    }
}

function renderEisenhower(matrix) {
    const quadrants = [
        { key: 'important_urgent', title: '🔥 Важно и срочно', color: '#ffcccc' },
        { key: 'important_not_urgent', title: '📌 Важно, не срочно', color: '#ccffcc' },
        { key: 'not_important_urgent', title: '⚡ Не важно, срочно', color: '#ffffcc' },
        { key: 'not_important_not_urgent', title: '🗑️ Не важно, не срочно', color: '#e0e0e0' }
    ];
    let html = '<div class="matrix-grid">';
    for (let q of quadrants) {
        const tasks = matrix[q.key];
        html += `<div class="matrix-cell" style="background: ${q.color}">
                    <h3>${q.title}</h3>`;
        if (tasks.length === 0) {
            html += '<p><em>Нет задач</em></p>';
        } else {
            html += '<ul class="task-list-simple">';
            tasks.forEach(t => {
                const priorityClass = t.priority === 1 ? 'priority-high' : (t.priority === 2 ? 'priority-medium' : 'priority-low');
                html += `<li class="${priorityClass}">
                            <strong>${escapeHtml(t.title)}</strong><br>
                            <small>Дедлайн: ${t.deadline || 'нет'} | Приоритет: ${getPriorityName(t.priority)}</small>
                         </li>`;
            });
            html += '</ul>';
        }
        html += '</div>';
    }
    html += '</div>';
    resultDiv.innerHTML = html;
}

function renderPareto(tasks) {
    if (tasks.length === 0) {
        resultDiv.innerHTML = '<p>Нет задач для отображения</p>';
        return;
    }
    let html = '<h2>20% самых важных задач (80/20)</h2>';
    html += '<ul class="task-list-simple">';
    tasks.forEach(t => {
        const priorityClass = t.priority === 1 ? 'priority-high' : (t.priority === 2 ? 'priority-medium' : 'priority-low');
        html += `<li class="${priorityClass}">
                    <strong>${escapeHtml(t.title)}</strong><br>
                    <small>Дедлайн: ${t.deadline || 'нет'} | Приоритет: ${getPriorityName(t.priority)}</small>
                 </li>`;
    });
    html += '</ul>';
    resultDiv.innerHTML = html;
}

function renderRule135(data) {
    let html = '<h2>Правило 1-3-5</h2>';
    html += `<p><strong>Дата:</strong> ${currentRule135Day}</p>`;

    html += '<div class="rule135-section"><h3>🌟 1 главная задача</h3>';
    if (data.big.length === 0) html += '<p>Нет задач</p>';
    else {
        html += '<ul class="task-list-simple">';
        data.big.forEach(t => {
            html += `<li><strong>${escapeHtml(t.title)}</strong><br><small>Приоритет: ${getPriorityName(t.priority)}</small></li>`;
        });
        html += '</ul>';
    }
    html += '</div>';

    html += '<div class="rule135-section"><h3>📌 3 средние задачи</h3>';
    if (data.medium.length === 0) html += '<p>Нет задач</p>';
    else {
        html += '<ul class="task-list-simple">';
        data.medium.forEach(t => {
            html += `<li><strong>${escapeHtml(t.title)}</strong><br><small>Приоритет: ${getPriorityName(t.priority)}</small></li>`;
        });
        html += '</ul>';
    }
    html += '</div>';

    html += '<div class="rule135-section"><h3>📝 5 мелких задач</h3>';
    if (data.small.length === 0) html += '<p>Нет задач</p>';
    else {
        html += '<ul class="task-list-simple">';
        data.small.forEach(t => {
            html += `<li><strong>${escapeHtml(t.title)}</strong><br><small>Приоритет: ${getPriorityName(t.priority)}</small></li>`;
        });
        html += '</ul>';
    }
    html += '</div>';

    resultDiv.innerHTML = html;
}

function getPriorityName(priority) {
    switch(priority) {
        case 1: return 'Высокий';
        case 2: return 'Средний';
        case 3: return 'Низкий';
        default: return 'Средний';
    }
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>]/g, function(m) {
        if (m === '&') return '&amp;';
        if (m === '<') return '&lt;';
        if (m === '>') return '&gt;';
        return m;
    });
}

loadMethodData();