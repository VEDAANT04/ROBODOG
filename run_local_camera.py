"""Run the laptop camera viewer directly from VS Code or a terminal."""
import argparse
import logging
import os


def main():
    parser = argparse.ArgumentParser(description='RoboDog laptop camera viewer')
    parser.add_argument('--camera-index', type=int, default=0)
    parser.add_argument('--port', type=int, default=8082)
    parser.add_argument('--host', choices=['127.0.0.1', '0.0.0.0'], default='127.0.0.1',
                        help='Use 0.0.0.0 to allow access from your phone on the same Wi-Fi')
    parser.add_argument('--no-camera', action='store_true', help='Preview without accessing the webcam')
    args = parser.parse_args()

    try:
        import waitress
        from webapp.app import create_app
        from webapp.server import serve_camera
    except ImportError as exc:
        raise SystemExit(
            f'Missing Python dependency: {exc}\n'
            'Select .venv-web in VS Code, or run:\n'
            r'.\.venv-web\Scripts\python.exe -m pip install -r requirements-web.txt opencv-python'
        ) from exc

    logging.basicConfig(level=logging.INFO, format='%(message)s')
    app = create_app({
        'CAMERA_BACKEND': 'off' if args.no_camera else 'usb',
        'CAMERA_INDEX': args.camera_index,
        'ACCESS_TOKEN': os.environ.get('ACCESS_TOKEN') or 'robodog-preview-only',
        'SESSION_COOKIE_SECURE': False,
    })
    print(f'RoboDog camera: http://127.0.0.1:{args.port}', flush=True)
    if args.host == '0.0.0.0':
        print(f'Phone: join the same Wi-Fi and open http://YOUR_LAPTOP_IP:{args.port}', flush=True)
    print('Camera: ' + ('off' if args.no_camera else f'laptop webcam {args.camera_index}'), flush=True)
    print('Passphrase: use ACCESS_TOKEN if configured; otherwise robodog-preview-only.', flush=True)
    print('Press Ctrl+C to stop and release the camera.', flush=True)
    try:
        serve_camera(app, host=args.host, port=args.port, threads=8)
    except OSError as exc:
        raise SystemExit(f'Could not start the server: {exc}\nClose the old app or try --port 8083.') from exc
    finally:
        app.extensions['camera'].close()


if __name__ == '__main__':
    main()
