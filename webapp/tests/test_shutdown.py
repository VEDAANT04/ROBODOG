import contextlib
import io
import signal
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from webapp.camera import Camera
from webapp.server import serve_camera


class ShutdownTests(unittest.TestCase):
    def test_ctrl_c_closes_active_stream_and_restores_handlers(self):
        camera = Camera('off')
        app = SimpleNamespace(extensions={'camera': camera})
        entered = threading.Event()
        finished = threading.Event()

        def consume():
            entered.set()
            for _ in camera.frames():
                pass
            finished.set()

        worker = threading.Thread(target=consume, daemon=True)
        worker.start()
        self.assertTrue(entered.wait(1))
        old_handler = signal.getsignal(signal.SIGINT)

        def run(*args, **kwargs):
            signal.getsignal(signal.SIGINT)(signal.SIGINT, None)

        output = io.StringIO()
        with patch('waitress.serve', side_effect=run), contextlib.redirect_stdout(output):
            serve_camera(app, '127.0.0.1', 8082)
        self.assertTrue(finished.wait(1), 'Active MJPEG stream did not finish')
        self.assertTrue(camera.closed.is_set())
        self.assertEqual(signal.getsignal(signal.SIGINT), old_handler)
        self.assertIn('Camera server stopped.', output.getvalue())

    def test_repeated_ctrl_c_does_not_interrupt_shutdown(self):
        camera = Camera('off')
        app = SimpleNamespace(extensions={'camera': camera})

        def run(*args, **kwargs):
            handler = signal.getsignal(signal.SIGINT)
            with self.assertRaises(KeyboardInterrupt):
                handler(signal.SIGINT, None)
            # Simulate another Ctrl+C while the server is finishing shutdown.
            handler(signal.SIGINT, None)

        with patch('waitress.serve', side_effect=run), contextlib.redirect_stdout(io.StringIO()):
            serve_camera(app, '127.0.0.1', 8082)
        self.assertTrue(camera.closed.is_set())


if __name__ == '__main__':
    unittest.main()
