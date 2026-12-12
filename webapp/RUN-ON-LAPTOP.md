# Run RoboDog Camera in VS Code on Windows

1. Open `C:\Users\vedaa\Desktop\robodog` as the folder in VS Code.
2. Open the VS Code terminal and run:

```powershell
.\.venv-web\Scripts\python.exe run_local_camera.py
```

3. Open **http://127.0.0.1:8082**, enter `robodog-preview-only`, and click Connect.
   If you configured ACCESS_TOKEN yourself, use that value instead.
4. Press Ctrl+C in the terminal to stop and release the webcam.

This launcher explicitly enables the laptop webcam. It works even if an old
terminal or environment has CAMERA_BACKEND=off. Do not open the older app on port
8080 or 8081 when testing this launcher.

Alternatively, select **RoboDog: laptop webcam** in VS Code's Run and Debug panel
and press F5. The project launch configuration selects `.venv-web` automatically.
For the editor's Run Python File button, select `.venv-web\Scripts\python.exe`
using Python: Select Interpreter, then run `run_local_camera.py`.

If packages are missing:

```powershell
python -m venv .venv-web
.\.venv-web\Scripts\python.exe -m pip install -r requirements-web.txt opencv-python
```

Only run one program using the webcam. Close Camera, Teams, Zoom, or older RoboDog
instances if they have it open. Camera errors appear in the VS Code terminal.

For a different webcam, use `--camera-index 1`. For interface-only testing, use
`--no-camera`. To choose another port, use `--port 8083` and open that address.

On Raspberry Pi, continue using the commands and service in `DEPLOY.md`; this
launcher is intended for local laptop testing.

## View from your phone

Stop the current server with Ctrl+C, then run:

```powershell
.\.venv-web\Scripts\python.exe run_local_camera.py --host 0.0.0.0
ipconfig
```

Run `ipconfig` in a second terminal while the server stays running. Find the
IPv4 Address under your Wi-Fi adapter. Join the same Wi-Fi on your phone and open
`http://YOUR_LAPTOP_IP:8082`. Enter the camera passphrase and tap Connect.

If Windows Firewall prompts, allow Python on your trusted Private network only.
Keep the server running, the laptop awake, and both devices on the same network.
Do not use 127.0.0.1 or 0.0.0.0 as the address on the phone.
