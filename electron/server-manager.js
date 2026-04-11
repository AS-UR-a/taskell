const { spawn } = require('child_process');
const path = require('path');
const http = require('http');
const fs = require('fs');

class ServerManager {
    constructor() {
        this.process = null;
        this.port = 8000;
        this.host = '127.0.0.1';
        this.isStarting = false;
        this.serverPath = this.getServerPath();
        this.pythonPath = this.getPythonPath();
    }

    getServerPath() {
        if (process.env.NODE_ENV === 'production') {
            return path.join(process.resourcesPath, 'server', 'run.py');
        }
        return path.join(__dirname, '../server/run.py');
    }

getPythonPath() {
    const isWindows = process.platform === 'win32';
    const isMac = process.platform === 'darwin';
    const isLinux = process.platform === 'linux';


    if (process.env.NODE_ENV === 'production') {
        if (isWindows) {
            const embeddedPython = path.join(process.resourcesPath, 'python', 'python.exe');
            if (fs.existsSync(embeddedPython)) return embeddedPython;
        } else if (isMac) {
            const embeddedPython = path.join(process.resourcesPath, 'python', 'bin', 'python3');
            if (fs.existsSync(embeddedPython)) return embeddedPython;
        } else if (isLinux) {
            const embeddedPython = path.join(process.resourcesPath, 'python', 'bin', 'python3');
            if (fs.existsSync(embeddedPython)) return embeddedPython;
        }
    }

    if (isWindows) {
        const possiblePaths = [
            path.join(process.env.LOCALAPPDATA || '', 'Programs', 'Python', 'Python311', 'python.exe'),
            path.join(process.env.LOCALAPPDATA || '', 'Programs', 'Python', 'Python310', 'python.exe'),
            path.join('C:\\', 'Python311', 'python.exe'),
            path.join('C:\\', 'Python310', 'python.exe'),
            'python.exe',
            'python'
        ];
        for (const p of possiblePaths) {
            if (p && (fs.existsSync(p) || p === 'python.exe' || p === 'python')) {
                console.log(`Using Python: ${p}`);
                return p;
            }
        }
    } else {
        const possiblePaths = [
            'python3',
            'python',
            '/usr/bin/python3',
            '/usr/local/bin/python3',
            '/usr/bin/python',
            '/usr/local/bin/python'
        ];
        for (const p of possiblePaths) {
            try {
                if (p.startsWith('/')) {
                    if (fs.existsSync(p)) {
                        console.log(`Using Python: ${p}`);
                        return p;
                    }
                } else {
                    console.log(`Using Python: ${p}`);
                    return p;
                }
            } catch (e) { /* ignore */ }
        }
    }

    return isWindows ? 'python' : 'python3';
}
    async start() {
        if (this.isStarting) {
            console.log('Server is already starting...');
            return;
        }
        
        return new Promise((resolve, reject) => {
            this.checkServerRunning().then(running => {
                if (running) {
                    console.log('Server is already running');
                    resolve();
                    return;
                }
                
                this.isStarting = true;
                console.log('Starting FastAPI server...');
                console.log(`Python path: ${this.pythonPath}`);
                console.log(`Server path: ${this.serverPath}`);
                
                const env = {
                    ...process.env,
                    PYTHONUNBUFFERED: '1'
                };
                
                this.process = spawn(this.pythonPath, [this.serverPath], {
                    cwd: path.dirname(this.serverPath),
                    env: env,
                    stdio: ['ignore', 'pipe', 'pipe']
                });
                
                let serverStarted = false;
                let startupTimeout = null;
                
                const checkStartup = (data) => {
                    const text = data.toString();
                    console.log('Server output:', text.trim());
                    
                    if (text.includes('Application startup complete') || 
                        text.includes('Uvicorn running') ||
                        text.includes('Running on')) {
                        if (!serverStarted) {
                            serverStarted = true;
                            this.isStarting = false;
                            
                            if (startupTimeout) clearTimeout(startupTimeout);
                            
                            setTimeout(async () => {
                                const isRunning = await this.checkServerRunning();
                                if (isRunning) {
                                    console.log('Server started and responding!');
                                    resolve();
                                } else {
                                    setTimeout(async () => {
                                        const running = await this.checkServerRunning();
                                        if (running) {
                                            resolve();
                                        } else {
                                            reject(new Error('Server started but not responding'));
                                        }
                                    }, 1000);
                                }
                            }, 500);
                        }
                    }
                };
                
                this.process.stdout.on('data', checkStartup);
                this.process.stderr.on('data', checkStartup);
                
                this.process.on('error', (error) => {
                    console.error('Process error:', error);
                    this.isStarting = false;
                    if (startupTimeout) clearTimeout(startupTimeout);
                    reject(error);
                });
                
                this.process.on('exit', (code) => {
                    console.log(`Server process exited with code ${code}`);
                    if (!serverStarted) {
                        this.isStarting = false;
                        if (startupTimeout) clearTimeout(startupTimeout);
                        reject(new Error(`Server exited with code ${code}`));
                    }
                });
                
                startupTimeout = setTimeout(() => {
                    if (!serverStarted) {
                        this.isStarting = false;
                        console.error('Server startup timeout');
                        reject(new Error('Server startup timeout'));
                    }
                }, 15000);
            }).catch(reject);
        });
    }

    checkServerRunning() {
        return new Promise((resolve) => {
            const req = http.request({
                hostname: this.host,
                port: this.port,
                path: '/health',
                method: 'GET',
                timeout: 3000
            }, (res) => {
                let data = '';
                res.on('data', chunk => data += chunk);
                res.on('end', () => {
                    try {
                        const response = JSON.parse(data);
                        resolve(response.status === 'healthy' || res.statusCode === 200);
                    } catch (e) {
                        resolve(res.statusCode === 200);
                    }
                });
            });
            
            req.on('error', () => {
                resolve(false);
            });
            
            req.end();
        });
    }

    async stop() {
        if (this.process) {
            console.log('Stopping server...');
            this.process.kill('SIGTERM');
            
            await new Promise((resolve) => {
                const timeout = setTimeout(() => {
                    if (this.process) {
                        this.process.kill('SIGKILL');
                    }
                    resolve();
                }, 3000);
                
                this.process.on('exit', () => {
                    clearTimeout(timeout);
                    resolve();
                });
            });
            
            this.process = null;
        }
        console.log('Server stopped');
    }
}

module.exports = { ServerManager };