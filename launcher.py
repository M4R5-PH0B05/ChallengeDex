"""
ChallengeDex launcher — entry point for both direct run and the packaged exe.
Run directly:  python launcher.py
Build exe:     python build_exe.py
"""
import sys
import os
import threading
import webbrowser
import time

from app import app

PORT = 5000


def _open_browser():
    time.sleep(1.5)
    webbrowser.open(f'http://127.0.0.1:{PORT}')


if __name__ == '__main__':
    threading.Thread(target=_open_browser, daemon=True).start()
    print(f'ChallengeDex  →  http://127.0.0.1:{PORT}')
    print('Close this window to stop the server.\n')
    app.run(host='127.0.0.1', port=PORT, debug=False, use_reloader=False)
