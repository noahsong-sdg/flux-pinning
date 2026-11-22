"""Bounded supervisor for the independently registered linearized study."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import threading
import time
import tomllib

ROOT = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "material"))
    parser.add_argument("--julia", type=Path, required=True)
    parser.add_argument("--depot", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--qualification", type=Path)
    args = parser.parse_args()
    contract = load("contract", ROOT.parent / "decision-contract-v1/tc.py")
    contract.validate(contract.ROOT / "nb.json")
    supervisor = load("owned", ROOT.parent / "portable-kernel/run.py")
    observer = load("observer", ROOT.parent / "isome-reference/run_reference.py")
    reader = load("reader", ROOT / "read_results.py")
    pins = json.loads((ROOT / "SOURCES.json").read_text())
    if not all(supervisor.sha(ROOT / name) == digest for name, digest in pins.items()):
        raise ValueError("Study sources changed")
    if args.phase == "material":
        if args.qualification is None:
            parser.error("Material phase needs qualification")
        prior = json.loads((args.qualification / "PROCESS.json").read_text())
        qualified = tomllib.loads((args.qualification / "QUALIFIED.toml").read_text())
        if (prior.get("accepted") is not True or prior.get("sources") != pins
                or prior.get("phase") != "qualify" or prior.get("returncode") != 0
                or qualified.get("accepted") is not True):
            raise ValueError("Unqualified implementation")
        reader.qualification(args.qualification)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    start = observer.clock()
    seconds = 180 if args.phase == "qualify" else 900
    receipt = {"accepted": False, "phase": args.phase, "sources": pins,
               "limits": {"seconds": seconds, "output_bytes": 64*1024**2,
                          "free_disk_bytes": 1024**3, "memory_enforced": False}}
    observations = {"samples": 0, "peak_sampled_descendant_rss_bytes": None, "errors": []}
    stop = threading.Event()
    monitor = threading.Thread(target=observer.sample_descendants, args=(stop, observations), daemon=True)
    env = dict(os.environ, JULIA_DEPOT_PATH=str(args.depot.resolve()), JULIA_LOAD_PATH="@:@stdlib",
               JULIA_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", JULIA_PKG_OFFLINE="true",
               JULIA_PKG_PRECOMPILE_AUTO="0", GKSwstype="100")
    command = [str(args.julia.resolve()), "--startup-file=no", "--history-file=no", "--compiled-modules=no",
               "--project="+str(contract.REFERENCE / "env"), str(ROOT / "study.jl"), args.phase, str(output)]
    receipt["command"] = command

    def check():
        if observer.clock() >= start+seconds:
            raise TimeoutError("Study deadline")
        if supervisor.disk_bytes(output) > 64*1024**2-65536:
            raise RuntimeError("Output limit")
        if shutil.disk_usage(output).free < 1024**3:
            raise RuntimeError("Disk reserve")

    def cancel(signum, frame):
        raise KeyboardInterrupt("Cancelled")

    handlers = {sig: signal.signal(sig, cancel) for sig in (signal.SIGINT, signal.SIGTERM)}
    monitor.start()
    try:
        check()
        with (output / "console.log").open("xb") as log:
            child = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            receipt["pid"] = child.pid
            try:
                while True:
                    check()
                    if os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None:
                        break
                    time.sleep(.05)
            finally:
                receipt["cleanup"] = supervisor.stop_owned(child)
            receipt["returncode"] = child.returncode
            if child.returncode:
                raise subprocess.CalledProcessError(child.returncode, command)
        check()
        audit = reader.qualification(output) if args.phase == "qualify" else reader.material(output)
        (output / "AUDIT.json").write_text(json.dumps(audit, indent=2)+"\n")
        receipt["accepted"] = True
    except BaseException as error:
        receipt["failure"] = repr(error)
        raise
    finally:
        stop.set()
        monitor.join(timeout=3)
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
        receipt.update(wall_seconds=observer.clock()-start, advisory_memory=observations)
        (output / "PROCESS.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
