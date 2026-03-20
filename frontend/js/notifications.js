const user = JSON.parse(sessionStorage.getItem('user'));
if (user && user.id) {
    if (Notification.permission !== 'granted' && Notification.permission !== 'denied') {
        Notification.requestPermission();
    }

    async function checkNotifications() {
        try {
            const response = await fetch(`http://127.0.0.1:5000/api/notifications?user_id=${user.id}`);
            if (!response.ok) return;
            const tasks = await response.json();
            tasks.forEach(task => {
                if (Notification.permission === 'granted') {
                    const urgencyText = task.urgency === 'сегодня' ? 'сегодня' : 'завтра';
                    new Notification(`⚠️ Дедлайн ${urgencyText}`, {
                        body: `${task.title} — выполните до ${task.deadline}`,
                        icon: '/favicon.ico'
                    });
                }
            });
        } catch (err) {
            console.error('Ошибка проверки уведомлений:', err);
        }
    }

    checkNotifications();
    setInterval(checkNotifications, 300000);
}