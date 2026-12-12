"""Release camera streams before Waitress waits for its workers to exit."""
import signal


def serve_camera(app, host, port, threads=8):
    from waitress import serve

    camera = app.extensions['camera']
    stopping = False
    previous_handlers = {}

    def stop(signum, frame):
        nonlocal stopping
        if stopping:
            return
        stopping = True
        # MJPEG requests are long lived. End them before Waitress tries to
        # join the request workers, rather than waiting for serve() to return.
        camera.close()
        raise KeyboardInterrupt

    try:
        for signum in (signal.SIGINT, signal.SIGTERM):
            previous_handlers[signum] = signal.getsignal(signum)
            signal.signal(signum, stop)
        try:
            serve(app, host=host, port=port, threads=threads)
        except KeyboardInterrupt:
            pass
    finally:
        camera.close()
        for signum, handler in previous_handlers.items():
            signal.signal(signum, handler)
    print('Camera server stopped.', flush=True)
