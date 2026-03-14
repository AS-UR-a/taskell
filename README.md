# Taskell

**Version:** 0.0.1  
**Author:** Sura  
**License:** MIT

---

## English

### About

Taskell is a minimalist, local-first task management application designed to help you organize your personal, work, or study tasks. It runs entirely on your computer without requiring an internet connection. The interface features a clean, glass‑morphism design inspired by Apple’s aesthetics.

### Features

- **Local & Private:** All data is stored in a local SQLite database – no cloud, no tracking.
- **Beautiful UI:** Translucent panels, blur effects, and smooth animations in true Apple style.
- **Task Management:** Create, edit, delete, and mark tasks as complete.
- **Priorities & Categories:** Set priority (High/Medium/Low) and assign categories (Work/Personal/Study).
- **Smart Sorting:** Tasks are automatically sorted by deadline and priority.
- **Profile & Stats:** Your personal profile shows a generated avatar, total tasks, today’s completions, and your current streak.
- **Charts:** A weekly bar chart visualizes your completed tasks over the last 7 days.

### Tech Stack

- **Backend:** Python + Flask (lightweight web framework)
- **Database:** SQLite (via SQLAlchemy)
- **Frontend:** HTML, CSS, Vanilla JavaScript
- **Desktop Wrapper:** Pywebview (creates a native window using your system’s web engine)
- **Packaging:** PyInstaller (generates a single executable file)

### Installation & Usage

#### For End Users (no Python required)

1. Go to the [Releases](https://github.com/AS-UR-a/taskell/releases) page.
2. Download the latest version for your operating system:
   - `Taskell.exe` for Windows
   - `Taskell` for Linux
   - `Taskell.app` for macOS
3. Run the downloaded file. A window will open.
4. Enter your name and email (used only for local identification) and click **Login**.
5. Start managing your tasks!

> **Note for Linux users:** If the application fails to start, you may need to install the following system libraries (they are usually preinstalled, but some minimal installations might lack them):
> ```bash
> # For GTK backend (default)
> sudo apt install webkit2gtk python3-gi  # Debian/Ubuntu
> sudo pacman -S webkit2gtk gobject-introspection python-gobject  # Arch
> sudo dnf install webkit2gtk3 python3-gobject  # Fedora
> ```
> Alternatively, you can switch to the Qt backend by installing PyQt5 and PyQtWebEngine (they are bundled with the executable, so this step is only needed if you build from source).

#### For Developers (run from source)

1. Clone the repository:
   ```bash
   git clone https://github.com/AS-UR-a/taskell.git
   cd taskell
   ```

2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate      # Linux/macOS
   venv\Scripts\activate         # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the Flask development server (optional, to test web version):
   ```bash
   cd backend
   python app.py
   ```
   Then open http://127.0.0.1:5000 in your browser.

5. To run the desktop app:
   ```bash
   python main.py
   ```

### Building a Standalone Executable

We use PyInstaller to package the app into a single file.

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```

2. **Important:** PyInstaller does not automatically detect imports inside `backend/`. To fix this, you must either:
   - Use a `.spec` file with `pathex` and `hiddenimports`, or
   - Add a small path fix in the code (see below).

#### Option A: Using a spec file (recommended)

Create a spec file with the following content (adjust the `--add-data` separator for your OS):

```bash
# Linux / macOS
pyi-makespec --onefile --windowed \
  --add-data "frontend:frontend" \
  --add-data "backend:backend" \
  --name Taskell main.py
```

Edit the generated `Taskell.spec` and modify the `Analysis` section:

```python
a = Analysis(
    ['main.py'],
    pathex=['.', 'backend'],          # 👈 add backend to search path
    binaries=[],
    datas=[('frontend', 'frontend'), ('backend', 'backend')],
    hiddenimports=['models'],          # 👈 explicitly include the models module
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
```

Then build with:

```bash
pyinstaller Taskell.spec
```

#### Option B: Quick fix in code (alternative)

Add the following lines at the very beginning of `backend/app.py` (before importing `models`):

```python
import sys
import os

if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
    backend_path = os.path.join(base_path, 'backend')
else:
    backend_path = os.path.dirname(__file__)

if backend_path not in sys.path:
    sys.path.insert(0, backend_path)
```

Then run the simple PyInstaller command:

```bash
# Linux / macOS
pyinstaller --onefile --windowed \
  --add-data "frontend:frontend" \
  --add-data "backend:backend" \
  --name Taskell main.py

# Windows (note the semicolons)
pyinstaller --onefile --windowed \
  --add-data "frontend;frontend" \
  --add-data "backend;backend" \
  --name Taskell main.py
```

#### Additional flags for Qt backend (if you encounter GTK issues)

If you prefer to use Qt (which bundles its own libraries and avoids system dependencies), install PyQt5 and PyQtWebEngine **before** building:

```bash
pip install PyQt5 PyQtWebEngine
```

Then add the following hidden imports to your build command or spec file:

```
--hidden-import PyQt5 --hidden-import PyQt5.QtWebEngineWidgets
```

### Offline Usage

- The application works completely offline once the executable is downloaded.
- If you run from source, replace the CDN link for Chart.js in `frontend/charts.html` with a local copy of `chart.js` (download it from [chartjs.org](https://www.chartjs.org/) and place it in `frontend/js/`) to avoid any internet dependency.

### Contributing

Contributions are welcome! Feel free to open issues or submit pull requests. Please follow the existing code style and ensure that your changes do not break the application.

### License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## Русский

### О проекте

Taskell — это минималистичное приложение для управления задачами, которое работает полностью локально, без доступа в интернет. Интерфейс выполнен в «стеклянном» стиле, вдохновлённом дизайном Apple.

### Возможности

- **Локально и конфиденциально:** все данные хранятся в SQLite‑базе на вашем компьютере.
- **Красивый интерфейс:** полупрозрачные панели, размытие фона, плавные анимации.
- **Управление задачами:** создание, редактирование, удаление, отметка о выполнении.
- **Приоритеты и категории:** высокий/средний/низкий приоритет, категории Работа/Личное/Учеба.
- **Умная сортировка:** задачи автоматически упорядочиваются по срокам и приоритету.
- **Профиль и статистика:** аватарка (генерируется из имени), общее количество задач, выполнено сегодня, текущая серия дней.
- **Графики:** столбчатая диаграмма выполненных задач за последние 7 дней.

### Технологии

- **Бэкенд:** Python + Flask
- **База данных:** SQLite (SQLAlchemy)
- **Фронтенд:** HTML, CSS, чистый JavaScript
- **Десктопная обёртка:** Pywebview (использует системный WebView)
- **Упаковка:** PyInstaller (создаёт один исполняемый файл)

### Установка и запуск

#### Для пользователей (без Python)

1. Перейдите на страницу [Releases](https://github.com/AS-UR-a/taskell/releases).
2. Скачайте последнюю версию для вашей ОС:
   - `Taskell.exe` для Windows
   - `Taskell` для Linux
   - `Taskell.app` для macOS
3. Запустите скачанный файл. Откроется окно приложения.
4. Введите имя и email (нужны только для локальной идентификации) и нажмите **Войти**.
5. Начинайте добавлять задачи!

> **Примечание для пользователей Linux:** Если приложение не запускается, возможно, не хватает системных библиотек. Установите их:
> ```bash
> # Для бэкенда GTK (по умолчанию)
> sudo apt install webkit2gtk python3-gi  # Debian/Ubuntu
> sudo pacman -S webkit2gtk gobject-introspection python-gobject  # Arch
> sudo dnf install webkit2gtk3 python3-gobject  # Fedora
> ```
> Либо переключитесь на Qt, установив PyQt5 и PyQtWebEngine (это нужно только при сборке из исходников, в готовом бинарнике всё уже включено).

#### Для разработчиков (запуск из исходников)

1. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/AS-UR-a/taskell.git
   cd taskell
   ```

2. Создайте и активируйте виртуальное окружение:
   ```bash
   python -m venv venv
   source venv/bin/activate      # Linux/macOS
   venv\Scripts\activate         # Windows
   ```

3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

4. Запустите Flask‑сервер (для проверки веб‑версии):
   ```bash
   cd backend
   python app.py
   ```
   Затем откройте в браузере http://127.0.0.1:5000.

5. Для запуска десктопного приложения:
   ```bash
   python main.py
   ```

### Сборка исполняемого файла

Мы используем PyInstaller, чтобы упаковать приложение в один файл.

1. Установите PyInstaller:
   ```bash
   pip install pyinstaller
   ```

2. **Важно:** PyInstaller не видит автоматически модули внутри папки `backend`. Необходимо либо использовать spec-файл с настройками путей, либо добавить небольшой фикс в код.

#### Вариант A: Использование spec-файла (рекомендуется)

Создайте spec-файл с правильными параметрами:

```bash
# Linux / macOS
pyi-makespec --onefile --windowed \
  --add-data "frontend:frontend" \
  --add-data "backend:backend" \
  --name Taskell main.py
```

Отредактируйте полученный `Taskell.spec`, добавив в секцию `Analysis`:

```python
a = Analysis(
    ['main.py'],
    pathex=['.', 'backend'],          # 👈 добавляем backend в путь поиска
    binaries=[],
    datas=[('frontend', 'frontend'), ('backend', 'backend')],
    hiddenimports=['models'],          # 👈 явно указываем модуль models
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
```

Затем соберите:

```bash
pyinstaller Taskell.spec
```

#### Вариант B: Быстрый фикс в коде

В самое начало файла `backend/app.py` добавьте:

```python
import sys
import os

if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
    backend_path = os.path.join(base_path, 'backend')
else:
    backend_path = os.path.dirname(__file__)

if backend_path not in sys.path:
    sys.path.insert(0, backend_path)
```

После этого можно использовать простую команду:

```bash
# Linux / macOS
pyinstaller --onefile --windowed \
  --add-data "frontend:frontend" \
  --add-data "backend:backend" \
  --name Taskell main.py

# Windows (обратите внимание на точки с запятой)
pyinstaller --onefile --windowed \
  --add-data "frontend;frontend" \
  --add-data "backend;backend" \
  --name Taskell main.py
```

#### Дополнительные флаги для Qt (если нужны)

Если вы хотите использовать Qt вместо GTK (чтобы избежать системных зависимостей), установите PyQt5 и PyQtWebEngine **до** сборки:

```bash
pip install PyQt5 PyQtWebEngine
```

И добавьте в команду сборки:

```
--hidden-import PyQt5 --hidden-import PyQt5.QtWebEngineWidgets
```

### Работа без интернета

- Приложение работает полностью офлайн после скачивания исполняемого файла.
- Если вы запускаете из исходников, замените ссылку на CDN для Chart.js в `frontend/charts.html` на локальный файл `chart.js` (скачайте его с [chartjs.org](https://www.chartjs.org/) и положите в `frontend/js/`), чтобы избежать зависимости от интернета.

### Участие в разработке
### Лицензия
---

*Made with ❤️ for those who love clean design and local software.*