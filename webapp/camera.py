"""One capture producer, shared JPEG frames, no camera dependency in demo mode."""
import logging
import sys
import threading
import time


class Camera:
    def __init__(self, backend='off', index=0):
        if backend not in {'off', 'usb', 'picamera2'}:
            raise ValueError('CAMERA_BACKEND must be off, usb, or picamera2')
        self.backend, self.index = backend, index
        self.frame, self.updated = None, 0
        self.error = ('Camera disabled. Select usb or picamera2 in the configuration.'
                      if backend == 'off' else 'Starting camera…')
        self.lock = threading.Condition()
        self.closed = threading.Event()
        self.thread = None

    def start(self):
        if self.backend != 'off':
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()

    def _run(self):
        while not self.closed.is_set():
            camera = None
            try:
                import cv2
                if self.backend == 'picamera2':
                    from picamera2 import Picamera2
                    camera = Picamera2()
                    camera.configure(camera.create_video_configuration(
                        main={'size': (640, 480), 'format': 'RGB888'},
                        controls={'FrameRate': 15}))
                    camera.start()
                else:
                    backend = cv2.CAP_DSHOW if sys.platform.startswith('win') else cv2.CAP_ANY
                    camera = cv2.VideoCapture(self.index, backend)
                    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    camera.set(cv2.CAP_PROP_FPS, 15)
                    if not camera.isOpened():
                        raise RuntimeError('Laptop/USB camera could not be opened. Check permissions and close other camera apps.')
                while not self.closed.is_set():
                    if self.backend == 'picamera2':
                        frame = camera.capture_array()
                    else:
                        ok, frame = camera.read()
                        if not ok:
                            raise RuntimeError('Camera disconnected or no frame received')
                    ok, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
                    if not ok:
                        raise RuntimeError('Camera frame encoding failed')
                    with self.lock:
                        self.frame, self.updated, self.error = jpeg.tobytes(), time.monotonic(), None
                        self.lock.notify_all()
                    self.closed.wait(1 / 15)
            except Exception as exc:
                if str(exc)[:200] != self.error:
                    logging.getLogger(__name__).warning('Camera unavailable (%s): %s', self.backend, exc)
                self.error = str(exc)[:200]
                with self.lock:
                    self.frame = None
                    self.lock.notify_all()
            finally:
                if camera:
                    if self.backend == 'picamera2':
                        camera.close()
                    else:
                        camera.release()
            self.closed.wait(3)

    def state(self):
        fresh = self.frame is not None and time.monotonic() - self.updated < 3
        return dict(backend=self.backend, online=fresh,
                    error=self.error if not fresh else None)

    def frames(self):
        last = 0
        while not self.closed.is_set():
            with self.lock:
                self.lock.wait_for(lambda: self.updated != last or self.closed.is_set(), timeout=2)
                frame, stamp = self.frame, self.updated
            if frame and stamp != last:
                yield b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + frame + b'\r\n'
            last = stamp

    def close(self):
        self.closed.set()
        with self.lock:
            self.lock.notify_all()
        if self.thread:
            self.thread.join(timeout=3)
