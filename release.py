"""Release task: print the architecture and exit 0 (non-zero on EXPECTED_ARCH mismatch)."""

import json

import archinfo

if __name__ == "__main__":
    archinfo.check_expected_arch()
    print("release " + json.dumps(archinfo.info() | {"process": "release"}), flush=True)
