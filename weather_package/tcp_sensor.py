"""Shared resilient TCP client for sensors served by a Moxa NPort (TCP Server mode)."""
import socket
import time


class ReconnectingLineSocket:
    """Connects to host:port, yields complete text lines, reconnects on any failure.

    Non-blocking from the caller's point of view: poll() returns whatever full
    lines are available right now and never raises on network errors.
    """

    def __init__(self, host, port, logger, retry_max_s=30.0, stale_timeout_s=15.0):
        self.host = host
        self.port = port
        self.log = logger
        self.retry_max_s = retry_max_s
        self.stale_timeout_s = stale_timeout_s
        self.sock = None
        self.buf = b''
        self.next_attempt = 0.0
        self.backoff = 1.0
        self.last_rx = 0.0

    def _connect(self):
        now = time.monotonic()
        if now < self.next_attempt:
            return False
        try:
            s = socket.create_connection((self.host, self.port), timeout=3.0)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            for opt, val in (('TCP_KEEPIDLE', 10), ('TCP_KEEPINTVL', 5), ('TCP_KEEPCNT', 3)):
                if hasattr(socket, opt):
                    s.setsockopt(socket.IPPROTO_TCP, getattr(socket, opt), val)
            s.setblocking(False)
            self.sock = s
            self.buf = b''
            self.backoff = 1.0
            self.last_rx = now
            self.log.info(f'Connected to {self.host}:{self.port}')
            return True
        except OSError as e:
            self.log.warn(f'Connect to {self.host}:{self.port} failed: {e}; '
                          f'retrying in {self.backoff:.0f}s')
            self.next_attempt = now + self.backoff
            self.backoff = min(self.backoff * 2, self.retry_max_s)
            return False

    def _drop(self, reason):
        self.log.warn(f'Connection to {self.host}:{self.port} lost ({reason}); reconnecting')
        self.close()
        self.next_attempt = time.monotonic() + 1.0

    def poll(self):
        if self.sock is None and not self._connect():
            return []
        try:
            while True:
                chunk = self.sock.recv(4096)
                if not chunk:
                    self._drop('closed by peer')
                    return []
                self.buf += chunk
                self.last_rx = time.monotonic()
        except BlockingIOError:
            pass
        except OSError as e:
            self._drop(e)
            return []

        if time.monotonic() - self.last_rx > self.stale_timeout_s:
            self._drop(f'no data for {self.stale_timeout_s:.0f}s')
            return []

        lines = []
        while True:
            idx = min((i for i in (self.buf.find(b'\n'), self.buf.find(b'\r')) if i >= 0),
                      default=-1)
            if idx < 0:
                break
            line, self.buf = self.buf[:idx], self.buf[idx + 1:]
            text = line.decode(errors='replace').strip()
            if text:
                lines.append(text)
        if len(self.buf) > 8192:  # no terminator ever seen; don't grow forever
            self.buf = b''
        return lines

    def close(self):
        if self.sock is not None:
            try:
                self.sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            self.sock.close()
            self.sock = None
