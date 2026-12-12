"""Run with Node + tsx installed. Uses a disposable loopback farm, never the player DB."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time
from urllib.request import Request, urlopen

ENTRY = Path(__file__).with_name("local-eggs.ts")


@contextmanager
def server(file):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        base = "http://127.0.0.1:" + str(sock.getsockname()[1])
    env = dict(os.environ, VAC_P2_WORK_FIXTURE="chapter2", VAC_P2_CHAPTER2_SAVE=str(file),
               VAC_P2_EGGS_PORT=base.rsplit(":", 1)[1])
    proc = subprocess.Popen(["node", "--import", "tsx", str(ENTRY)], cwd=ENTRY.parents[4], env=env)

    def call(job=None):
        data = json.dumps({"id": job, "confirmed": True}).encode() if job else None
        with urlopen(Request(base + ("/work/run" if job else "/work"), data=data), timeout=10) as res:
            return json.load(res)

    try:
        for _ in range(150):
            if proc.poll() is not None:
                raise RuntimeError("Dispatcher stopped")
            try:
                call()
                break
            except OSError:
                time.sleep(0.1)
        else:
            raise TimeoutError("Dispatcher not ready")
        yield call
    finally:
        if proc.poll() is None:
            proc.terminate()
        proc.wait(timeout=10)


def verify(file):
    with server(file) as call:
        for job in ["repair:HOUSE", "path:EMP", "water:P6_7", "harvest:P5_7", "chapter:1",
                    "plant:P7_7:CROP_01", "dredge"]:
            assert call(job)["ok"], job
        assert call()["chapter2"]["done"] == 1
    with server(file) as call:
        assert call()["chapter2"]["done"] == 1
        assert not call("chapter:2")["ok"]
        assert call("mud:P7_7")["ok"]
        before = call("path:2:PRAG")
        assert before["ok"]
    with server(file) as call:
        assert call()["chapter2"]["choice"] == "PRAG"
        with ThreadPoolExecutor(2) as pool:
            replies = list(pool.map(call, ["chapter:2", "chapter:2"]))
        assert sum(r["ok"] for r in replies) == 1
        after = call()
        assert after["gold"] == before["gold"] + 1250
        assert after["gems"] == before["gems"] + 20
        assert after["claimed"] == [1, 2]
    paid = file.read_bytes()
    with server(file) as call:
        assert call() == after
        assert not call("chapter:2")["ok"]
        assert file.read_bytes() == paid
    print("PASS: three restarts, two simultaneous requests, one reward, unchanged replay")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        verify(Path(directory) / "trial.json")
