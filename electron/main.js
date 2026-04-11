const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const fs = require('fs');
const { ServerManager } = require('./server-manager');

let mainWindow;
let serverManager;

// Single instance lock
const gotTheLock = app.requestSingleInstanceLock();

if (!gotTheLock) {
    app.quit();
} else {
    app.on('second-instance', () => {
        if (mainWindow) {
            if (mainWindow.isMinimized()) mainWindow.restore();
            mainWindow.focus();
        }
    });
}

function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1200,
        height: 800,
        minWidth: 800,
        minHeight: 600,
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true,
            preload: path.join(__dirname, 'preload.js')
        },
        icon: path.join(__dirname, '../assets/icon.png'),
        title: 'Taskell - Управление задачами',
        backgroundColor: '#f7fafc',
        show: false
    });

    // Load frontend
    const frontendPath = path.join(__dirname, '../frontend/index.html');
    
    // Check if frontend exists
    if (!fs.existsSync(frontendPath)) {
        console.error(`Frontend not found at: ${frontendPath}`);
        dialog.showErrorBox('Ошибка', `Файл frontend не найден: ${frontendPath}`);
        app.quit();
        return;
    }
    
    mainWindow.loadFile(frontendPath);

    // Show window when ready
    mainWindow.once('ready-to-show', () => {
        mainWindow.show();
    });

    // Handle external links
    mainWindow.webContents.setWindowOpenHandler(({ url }) => {
        dialog.showErrorBox('Внешняя ссылка', `Taskell не может открыть внешние ссылки: ${url}`);
        return { action: 'deny' };
    });

    // Dev tools in development
    if (process.env.NODE_ENV === 'development') {
        mainWindow.webContents.openDevTools();
    }
    
    // Log any renderer process errors
    mainWindow.webContents.on('crashed', () => {
        console.error('Renderer process crashed');
        dialog.showErrorBox('Ошибка', 'Произошла ошибка в приложении. Пожалуйста, перезапустите.');
    });
}

app.whenReady().then(async () => {
    console.log('Electron app ready');
    console.log('Current directory:', __dirname);
    console.log('Python path check:', process.env.PATH);
    
    // Initialize server manager
    serverManager = new ServerManager();

    ipcMain.handle('show-notification', (event, { title, body }) => {
    if (!mainWindow.isFocused()) {
        new Notification({ title, body }).show();
    }
    mainWindow.webContents.send('internal-notification', { title, body }); });
    
    try {
        console.log('Starting server manager...');
        await serverManager.start();
        console.log('FastAPI server started successfully on http://127.0.0.1:8000');
    } catch (error) {
        console.error('Failed to start server:', error);
        dialog.showErrorBox(
            'Ошибка запуска сервера', 
            `Не удалось запустить сервер:\n${error.message}\n\nПроверьте:\n1. Установлен ли Python\n2. Установлены ли зависимости (pip install -r server/requirements.txt)\n3. Нет ли других приложений на порту 8000`
        );
        app.quit();
        return;
    }
    
    createWindow();
});

app.on('window-all-closed', async () => {
    if (process.platform !== 'darwin') {
        if (serverManager) {
            await serverManager.stop();
        }
        app.quit();
    }
});

app.on('before-quit', async (event) => {
    event.preventDefault();
    if (serverManager) {
        await serverManager.stop();
    }
    app.exit();
});

// IPC handlers
ipcMain.handle('get-version', () => {
    return app.getVersion();
});

ipcMain.handle('open-dialog', async (event, options) => {
    const result = await dialog.showOpenDialog(mainWindow, options);
    return result;
});

ipcMain.handle('save-dialog', async (event, options) => {
    const result = await dialog.showSaveDialog(mainWindow, options);
    return result;
});