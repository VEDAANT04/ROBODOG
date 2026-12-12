# RoboDog Camera

A simple camera viewer for Raspberry Pi 5 and Windows laptops. Open the app in
another device's browser over local Wi-Fi. The screen contains a camera view,
connection status, and Connect/Disconnect.

## Download

- [App ZIP](https://github.com/VEDAANT04/robodog-camera/raw/refs/heads/main/robodog-camera.zip)
- [Raspberry Pi deployment guide](webapp/DEPLOY.md)
- [Printable deployment guide (PDF)](output/pdf/RoboDog-Pi5-Deployment-Guide.pdf)
- [Windows and VS Code guide](webapp/RUN-ON-LAPTOP.md)

## Clone onto another device

```bash
git clone https://github.com/VEDAANT04/robodog-camera.git
cd robodog-camera
```

## Run on Windows

From the cloned folder in PowerShell:

```powershell
python -m venv .venv-web
.\.venv-web\Scripts\python.exe -m pip install -r requirements-web.txt opencv-python
.\.venv-web\Scripts\python.exe run_local_camera.py
```

Open http://127.0.0.1:8082 and enter `robodog-preview-only`, unless you have set
ACCESS_TOKEN to your own passphrase. The laptop launcher enables its webcam.

For phone access, start with:

```powershell
.\.venv-web\Scripts\python.exe run_local_camera.py --host 0.0.0.0
```

Join the same Wi-Fi on the phone and open `http://LAPTOP_IP:8082`. Use the actual
laptop Wi-Fi address, or its hotspot adapter address if the phone joins the
laptop hotspot. Keep the server running. Ctrl+C stops it and releases the camera.

## Deploy on Raspberry Pi 5

```bash
git clone https://github.com/VEDAANT04/robodog-camera.git ~/robodog
```

Then follow [DEPLOY.md](webapp/DEPLOY.md) from dependency installation onward.
Use `CAMERA_BACKEND=picamera2` for a Pi ribbon camera or `usb` for a USB webcam.
The guide includes the virtual environment, private passphrase, camera setup,
phone connection, automatic startup, and troubleshooting. No API key is needed.

The camera must be connected to the device running the app. The phone displays
its feed. Keep this HTTP app on trusted local Wi-Fi and do not expose its port
to the internet. Actual Raspberry Pi camera and reboot startup need hardware
verification.

## Software checks

```powershell
.\.venv-web\Scripts\python.exe -m unittest discover -s webapp/tests -v
```

On the Pi, use `.venv-web/bin/python` instead.
