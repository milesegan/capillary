"""Compare Capillary binaries on identical loopback swarms (macOS, Python 3).

Run python3 dev/bench_swarm.py /path/to/baseline /path/to/adaptive
Each run has a fresh private tracker and up to 20 peers. Rates are per connection.
"""
import argparse
import hashlib
import os
import pathlib
import resource
import select
import signal
import socket
import struct
import subprocess
import tempfile
import threading
import time
from contextlib import ExitStack

HOST = "127.0.0.1"
MIB = 1024 * 1024
PIECE = 256 * 1024
# Download size in MiB, and MiB/s per connection.
PROFILES = {
    "slow": (32, 0.5),
    "fast": (64, 8),
    # Later connections are faster than the first few.
    "mixed": (32, 0.5),
    # All peers share one speed limit.
    "shared": (32, 4),
    # Most peers disconnect partway through and accept reconnections.
    "churn": (16, 1),
    # The only peer disconnects once, so the client must reconnect.
    "outage": (4, 1),
    # Later connections wait before unchoking, and every peer chokes now and then.
    "choke": (32, 0.5),
    # One peer is far slower than the rest.
    "tail": (8, 4),
    # One peer stops answering halfway through a piece.
    "stall": (8, 4),
    # Some peers accept a connection and never answer.
    "silent": (8, 4),
    # One peer sends bad data.
    "corrupt": (8, 1),
}


def read(conn, size):
    data = conn.recv(size, socket.MSG_WAITALL)
    if len(data) != size:
        raise EOFError
    return data


def drain(conn, seconds):
    """Discard requests while choking, as real clients do."""
    end = time.monotonic() + seconds
    while (left := end - time.monotonic()) > 0:
        if select.select([conn], [], [], left)[0]:
            read(conn, struct.unpack("!I", read(conn, 4))[0])


def run(binary, profile):
    size, speed = PROFILES[profile]
    pieces = [bytes([i]) * PIECE for i in range(size * MIB // PIECE)]
    hashes = b"".join(hashlib.sha1(p).digest() for p in pieces)
    info = (b"d6:lengthi%de4:name4:test12:piece lengthi%de6:pieces%d:" %
            (size * MIB, PIECE, len(hashes)) + hashes + b"7:privatei1ee")
    peer_count = {"churn": 4, "outage": 1, "choke": 8, "tail": 4, "stall": 4, "silent": 8, "corrupt": 4}.get(profile, 20)
    lock = threading.Lock()
    active = peak = started = greeted = wasted = 0
    served = set()
    shared_deadline = 0.0
    samples = []
    stop = threading.Event()

    def seed(conn, mute):
        nonlocal active, peak, started, greeted, wasted, shared_deadline
        streaming = False
        with conn:
            try:
                if mute:
                    stop.wait()
                    return
                hello = read(conn, 68)
                conn.sendall(hello[:48] + b"-BM0001-123456789012" + struct.pack("!IB", 1 + (len(pieces) + 7) // 8, 5)
                             + b"\xff" * ((len(pieces) + 7) // 8))
                with lock:
                    greeted += 1
                    # Allow for metadata probes that lose the race and reconnect.
                    late = profile == "choke" and greeted > 4
                if late:
                    drain(conn, 15)
                conn.sendall(struct.pack("!IB", 1, 1))
                while True:
                    msg = read(conn, struct.unpack("!I", read(conn, 4))[0])
                    if msg[:1] != b"\x06":
                        continue
                    if not streaming:
                        streaming = True
                        with lock:
                            started += 1
                            drop = ((profile == "churn" and 2 <= started <= peer_count)
                                    or (profile == "outage" and started == 1))
                            sent = 0
                            active += 1
                            peak = max(peak, active)
                            # Make later candidates faster regardless of tracker shuffle.
                            rate = 4 if profile == "mixed" and started > 4 else speed
                            if profile == "tail" and started == 2:
                                rate = 1 / 64
                            corrupt = profile == "corrupt" and started == 2
                            stalls = profile == "stall" and started == 2
                        deadline = time.monotonic()
                    index, offset, length = struct.unpack("!III", msg[1:])
                    if stalls and sent >= PIECE // 2:
                        continue
                    with lock:
                        if profile == "shared":
                            deadline = shared_deadline
                        deadline = max(deadline, time.monotonic() - .005) + length / (rate * MIB)
                        if profile == "shared":
                            shared_deadline = deadline
                        samples.append(active)
                    time.sleep(max(0, deadline - time.monotonic()))
                    block = b"\xff" * length if corrupt else pieces[index][offset:offset + length]
                    conn.sendall(struct.pack("!IBII", length + 9, 7, index, offset) + block)
                    sent += length
                    with lock:
                        wasted += length if (index, offset) in served else 0
                        served.add((index, offset))
                    if profile == "choke" and sent % (2 * MIB) == 0:
                        conn.sendall(struct.pack("!IB", 1, 0))
                        drain(conn, 1)
                        conn.sendall(struct.pack("!IB", 1, 1))
                    if drop and sent >= MIB:
                        return
            except (EOFError, OSError):
                pass
            finally:
                if streaming:
                    with lock:
                        active -= 1

    def accept(listener, mute):
        while not stop.is_set():
            try:
                conn, _ = listener.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            threading.Thread(target=seed, args=(conn, mute), daemon=True).start()

    def announce():
        for payload in (struct.pack("!Q", 42), struct.pack("!III", 900, 0, peer_count) + peers):
            packet, addr = tracker.recvfrom(2048)
            tracker.sendto(packet[8:16] + payload, addr)

    with ExitStack() as stack:
        folder = pathlib.Path(stack.enter_context(tempfile.TemporaryDirectory()))
        tracker = stack.enter_context(socket.socket(type=socket.SOCK_DGRAM))
        tracker.bind((HOST, 0))
        peers = b""
        for number in range(peer_count):
            listener = stack.enter_context(socket.socket())
            listener.bind((HOST, 0))
            listener.listen()
            listener.settimeout(.2)
            peers += socket.inet_aton(HOST) + struct.pack("!H", listener.getsockname()[1])
            threading.Thread(target=accept, args=(listener, profile == "silent" and number >= 4), daemon=True).start()
        threading.Thread(target=announce, daemon=True).start()
        url = f"udp://{HOST}:{tracker.getsockname()[1]}/".encode()
        (folder / "test.torrent").write_bytes(b"d8:announce%d:" % len(url) + url + b"4:info" + info + b"e")
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        start = time.monotonic()
        with subprocess.Popen(["/usr/bin/time", "-l", str(binary.resolve()), "test.torrent"],
                              cwd=folder, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                              text=True, start_new_session=True) as result:
            try:
                _, stderr = result.communicate(timeout=90)
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                # The timing wrapper and client must both stop before cleanup.
                try:
                    os.killpg(result.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                raise
        elapsed = time.monotonic() - start
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        stop.set()
        if result.returncode:
            raise RuntimeError(stderr)
        rss = next(int(line.split()[0]) for line in stderr.splitlines()
                   if "maximum resident set size" in line)
        cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
        with (folder / "test").open("rb") as output:
            for piece in pieces:
                if output.read(PIECE) != piece:
                    raise ValueError("incorrect output")
            if output.read(1):
                raise ValueError("extra output")
        print(f"{binary.name},{profile},{elapsed:.3f},{size / elapsed:.2f},{peak},{samples[3*len(samples)//4]},{rss / MIB:.2f},{cpu:.3f},{wasted / MIB:.2f}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", nargs="+", type=pathlib.Path)
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--profile", choices=PROFILES)
    args = parser.parse_args()
    print("binary,profile,seconds,MiB/s,peak_payload_peers,peers_at_75pct_requests,peak_RSS_MiB,cpu_seconds,repeated_MiB", flush=True)
    for iteration in range(args.runs):
        for name in ([args.profile] if args.profile else PROFILES):
            for client in (args.binary if iteration % 2 == 0 else reversed(args.binary)):
                run(client, name)
