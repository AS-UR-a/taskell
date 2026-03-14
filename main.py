import threading
import webview
import os
from backend.app import app
os.environ['PYWEBVIEW_GUI'] = 'qt'
import PyQt5
import PyQt5.QtWebEngineWidgets
def run_flask():
    app.run(port=5000, debug=False, use_reloader=False)

if __name__ == '__main__':
    t = threading.Thread(target=run_flask)
    t.daemon = True
    t.start()
    webview.create_window(
        title="Taskell",
        url="http://127.0.0.1:5000",
        width=1200,
        height=800,
        resizable=True,
        min_size=(800, 600)
    )
    webview.start()