const user = JSON.parse(sessionStorage.getItem('user'));
if (!user) window.location.href = 'index.html';

async function loadChartData() {
    try {
        const response = await fetch(`http://127.0.0.1:5000/api/stats?user_id=${user.id}`);
        if (response.ok) {
            const stats = await response.json();
            const ctx = document.getElementById('weeklyChart').getContext('2d');
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: stats.weekly.map(d => d.date),
                    datasets: [{
                        label: 'Выполнено задач',
                        data: stats.weekly.map(d => d.count),
                        backgroundColor: 'rgba(0, 123, 255, 0.6)',
                        borderColor: 'rgba(0, 123, 255, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    scales: {
                        y: { beginAtZero: true, stepSize: 1 }
                    }
                }
            });
        }
    } catch (err) {
        console.error('Ошибка загрузки данных для графика:', err);
    }
}
loadChartData();