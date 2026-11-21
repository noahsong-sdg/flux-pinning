"""Checked CLI for the qualified Nb scalar profile; Python 3.11+, no dependencies."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import signal
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT.parent / "current-scalar-v1"
INPUT_SHA = "c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3"
PROFILE = {
    "schema_version": 1,
    "material": "Nb",
    "model": "isotropic-constant-DOS-scalar-Coulomb",
    "solver_commit": "9a203166ac1f65973545c58b10f42a86d5cd46ad",
    "frequency_unit": "meV",
    "spectrum_normalization": "released-unscaled-alpha2F",
    "coulomb": {"convention": "bare-mu-native-Morel-Anderson-conversion",
                "mu": 0.3, "electronic_scale_meV": 10000.0, "cutoff_meV": 9000.0},
    "numerics": {"gap_threshold_meV": 0.01, "relative_iteration_tolerance": 1e-5,
                 "iteration_cap": 100000, "minimum_iterations": 15,
                 "coulomb_ramp_iterations": 10, "sparse_threshold_K": 2.0},
}


def load_reader():
    spec = importlib.util.spec_from_file_location("qualified_nb_reader", REFERENCE / "read_results.py")
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    return reader


def validate(manifest):
    """Validate one qualified profile, not arbitrary self-described physical inputs."""
    manifest = Path(manifest).resolve()
    data = json.loads(manifest.read_text())
    for key, expected in PROFILE.items():
        if key not in data or type(data[key]) is not type(expected) or data[key] != expected:
            raise ValueError("Unsupported or missing profile field: " + key)
    provenance = data.get("provenance")
    if not isinstance(provenance, dict) or not provenance.get("record") or not provenance.get("local_trace"):
        raise ValueError("Missing provenance")
    if data.get("input_sha256") != INPUT_SHA:
        raise ValueError("Unqualified input identity")
    spectrum = manifest.parent / data["spectrum"]
    if hashlib.sha256(spectrum.read_bytes()).hexdigest() != INPUT_SHA:
        raise ValueError("Spectrum bytes differ from qualified input")
    # Execution uses the immutable reference input, not an arbitrary manifest path.
    if hashlib.sha256((REFERENCE / "inputs/nb-a2f-mev.dat").read_bytes()).hexdigest() != INPUT_SHA:
        raise ValueError("Execution input changed")
    reader = load_reader()
    pins = json.loads((REFERENCE / "SOURCES.json").read_text())
    if not all(reader.sha(REFERENCE / path) == digest for path, digest in pins.items()):
        raise ValueError("Reference source changed")
    return data


def assess(manifest, output, qualification, thresholds):
    data = validate(manifest)
    if not thresholds or any(isinstance(t, bool) or not isinstance(t, (int, float))
                             or not math.isfinite(t) or t < 0 for t in thresholds):
        raise ValueError("Thresholds must be finite nonnegative temperatures")
    reader = load_reader()
    receipt = json.loads((Path(output) / "RESULT.json").read_text())
    pins = json.loads((REFERENCE / "SOURCES.json").read_text())
    if (receipt.get("accepted") is not True or receipt.get("phase") != "benchmark"
            or receipt.get("sources") != pins):
        raise ValueError("Invalid outer completion receipt")
    audit = reader.inspect(Path(output).resolve(), Path(qualification).resolve())
    low, high = audit["bracket_K"]
    processes = [json.loads((Path(output) / arm / "PROCESS.json").read_text())
                 for arm in ("original", "cached")]
    if receipt.get("arms") != processes:
        raise ValueError("Outer and arm receipts differ")
    return {
        "schema_version": 1, "status": "checked-operational-bracket",
        "material": data["material"], "model": data["model"],
        "input_sha256": INPUT_SHA, "coulomb": data["coulomb"],
        "solver_commit": data["solver_commit"], "bracket_K": [low, high],
        "decisions": [{"threshold_K": t, "status": "above" if low > t else
                       "below" if high < t else "unresolved"} for t in thresholds],
        "cost": [{"arm": arm, "wall_seconds": receipt["wall_seconds"],
                  "memory_observation": receipt["advisory_memory"]}
                 for arm, receipt in zip(("original", "cached"), processes)],
        "evidence": {"result": str(Path(output).resolve()),
                     "qualification": str(Path(qualification).resolve())},
        "limits": ["Not an experimental uncertainty interval",
                   "No independent physical accuracy validation",
                   "Full nonlinear vectors were not saved",
                   "One qualified input; not a generic materials predictor",
                   "Input identity does not independently certify author normalization"],
    }


def run_controller(command):
    """Forward cancellation to the bounded controller and wait for its cleanup."""
    child = None
    cancelled = []

    def forward(signum, frame):
        cancelled.append(signum)
        if child is not None and child.poll() is None:
            child.send_signal(signum)

    handlers = {sig: signal.signal(sig, forward) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        child = subprocess.Popen(command, stdout=sys.stderr, start_new_session=True)
        if cancelled:
            child.send_signal(cancelled[-1])
        code = child.wait()
    finally:
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
    if cancelled:
        raise ValueError("Cancelled; controller cleanup completed")
    if code:
        raise subprocess.CalledProcessError(code, command)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("validate", "assess", "run"))
    parser.add_argument("--manifest", type=Path, default=ROOT / "nb.json")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--qualification", type=Path, default=REFERENCE / "qualification-001/qualify")
    parser.add_argument("--threshold", type=float, action="append")
    parser.add_argument("--julia", type=Path)
    parser.add_argument("--depot", type=Path)
    args = parser.parse_args()
    try:
        validate(args.manifest)
        if args.action == "validate":
            result = {"status": "qualified-input", "profile": PROFILE}
        else:
            if args.output is None or not args.threshold:
                parser.error("--output and --threshold are required")
            # Validate thresholds before any expensive work.
            if any(not math.isfinite(t) or t < 0 for t in args.threshold):
                raise ValueError("Invalid threshold")
            if args.action == "run":
                if args.julia is None or args.depot is None:
                    parser.error("run requires --julia and --depot")
                run_controller([sys.executable, str(REFERENCE / "run.py"), "--phase", "benchmark",
                                "--julia", str(args.julia), "--depot", str(args.depot),
                                "--output", str(args.output.resolve()),
                                "--qualification", str(args.qualification.resolve())])
            result = assess(args.manifest, args.output, args.qualification, args.threshold)
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        print(json.dumps({"status": "refused", "reason": str(error)}))
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
