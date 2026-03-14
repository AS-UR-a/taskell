document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('name').value;
    const email = document.getElementById('email').value;

    try {
        const response = await fetch('http://127.0.0.1:5000/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email })
        });

        if (response.ok) {
            const user = await response.json();
            sessionStorage.setItem('user', JSON.stringify(user));
            window.location.href = 'dashboard.html';
        } else {
            const error = await response.json();
            alert('Ошибка: ' + error.error);
        }
    } catch (err) {
        alert('Не удалось подключиться к серверу. Убедитесь, что сервер запущен.');
    }
});