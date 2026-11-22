"""Evaluate the five preregistered public inputs; no solver execution."""
import json
from pathlib import Path
import tempfile
import time

from admit import admit

ROOT=Path(__file__).resolve().parent


def evaluate():
    start=time.monotonic()
    cases={name:admit(ROOT/path) for name,path in json.loads((ROOT/"EVALUATION_INPUTS.json").read_text()).items()}
    manifest=json.loads((ROOT/"SOC-Pb.json").read_text())
    manifest["spectrum"]=str((ROOT/manifest["spectrum"]).resolve())
    manifest["negative_policy"]="reject"
    reason=None
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/"reject.json";path.write_text(json.dumps(manifest))
        try:
            admit(path)
        except ValueError as error:
            reason=str(error)
    if reason!="Negative alpha2F without clipping permission":
        raise ValueError("Pb refusal control failed")
    return {"scope":"file-format and declared-unit admission, no Tc or physical validity claim",
            "cases":cases,"Pb_without_clipping_refused":True,"Pb_refusal_reason":reason,
            "wall_seconds":time.monotonic()-start}


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
