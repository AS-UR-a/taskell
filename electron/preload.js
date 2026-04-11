const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electron', {
    getVersion: () => ipcRenderer.invoke('get-version'),
    openDialog: (options) => ipcRenderer.invoke('open-dialog', options),
    saveDialog: (options) => ipcRenderer.invoke('save-dialog', options),
    platform: process.platform,
    isMac: process.platform === 'darwin',
    isWindows: process.platform === 'win32',
    isLinux: process.platform === 'linux',
    showNotification: (title, body) => ipcRenderer.invoke('show-notification', { title, body }),
    onInternalNotification: (callback) => {
        ipcRenderer.on('internal-notification', (event, data) => callback(data));
    }
});