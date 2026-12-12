# RoboDog Camera

A simple mobile browser viewer for the robot camera. Connect your phone and
Raspberry Pi to the same Wi-Fi, open the Pi address, and connect with your camera
passphrase. The app contains a live view, connection status, and Connect/Disconnect.

## Run on a Windows laptop

From the repository root:

```powershell
python -m venv .venv-web
.\.venv-web\Scripts\python.exe -m pip install -r requirements-web.txt opencv-python
.\.venv-web\Scripts\python.exe run_local_camera.py
```

Open http://127.0.0.1:8082 and use `robodog-preview-only`, or your own ACCESS_TOKEN
if configured. For phone access, start with `--host 0.0.0.0` and open the laptop's
Wi-Fi/hotspot IP at port 8082. Press Ctrl+C once to stop and release the camera.

See [laptop and VS Code instructions](RUN-ON-LAPTOP.md).

## Deploy on Raspberry Pi 5

See [the deployment guide](DEPLOY.md) or the
[printable PDF](../output/pdf/RoboDog-Pi5-Deployment-Guide.pdf).

You can clone this branch instead of transferring the prepared app ZIP:

```bash
git clone --branch codex/camera-viewer https://github.com/VEDAANT04/ROBODOG.git ~/robodog
```

Then continue with the guide's dependency installation and camera configuration.
For the Pi ribbon camera use Picamera2; for a USB webcam use the USB backend.
The Pi service uses `python -m webapp.app` and requires your own ACCESS_TOKEN
and APP_SECRET in `webapp/.env`. No API key is required.

Use on trusted local Wi-Fi; the basic setup uses HTTP. Keep `.env` private.

## Checks

```powershell
.\.venv-web\Scripts\python.exe -m unittest discover -s webapp/tests -v
```

The camera targets 640 x 480 at 15 fps. Raspberry Pi camera capture and boot
startup must be verified on the actual hardware.
