"""Private camera viewer for phones on the same Wi-Fi as the Raspberry Pi."""
import atexit
from collections import defaultdict, deque
import hmac
import os
import secrets
import threading
import time

from flask import Flask, Response, jsonify, render_template, request, session

from .camera import Camera


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get('APP_SECRET') or secrets.token_hex(32),
        ACCESS_TOKEN=os.environ.get('ACCESS_TOKEN', ''),
        CAMERA_BACKEND=os.environ.get('CAMERA_BACKEND', 'off'),
        CAMERA_INDEX=int(os.environ.get('CAMERA_INDEX', '0')),
        MAX_CONTENT_LENGTH=8192,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Strict',
        SESSION_COOKIE_SECURE=os.environ.get('COOKIE_SECURE', '0') == '1',
        PERMANENT_SESSION_LIFETIME=28800,
        START_CAMERA=True,
    )
    if config:
        app.config.update(config)
    if len(app.config['ACCESS_TOKEN']) < 12:
        raise ValueError('Set ACCESS_TOKEN to a private passphrase of at least 12 characters')
    camera = Camera(app.config['CAMERA_BACKEND'], app.config['CAMERA_INDEX'])
    app.extensions['camera'] = camera
    if app.config['START_CAMERA']:
        camera.start()
    atexit.register(camera.close)
    rate_lock = threading.Lock()
    attempts = defaultdict(deque)

    def limited(bucket, count, seconds):
        key = (bucket, request.remote_addr)
        now = time.monotonic()
        with rate_lock:
            # Remove expired entries so arbitrary client addresses cannot grow this forever.
            for old_key in list(attempts):
                if not attempts[old_key] or now - attempts[old_key][-1] > 3600:
                    del attempts[old_key]
            history = attempts[key]
            while history and now - history[0] >= seconds:
                history.popleft()
            if len(history) >= count:
                return True
            history.append(now)
        return False

    @app.before_request
    def protect():
        if request.method in {'POST', 'PATCH', 'DELETE'}:
            # JSON requests cannot be submitted by a cross-site HTML form.
            if not request.is_json:
                return jsonify(error='JSON request required'), 415
            origin = request.headers.get('Origin')
            if origin and origin != request.host_url.rstrip('/'):
                return jsonify(error='Cross-origin request rejected'), 403
        if request.path.startswith('/api/') and request.path not in {'/api/login', '/api/session'}:
            if not session.get('authenticated'):
                return jsonify(error='Connect with your access passphrase first'), 401

    @app.after_request
    def headers(response):
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'")
        return response

    @app.errorhandler(413)
    def too_large(_):
        return jsonify(error='Request is too large'), 413

    def body():
        payload = request.get_json(silent=True)
        return payload if isinstance(payload, dict) else {}

    @app.get('/')
    def index():
        return render_template('index.html')

    @app.get('/api/session')
    def session_state():
        return jsonify(authenticated=bool(session.get('authenticated')))

    @app.post('/api/login')
    def login():
        if limited('login', 10, 60):
            return jsonify(error='Too many attempts. Try again in a minute.'), 429
        token = body().get('token', '')
        if not isinstance(token, str) or not hmac.compare_digest(token.encode(), app.config['ACCESS_TOKEN'].encode()):
            return jsonify(error='Incorrect access passphrase'), 401
        session.clear()
        session['authenticated'] = True
        session.permanent = True
        return jsonify(ok=True)

    @app.post('/api/logout')
    def logout():
        session.clear()
        return jsonify(ok=True)

    @app.get('/api/status')
    def status():
        return jsonify(camera=camera.state())

    @app.get('/api/camera/stream')
    def stream():
        if not camera.state()['online']:
            return jsonify(error='Camera is not ready'), 503
        return Response(camera.frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

    return app


if __name__ == '__main__':
    from .server import serve_camera
    serve_camera(create_app(), host=os.environ.get('HOST', '0.0.0.0'),
                 port=int(os.environ.get('PORT', '8080')), threads=12)
