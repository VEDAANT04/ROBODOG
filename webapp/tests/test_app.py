import time
import unittest
from webapp.app import create_app


class CameraViewerTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(dict(TESTING=True, SECRET_KEY='test',
            ACCESS_TOKEN='private-camera-passphrase', CAMERA_BACKEND='off', START_CAMERA=False))
        self.client = self.app.test_client()

    def tearDown(self):
        self.app.extensions['camera'].close()

    def login(self):
        self.assertEqual(self.client.post('/api/login', json={'token':'private-camera-passphrase'}).status_code, 200)

    def test_camera_requires_login_and_logout_ends_session(self):
        self.assertEqual(self.client.get('/api/camera/stream').status_code, 401)
        self.assertEqual(self.client.post('/api/login', json={'token':'bad'}).status_code, 401)
        self.login()
        self.assertTrue(self.client.get('/api/session').json['authenticated'])
        self.client.post('/api/logout', json={})
        self.assertEqual(self.client.get('/api/status').status_code, 401)

    def test_unavailable_and_stale_camera(self):
        self.login()
        self.assertFalse(self.client.get('/api/status').json['camera']['online'])
        self.assertEqual(self.client.get('/api/camera/stream').status_code, 503)
        camera = self.app.extensions['camera']
        camera.frame, camera.updated = b'jpeg', time.monotonic() - 5
        self.assertFalse(self.client.get('/api/status').json['camera']['online'])
        self.assertEqual(self.client.get('/api/camera/stream').status_code, 503)

    def test_authenticated_stream_returns_camera_frame(self):
        self.login()
        camera = self.app.extensions['camera']
        camera.frame, camera.updated = b'jpeg-frame', time.monotonic()
        self.assertTrue(self.client.get('/api/status').json['camera']['online'])
        response = self.client.get('/api/camera/stream', buffered=False)
        try:
            self.assertEqual(response.status_code, 200)
            self.assertIn('multipart/x-mixed-replace', response.content_type)
            self.assertIn(b'jpeg-frame', next(response.response))
        finally:
            response.close()

    def test_extras_removed(self):
        self.login()
        for path in ['/api/chat', '/api/reports', '/api/camera/snapshot', '/api/move']:
            self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(set(self.client.get('/api/status').json), {'camera'})

    def test_login_rejects_cross_site_and_limits_attempts(self):
        self.assertEqual(self.client.post('/api/login', data='token=x').status_code, 415)
        self.assertEqual(self.client.post('/api/login', json={}, headers={'Origin':'https://other.example'}).status_code, 403)
        for _ in range(10):
            self.client.post('/api/login', json={'token':'wrong'})
        self.assertEqual(self.client.post('/api/login', json={'token':'wrong'}).status_code, 429)


if __name__ == '__main__':
    unittest.main()
