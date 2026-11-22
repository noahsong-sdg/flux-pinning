"""Structural and declared-unit admission; no physical validation or Tc calculation."""
import argparse
import hashlib
import json
import math
from pathlib import Path

FORMATS = {
    "qe-ry": ("Frequency[Ry], a2F", "Ry", 13605.662285137),
    "ke-thz": ("E (THz)", "THz", 4.13566553853599),
}


def admit(manifest):
    manifest = Path(manifest)
    data = json.loads(manifest.read_text())
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise ValueError("Unsupported manifest version")
    if not isinstance(data.get("source_url"),str) or not data["source_url"].startswith("https://"):
        raise ValueError("Missing declared source URL")
    if data.get("normalization") != "lambda=2 integral alpha2F(Omega)/Omega dOmega; amplitude unchanged":
        raise ValueError("Unsupported or missing normalization declaration")
    if data.get("negative_policy") not in ("reject", "clip"):
        raise ValueError("Missing explicit negative policy")
    header,unit,factor = FORMATS[data["format"]]
    if data.get("energy_unit") != unit:
        raise ValueError("Declared format/unit mismatch")
    path = manifest.parent / data["spectrum"]
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != data["sha256"]:
        raise ValueError("Input hash mismatch")
    lines = raw.decode().splitlines()
    if not lines or header not in lines[0]:
        raise ValueError("Header contradicts declared format")
    if data["format"] == "ke-thz" and ("a^2F" not in lines[0] or "PhDOS" not in lines[0]):
        raise ValueError("THz column identity")
    values = []
    negatives = 0
    for line in lines[1:]:
        if not line.strip(): continue
        row = [float(token) for token in line.split()]
        if len(row)<2 or not all(math.isfinite(x) for x in row):
            raise ValueError("Malformed or nonfinite numeric row")
        energy,alpha = row[:2]
        if not math.isfinite(energy*factor):
            raise ValueError("Energy conversion overflow")
        if energy<0 or values and energy*factor<=values[-1][0]:
            raise ValueError("Energy grid must be nonnegative and strictly increasing")
        if energy==0 and alpha!=0:
            raise ValueError("Nonzero alpha2F at zero energy")
        if alpha<0:
            negatives += 1
            if data["negative_policy"] == "reject":
                raise ValueError("Negative alpha2F without clipping permission")
            alpha = 0.
        values.append((energy*factor,alpha))
    if len(values)<2 or not any(alpha>0 for _,alpha in values):
        raise ValueError("Insufficient nonzero spectral support")
    return {"status":"structure-and-declared-units-admitted", "rows":len(values),
            "sha256":data["sha256"], "energy_range_meV":[values[0][0],values[-1][0]],
            "axis_conversion_factor":factor, "amplitude_conversion_factor":1,
            "negative_ordinates_clipped":negatives, "source_url":data["source_url"],
            "limits":["Upstream normalization is declared, not independently certified",
                      "No physical validity, Tc prediction, or experimental accuracy established"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    args=parser.parse_args()
    try:
        result=admit(args.manifest)
    except (OSError,ValueError,KeyError,TypeError) as error:
        print(json.dumps({"status":"refused","reason":str(error)}))
        raise SystemExit(2)
    print(json.dumps(result,indent=2,allow_nan=False))
