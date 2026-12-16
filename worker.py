"""Worker: log the architecture every INTERVAL seconds."""

import json
import os
import time

import archinfo

INTERVAL = int(os.environ.get("WORKER_INTERVAL", "60"))

if __name__ == "__main__":
    archinfo.check_expected_arch()
    while True:
        print("worker " + json.dumps(archinfo.info() | {"process": "worker"}), flush=True)
        time.sleep(INTERVAL)
