const user = JSON.parse(sessionStorage.getItem('user'));
if (!user) window.location.href = 'index.html';

document.getElementById('profileName').textContent = user.name;
document.getElementById('profileEmail').textContent = user.email;

function stringToColor(str) {
    let hash = 0;
    for (let i = 0; i < str.length; i++) {
        hash = str.charCodeAt(i) + ((hash << 5) - hash);
    }
    const color = (hash & 0x00FFFFFF).toString(16).toUpperCase();
    return '#' + '000000'.substring(0, 6 - color.length) + color;
}

const avatar = document.getElementById('avatar');
avatar.style.backgroundColor = stringToColor(user.name);
avatar.textContent = user.name.charAt(0).toUpperCase();

async function loadStats() {
    try {
        const response = await fetch(`http://127.0.0.1:5000/api/stats?user_id=${user.id}`);
        if (response.ok) {
            const stats = await response.json();
            document.getElementById('totalTasks').textContent = stats.total_tasks;
            document.getElementById('completedToday').textContent = stats.completed_today;
            document.getElementById('streak').textContent = stats.streak;
        }
    } catch (err) {
        console.error('Ошибка загрузки статистики:', err);
    }
}
loadStats();