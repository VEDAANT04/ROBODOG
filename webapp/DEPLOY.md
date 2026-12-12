# RoboDog Camera
## Raspberry Pi 5 deployment guide

Camera-only edition | 12 December 2026

The Raspberry Pi runs the app. Your phone joins the same Wi-Fi and opens the Pi's address in a browser. The interface contains a live camera view, Connect/Disconnect, and connection status.

You need: Raspberry Pi 5, suitable power supply, Raspberry Pi OS 64-bit, a camera connected to the Pi, your Windows laptop, and a shared Wi-Fi network. Internet is needed to download the installation packages; viewing later works without internet.

### 1. Prepare the Pi

If Raspberry Pi OS 64-bit is already installed, keep it. For a fresh installation, use Raspberry Pi Imager and configure your own username, password, Wi-Fi, and SSH before writing the SD card. Flashing replaces the selected card's contents, so use a card intended for this installation.

On an existing installation, enable SSH from the Pi terminal:

```bash
sudo raspi-config
```

Select Interface Options > SSH > Enable. Connect the laptop and Pi to the same Wi-Fi.

### 2. Find your Pi details

On the Pi, run:

```bash
whoami
hostname -I
```

Record the username and local IP address. In this guide, replace YOUR_USER and PI_IP with those values. Example: username vedaant, IP 192.168.1.50. If several addresses appear, use the Wi-Fi address; `nmcli device show wlan0` can identify it.

### 3. Copy the app from your Windows laptop

Place robodog-camera.zip in your laptop's project folder shown below. Run these commands in Windows PowerShell, replacing YOUR_USER and PI_IP:

```powershell
scp "C:\Users\vedaa\Desktop\robodog\robodog-camera.zip" YOUR_USER@PI_IP:~/
ssh YOUR_USER@PI_IP
```

Enter the Pi login password when prompted. If the ZIP is saved elsewhere, change the source path. All remaining commands run on the Pi, either in this SSH session or its local terminal.


## Install and connect the camera

### 4. Install dependencies and extract the app

On the Pi:

```bash
sudo apt update
sudo apt full-upgrade -y
sudo apt install -y unzip python3-venv python3-pip \
  python3-opencv python3-picamera2 rpicam-apps
mkdir -p ~/robodog
unzip ~/robodog-camera.zip -d ~/robodog
cd ~/robodog
python3 -m venv --system-site-packages .venv-web
.venv-web/bin/python -m pip install -r requirements-web.txt
```

For an existing older app installation, stop its service before replacing files. Allow unzip to replace the packaged app files if prompted. The ZIP does not contain your private .env configuration.

Use the Pi's system Python to create the environment. The --system-site-packages option makes the camera libraries installed by apt available inside it. Do not copy the Windows venv folder to the Pi or install the unrelated speech/face dependencies.

### 5. Connect your camera

Pi ribbon camera: shut down the Pi and disconnect power before connecting it. Standard Raspberry Pi Camera Modules require the appropriate Standard-Mini cable for the Pi 5's smaller connector. After booting, check detection and capture a test picture:

```bash
rpicam-hello --list-cameras
rpicam-still -n -o /tmp/robodog-camera-test.jpg
```

Your camera should appear in the list, and the second command should save an image. If no camera is detected, fix the cable or camera connection before continuing. See the official camera connection guide in the references on page 5.

USB webcam: plug a UVC-compatible webcam into the Pi. The app initially uses camera index 0. If multiple video devices exist, another index may be needed.

Close other programs that use the same camera, including any running robot script. The laptop's built-in camera is not used after deployment; video comes from the camera connected to the Pi.


## Configure the camera viewer

### 6. Create your private configuration

On the first installation:

```bash
cd ~/robodog
cp webapp/.env.example webapp/.env
chmod 600 webapp/.env
python3 -c "import secrets; print(secrets.token_hex(32))"
nano webapp/.env
```

Copy the random value printed by Python. Set the configuration as shown below, replacing both placeholder values. If updating an existing installation, keep its .env file rather than copying the example over it.

```dotenv
ACCESS_TOKEN=choose-your-own-private-passphrase
APP_SECRET=paste-the-generated-secret-here
CAMERA_BACKEND=picamera2
CAMERA_INDEX=0
HOST=0.0.0.0
PORT=8080
COOKIE_SECURE=0
```

ACCESS_TOKEN: choose your own passphrase of at least 12 characters. This is what you enter on the phone. It is separate from your Wi-Fi password and Pi login password. Letters, numbers, and hyphens make configuration straightforward.

APP_SECRET: paste the random value generated above. Keep it private and stable across restarts.

CAMERA_BACKEND: use picamera2 for a Pi ribbon camera, usb for a USB webcam, or off to preview the interface without accessing a camera. For USB, begin with CAMERA_INDEX=0.

HOST and PORT: keep 0.0.0.0 and 8080 so other devices on the network can reach the server. 0.0.0.0 is the listening setting, not the address you enter on your phone.

COOKIE_SECURE: keep 0 for this local HTTP setup. The guide does not configure HTTPS.

Save Nano with Ctrl+O, press Enter, then exit using Ctrl+X. Keep each setting on its own line. No API key is needed.


## Start and open on your phone

### 7. Run the initial test

```bash
cd ~/robodog
set -a
. webapp/.env
set +a
.venv-web/bin/python -m webapp.app
```

Leave this terminal running during the test. On your phone, select the same Wi-Fi network as the Pi. Open http://PI_IP:8080 in its browser, using the Pi's actual local address. Example: http://192.168.1.50:8080.

Enter your camera passphrase and tap Connect. The status should change to Live when the feed loads. Do not enter localhost, 127.0.0.1, or 0.0.0.0 on the phone. The Connect button opens the camera session; Wi-Fi selection happens in your phone settings.

### 8. Enable automatic startup

When the manual test succeeds, press Ctrl+C to stop it. Edit the service file:

```bash
cd ~/robodog
nano webapp/robodog-camera.service
```

Replace every YOUR_USER with your Pi username. For username vedaant, the four relevant lines are:

```ini
User=vedaant
WorkingDirectory=/home/vedaant/robodog
EnvironmentFile=/home/vedaant/robodog/webapp/.env
ExecStart=/home/vedaant/robodog/.venv-web/bin/python -m webapp.app
```

Use your own username, and adjust all paths if the installation folder differs. Save, then run:

```bash
sudo cp webapp/robodog-camera.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now robodog-camera
sudo systemctl status robodog-camera --no-pager
```

Look for Active: active (running). Test startup with `sudo reboot`. After the Pi reconnects to Wi-Fi, open its address on your phone again. The IP may change; check hostname -I if necessary.


## Daily use and troubleshooting

### Useful commands on the Pi

```bash
# Restart after configuration changes
sudo systemctl restart robodog-camera
# Stop the server and release the camera
sudo systemctl stop robodog-camera
# Start it again
sudo systemctl start robodog-camera
# Read recent server errors
journalctl -u robodog-camera -n 50 --no-pager
# Disable automatic startup and stop the app
sudo systemctl disable --now robodog-camera
```

Phone cannot open the page: check that both devices are on the same Wi-Fi, the Pi IP is correct, port 8080 is included, and the service is running. Avoid guest networks that isolate devices.

Camera unavailable: check CAMERA_BACKEND, the cable, and whether another program is using the camera. For USB with several devices, try CAMERA_INDEX=1 and restart. For a ribbon camera, stop the service and retry rpicam-hello --list-cameras.

Camera permission error: check `groups`. If video access is missing, run `sudo usermod -aG video "$USER"` and reboot. Run the app as your Pi user, not with sudo.

Incorrect passphrase: enter ACCESS_TOKEN from webapp/.env. Restart the service after editing that file.

Address already in use: stop the manually launched copy before starting the system service. Do not run two copies against the same camera.

Page unavailable after reboot: check the current Pi IP and service status. A DHCP reservation in your router can keep the Pi's address consistent.

Disconnect stops that phone's camera view. To release the camera hardware, stop the service. Keep the app on trusted local Wi-Fi and do not forward port 8080 to the internet; this setup uses unencrypted HTTP.

The app targets 640 x 480 at 15 fps. Camera operation, Wi-Fi performance, and reboot startup must be checked on your Pi. Software checks: `python -m unittest discover -s webapp/tests -v`. The ui-preview.html file is only a static design preview.

### Official references

Raspberry Pi remote access and SSH: https://www.raspberrypi.com/documentation/computers/remote-access.html

Python virtual environments: https://www.raspberrypi.com/documentation/computers/os.html

Camera connection guide: https://www.raspberrypi.com/quickstart/raspberry-pi-camera-module-3/

Camera software: https://www.raspberrypi.com/documentation/accessories/camera-software.html
