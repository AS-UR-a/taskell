# Taskell — Your Task Management Tool

<div align="center">

![Taskell Logo](assets/icon.png)

**Taskell** — a desktop task management app that combines proven productivity methods.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Electron](https://img.shields.io/badge/Electron-28.0.0-blue)](https://electronjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](https://github.com/yourusername/taskell)

</div>

## Table of Contents

- [Features](#-features)
- [Technologies](#-technologies)
- [Installation & Setup](#-installation--setup)
  - [Windows](#windows)
  - [macOS](#macos)
  - [Linux](#linux)
- [Development](#-development)
- [API Documentation](#-api-documentation)
- [Building the App](#-building-the-app)
- [Features in Development](#-features-in-development)
- [Contributing](#-contributing)
- [License](#-license)

## Features

- **Full Task Management**  
  Create, edit, delete, and complete tasks with optional description, due date/time, priority, and category.

- **Eisenhower Matrix**  
  Automatically sort tasks into four quadrants: "Urgent & Important", "Not Urgent but Important", "Urgent but Not Important", "Not Urgent & Not Important".

- **1‑3‑5 Method**  
  Structure your day: one big task, three medium tasks, and five small tasks.

- **Calendar & Dates**  
  Visual task overview on a calendar; pick any date to see associated tasks.

- **Statistics & Streaks**  
  Track daily progress, current streak of completed days, and your longest record.

- **Dark / Light Theme**  
  Interface adapts to your preference.

- **AI Assistant (in development)**  
  Smart suggestions for planning, prioritisation, and boosting productivity.

- **Export / Import Data**  
  Save all your tasks to a JSON file and restore them when needed.

- **Local Storage**  
  No cloud servers — your data is stored exclusively on your computer in SQLite.

## Technologies

| Component       | Technologies                                                              |
|----------------|---------------------------------------------------------------------------|
| **Frontend**   | Electron, HTML5, CSS3, JavaScript (ES6+)                                  |
| **Backend**    | Python 3.10+, FastAPI, SQLAlchemy, SQLite, Pydantic                       |
| **Build**      | electron-builder                                                          |

## Installation & Setup

### Requirements

- **Python** 3.10 or higher (must be in PATH)
- **Node.js** 16 or higher (including npm)
- **Git** (optional, for cloning)

### Installing Dependencies

```bash
# Clone the repository
git clone https://github.com/yourusername/taskell.git
cd taskell

# Install Node.js dependencies
npm install

# Install Python dependencies
cd server
pip install -r requirements.txt
cd ..
```

### Running in Development Mode

```bash
npm start
```

This command simultaneously starts:
- FastAPI server at `http://127.0.0.1:8000`
- Electron application with the graphical interface

### Running Only the Backend (for API debugging)

```bash
cd server
python run.py
```

### Working with Different Operating Systems

#### Windows
- Make sure Python is added to `PATH` (verify with `python --version` in PowerShell).
- The app will automatically find Python in standard locations (`C:\Python3*\python.exe`, `%LOCALAPPDATA%\Programs\Python\Python3*\python.exe`).
- To build an executable `.exe`, use `npm run dist:win`.

#### macOS
- Python 3 is usually available as `python3`. Install it with `brew install python` or via the official installer.
- When running with `npm start`, the app will find `python3` in PATH.
- To build a `.dmg`, run `npm run dist:mac`.

#### Linux (Ubuntu, Arch, etc.)
- Install Python: `sudo apt install python3 python3-pip` (Debian/Ubuntu) or `sudo pacman -S python python-pip` (Arch).
- Ensure `python3` is available in your terminal.
- The app will correctly detect the interpreter.
- Build an AppImage: `npm run dist:linux`.

> **Note:** On first launch, the app may ask to install Python dependencies if they haven't been installed manually. Run `pip install -r server/requirements.txt` inside the `server` folder.

## Development

### npm Scripts

| Command | Description |
|---------|-------------|
| `npm start` | Run Electron + FastAPI in development mode |
| `npm run dev` | Same as `npm start` (alias) |
| `npm run dist` | Build the app for the current platform |
| `npm run dist:win` | Build for Windows (.exe) |
| `npm run dist:mac` | Build for macOS (.dmg) |
| `npm run dist:linux` | Build for Linux (AppImage) |

### Code Structure

- **electron/** — main Electron wrapper code (main.js, preload.js, server-manager.js)
- **frontend/** — HTML/CSS/JS of the client part
- **server/** — Python FastAPI backend
  - **app/** — core modules (main.py, models.py, schemas.py, crud.py, database.py)
  - **routers/** — endpoints (tasks, stats, ai)
- **assets/** — icons and static resources
- **dist/** — built executable files (created after build)

## API Documentation

After starting the server, interactive documentation is available at:  
http://127.0.0.1:8000/docs

Main endpoints:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/tasks` | Get all tasks |
| POST | `/tasks` | Create a new task |
| PUT | `/tasks/{id}` | Update a task (e.g., completed status) |
| DELETE | `/tasks/{id}` | Delete a task |
| GET | `/stats/overview` | Overall statistics (total tasks, completed, streaks) |
| POST | `/ai/chat` | Send a message to the AI assistant |
| DELETE | `/ai/messages` | Clear chat history |

All data is transmitted in JSON format.

## Building the App

Building is done with `electron-builder`. Each platform requires appropriate tools.

### Install electron-builder (globally, optional)
```bash
npm install -g electron-builder
```

### Build for Windows
```bash
npm run dist:win
```
Creates `dist/taskell Setup x.x.x.exe`.

### Build for macOS
```bash
npm run dist:mac
```
Creates `dist/Taskell-x.x.x.dmg`.

### Build for Linux
```bash
npm run dist:linux
```
Creates `dist/Taskell-x.x.x.AppImage`.

> **Important:** Cross‑platform builds (e.g., building a Windows .exe on Linux) may require additional setup (wine, mono). It is recommended to build on the target OS or use GitHub Actions.

## Features in Development

The following features are under active development or planned:

- **AI Assistant**  
  Integration with language models for:
  - Automatic task prioritisation
  - Subtask generation from a goal description
  - Productivity analysis and recommendations
  - Voice input for tasks  
  *Current status:* basic chat implementation exists, but requires further work and connection to a full LLM (local or via API).

- **Cloud Sync**  
  Ability to sync tasks across multiple devices with encryption.

- **Smart Reminders**  
  Push notifications about upcoming deadlines, daily digest.

- **Calendar Integrations**  
  Import events from Google Calendar, Outlook, iCal.

- **Plugins & Themes**  
  Extensible architecture, support for custom CSS themes.

- **Mobile App**  
  Companion for iOS/Android (React Native).

- **Export to PDF/Markdown**  
  Generate reports of completed work.

- **Gamification**  
  Achievements, productivity levels, self‑competition.

Follow updates in the [Releases](https://github.com/yourusername/taskell/releases) section.

## Contributing

Any suggestions, bug reports, and pull requests are welcome.

1. Fork the repository
2. Create a branch for your feature (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is distributed under the MIT license. See the [LICENSE](LICENSE) file for details.

---

<div align="center">
Made with ❤️ for better productivity  
[Report an issue](https://github.com/yourusername/taskell/issues) · [Request a feature](https://github.com/yourusername/taskell/issues)
</div>

---


# Taskell — Ваш инструмент для управления задачами (ru)
<div align="center">

![Taskell Logo](assets/icon.png)

**Taskell** — десктопное приложение для управления задачами, объединяющее проверенные методы продуктивности.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Electron](https://img.shields.io/badge/Electron-28.0.0-blue)](https://electronjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](https://github.com/yourusername/taskell)

</div>

## Оглавление

- [Особенности](#-особенности)
- [Технологии](#-технологии)
- [Установка и запуск](#-установка-и-запуск)
  - [Windows](#windows)
  - [macOS](#macos)
  - [Linux](#linux)
- [Разработка](#-разработка)
- [API Документация](#-api-документация)
- [Сборка приложения](#-сборка-приложения)
- [Функции в разработке](#-функции-в-разработке)
- [Вклад в проект](#-вклад-в-проект)
- [Лицензия](#-лицензия)

## Особенности

- **Полное управление задачами**  
  Создание, редактирование, удаление, выполнение задач с возможностью добавления описания, даты/времени, приоритета и категории.

- **Матрица Эйзенхауэра**  
  Автоматическое распределение задач по четырём квадрантам: «Срочно и важно», «Не срочно, но важно», «Срочно, но не важно», «Не срочно и не важно».

- **Метод 1‑3‑5**  
  Структурируйте свой день: одна большая задача, три средних и пять маленьких.

- **Календарь и даты**  
  Наглядное отображение задач на календаре, выбор любой даты для просмотра привязанных дел.

- **Статистика и стрики**  
  Отслеживайте ежедневный прогресс, текущую серию выполненных дней и рекорд.

- **Тёмная / светлая тема**  
  Интерфейс адаптируется под ваши предпочтения.

- **ИИ‑ассистент (в разработке)**  
  Интеллектуальные подсказки по планированию, расстановке приоритетов и повышению продуктивности.

- **Экспорт / импорт данных**  
  Все ваши задачи можно сохранить в JSON‑файл и восстановить при необходимости.

- **Локальное хранение**  
  Никаких облачных серверов — данные хранятся исключительно на вашем компьютере в SQLite.

## Технологии

| Компонент       | Технологии                                                                 |
|----------------|----------------------------------------------------------------------------|
| **Frontend**   | Electron, HTML5, CSS3, JavaScript (ES6+)                                   |
| **Backend**    | Python 3.10+, FastAPI, SQLAlchemy, SQLite, Pydantic                        |
| **Сборка**     | electron-builder                                                           |

## Установка и запуск

### Требования

- **Python** 3.10 или выше (должен быть в PATH)
- **Node.js** 16 или выше (включая npm)
- **Git** (опционально, для клонирования)

### Установка зависимостей

```bash
# Клонируйте репозиторий
git clone https://github.com/yourusername/taskell.git
cd taskell

# Установите Node.js зависимости
npm install

# Установите Python зависимости
cd server
pip install -r requirements.txt
cd ..
```

### Запуск в режиме разработки

```bash
npm start
```

Эта команда одновременно запустит:
- FastAPI сервер на `http://127.0.0.1:8000`
- Electron приложение с графическим интерфейсом

### Запуск только бэкенда (для отладки API)

```bash
cd server
python run.py
```

### Работа с разными операционными системами

#### Windows
- Убедитесь, что Python добавлен в `PATH` (можно проверить командой `python --version` в PowerShell).
- Приложение автоматически найдёт Python по стандартным путям (`C:\Python3*\python.exe`, `%LOCALAPPDATA%\Programs\Python\Python3*\python.exe`).
- Для сборки исполняемого `.exe` используйте команду `npm run dist:win`.

#### macOS
- Python 3 обычно доступен как `python3`. Убедитесь, что он установлен: `brew install python` или через официальный установщик.
- При запуске через `npm start` приложение найдёт `python3` в PATH.
- Для сборки `.dmg` выполните `npm run dist:mac`.

#### Linux (Ubuntu и др)
- Установите Python: `sudo apt install python3 python3-pip` (Debian/Ubuntu) или `sudo pacman -S python python-pip` (Arch).
- Убедитесь, что `python3` доступен в терминале.
- Приложение корректно определит интерпретатор.
- Сборка AppImage: `npm run dist:linux`.

> **Примечание:** При первом запуске приложение может запросить установку зависимостей Python, если они не были установлены вручную. Выполните `pip install -r server/requirements.txt` в папке `server`.

## Разработка

### Скрипты npm

| Команда | Описание |
|---------|----------|
| `npm start` | Запуск Electron + FastAPI в режиме разработки |
| `npm run dev` | То же, что `npm start` (алиас) |
| `npm run dist` | Сборка приложения для текущей платформы |
| `npm run dist:win` | Сборка для Windows (.exe) |
| `npm run dist:mac` | Сборка для macOS (.dmg) |
| `npm run dist:linux` | Сборка для Linux (AppImage) |

### Структура кода

- **electron/** — код основной Electron-обёртки (main.js, preload.js, server-manager.js)
- **frontend/** — HTML/CSS/JS клиентской части
- **server/** — Python бэкенд на FastAPI
  - **app/** — основные модули (main.py, models.py, schemas.py, crud.py, database.py)
  - **routers/** — эндпоинты (tasks, stats, ai)
- **assets/** — иконки и статические ресурсы
- **dist/** — собранные исполняемые файлы (создаётся после сборки)


## API

После запуска сервера интерактивная документация доступна по адресу:  
http://127.0.0.1:8000/docs

Основные эндпоинты:

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| GET | `/tasks` | Получить все задачи |
| POST | `/tasks` | Создать новую задачу |
| PUT | `/tasks/{id}` | Обновить задачу (например, статус completed) |
| DELETE | `/tasks/{id}` | Удалить задачу |
| GET | `/stats/overview` | Общая статистика (всего задач, выполнено, стрики) |
| POST | `/ai/chat` | Отправить сообщение ИИ-ассистенту |
| DELETE | `/ai/messages` | Очистить историю чата |

Все данные передаются в формате JSON.

## Сборка приложения

Сборка осуществляется с помощью `electron-builder`. Для каждой платформы нужны соответствующие инструменты.

### Установка electron-builder (глобально, опционально)
```bash
npm install -g electron-builder
```

### Сборка под Windows
```bash
npm run dist:win
```
Будет создан файл `dist/taskell Setup x.x.x.exe`.

### Сборка под macOS
```bash
npm run dist:mac
```
Будет создан `dist/Taskell-x.x.x.dmg`.

### Сборка под Linux
```bash
npm run dist:linux
```
Будет создан `dist/Taskell-x.x.x.AppImage`.

> **Важно:** При кроссплатформенной сборке (например, сборка Windows .exe на Linux) могут потребоваться дополнительные настройки (wine, mono). Рекомендуется собирать на целевой ОС или использовать GitHub Actions.

## Функции в разработке

Следующие возможности находятся в активной разработке или планируются к реализации:

- **ИИ-ассистент**  
  Интеграция с языковыми моделями для:
  - Автоматической расстановки приоритетов задач
  - Генерации подзадач по описанию цели
  - Анализа продуктивности и рекомендаций
  - Голосового ввода задач  
  *Текущий статус:* базовая реализация чата присутствует, но требует доработки и подключения к полноценной LLM (локальной или через API).

- **Облачная синхронизация**  
  Возможность синхронизировать задачи между несколькими устройствами с шифрованием.

- **Умные напоминания**  
  Push-уведомления о приближающихся дедлайнах, ежедневный дайджест.

- **Интеграция с календарями**  
  Импорт событий из Google Calendar, Outlook, iCal.

- **Плагины и темы**  
  Расширяемая архитектура, поддержка пользовательских CSS-тем.

- **Мобильное приложение**  
  Компаньон для iOS/Android (React Native).

- **Экспорт в PDF/Markdown**  
  Формирование отчётов о выполненной работе.

- **Геймификация**  
  Достижения, уровни продуктивности, соревнования с самим собой.

Следите за обновлениями в разделе [Releases](https://github.com/yourusername/taskell/releases).

## Вклад в проект

Приветствуются любые предложения, сообщения об ошибках и pull request'ы.

1. Форкните репозиторий
2. Создайте ветку для вашей фичи (`git checkout -b feature/amazing-feature`)
3. Зафиксируйте изменения (`git commit -m 'Add some amazing feature'`)
4. Запушьте ветку (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## Лицензия

Проект распространяется под лицензией MIT. Подробнее в файле [LICENSE](LICENSE).

---

<div align="center">
Сделано с ❤️ для повышения продуктивности  
[Сообщить об ошибке](https://github.com/yourusername/taskell/issues) · [Запросить функцию](https://github.com/yourusername/taskell/issues)
</div>