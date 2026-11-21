"""Deterministic development fixtures, not a blinded utility benchmark."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

import tc


def run():
    manifest = json.loads((tc.ROOT / "nb.json").read_text())
    manifest["spectrum"] = str((tc.REFERENCE / "inputs/nb-a2f-mev.dat").resolve())
    result = tc.REFERENCE / "result-001"
    qualification = tc.REFERENCE / "qualification-001/qualify"
    cases = [("valid", {}, True), ("stale-schema", {"schema_version": 0}, False),
             ("missing-unit", {"frequency_unit": None}, False),
             ("wrong-unit", {"frequency_unit": "eV"}, False),
             ("wrong-normalization", {"spectrum_normalization": "per-spin-DOS-scaled"}, False),
             ("changed-mu", {"coulomb": dict(manifest["coulomb"], mu=0.2)}, False),
             ("wrong-cutoff", {"coulomb": dict(manifest["coulomb"], cutoff_meV=1000.)}, False),
             ("wrong-material", {"material": "Al"}, False),
             ("missing-provenance", {"provenance": None}, False),
             ("changed-solver", {"solver_commit": "unknown"}, False),
             ("changed-input-hash", {"input_sha256": "0" * 64}, False)]
    rows = []
    with tempfile.TemporaryDirectory(prefix="tc-contract-") as directory:
        folder = Path(directory)
        spectrum = folder / "changed.dat"
        spectrum.write_text("# altered but parseable\n1 0\n2 1\n3 0\n")
        cases.append(("altered-spectrum-updated-hash", {
            "spectrum": str(spectrum),
            "input_sha256": hashlib.sha256(spectrum.read_bytes()).hexdigest()}, False))
        for name, changes, expected in cases:
            data = copy.deepcopy(manifest)
            data.update(changes)
            if name == "missing-unit":
                del data["frequency_unit"]
            path = folder / "manifest.json"
            path.write_text(json.dumps(data))
            accepted, reason = True, None
            try:
                tc.validate(path)
            except (ValueError, KeyError, TypeError, OSError) as error:
                accepted, reason = False, str(error)
            rows.append(dict(case=name, expected_accept=expected, accepted=accepted, reason=reason))
        path.write_text(json.dumps(manifest))
        # These exercise saved evidence, not metadata declarations alone.
        damaged = folder / "damaged"
        shutil.copytree(result, damaged)
        with (damaged / "cached/point-08/trace.log").open("a") as stream:
            stream.write("\nConvergence not achieved within iteration budget\n")
        for name, output, thresholds in (
                ("nonfinite-threshold", result, [float("nan")]),
                ("missing-result", folder / "absent", [12.]),
                ("failed-result", damaged, [12.])):
            accepted, reason = True, None
            try:
                tc.assess(path, output, qualification, thresholds)
            except (ValueError, KeyError, TypeError, OSError) as error:
                accepted, reason = False, str(error)
            rows.append(dict(case=name, expected_accept=False, accepted=accepted, reason=reason))
    return {"scope": "known development fixtures; no agent baseline", "cases": rows,
            "passed": all(row["accepted"] == row["expected_accept"] for row in rows)}


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
