#!/usr/bin/env python3
"""Read-only cost reconstruction for the laptop SCDFT benchmark."""

from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "benchmarks/isome-sctk-broader-v1/laptop-study-v1/nb-attribution-resume-v1"
FACTS = ROOT / "benchmarks/isome-sctk-broader-v1/remaining-native-prereg-candidates-v1"


def load(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def orders_of_magnitude(value: float, target: float) -> float:
    if value <= 0 or target <= 0:
        raise ValueError("cost and target must be positive")
    return max(0.0, math.log10(value / target))


def amdahl_speedup(fraction: float, local_speedup: float) -> float:
    if not 0 <= fraction <= 1 or local_speedup < 1:
        raise ValueError("invalid Amdahl parameters")
    return 1.0 / ((1.0 - fraction) + fraction / local_speedup)


def reconstruct() -> dict[str, Any]:
    stage_rows = []
    for stage in range(29, 38):
        path = EVIDENCE / f"STAGE{stage:04d}_INDEPENDENT_READBACK.json"
        row = load(path)
        stage_rows.append(
            {
                "stage": stage,
                "host_elapsed_s": row["host_elapsed_s"],
                "peak_bytes": row["family_peak_bytes"],
                "residual": row["reader"]["full_residual"],
                "accepted_start": row["reader"]["accepted"],
                "sha256": sha256(path),
            }
        )

    action_rows = [row for row in stage_rows if row["host_elapsed_s"] > 300]
    training = [row for row in stage_rows if 29 <= row["stage"] <= 32]
    temporal_holdout = [row for row in stage_rows if 34 <= row["stage"] <= 36]
    predicted_action_s = statistics.median(row["host_elapsed_s"] for row in training)
    holdout_errors = [
        abs(row["host_elapsed_s"] - predicted_action_s) / row["host_elapsed_s"]
        for row in temporal_holdout
    ]
    point_path = EVIDENCE / "INDEPENDENT_PAIRED_POINT_4K_001.json"
    point = load(point_path)
    point_hours = point["canonical_HOST_charge_s"] / 3600.0
    remaining_sets = 13
    point_scenarios = {"lean": 10, "expected": 16, "registered_worst": 48}
    programme = {
        name: {
            "remaining_points": remaining_sets * points,
            "nb_equivalent_hours": remaining_sets * points * point_hours,
            "orders_over_200_hours": orders_of_magnitude(
                remaining_sets * points * point_hours, 200.0
            ),
        }
        for name, points in point_scenarios.items()
    }

    material_facts = {}
    nb_work_proxy = None
    for path in sorted(FACTS.glob("*SOURCE_FACTS_CANDIDATE_001.json")):
        fact = load(path)
        dimensions = fact["dimensions"]
        proxy = dimensions["bands"] * dimensions["k"]
        if fact["material"] == "Nb":
            nb_work_proxy = proxy
        material_facts[fact["material"]] = {
            "bands": dimensions["bands"],
            "k": dimensions["k"],
            "q": dimensions["q"],
            "nx": fact["historical"]["nx"],
            "nmf": fact["historical"]["nmf"],
            "input_bytes": sum(
                item["listed_bytes"] for item in fact["required_files"].values()
            ),
            "state_proxy": proxy,
            "source_sha256": sha256(path),
        }
    assert nb_work_proxy is not None
    for values in material_facts.values():
        values["state_proxy_vs_nb"] = values["state_proxy"] / nb_work_proxy
        values["pair_proxy_vs_nb"] = values["state_proxy_vs_nb"] ** 2

    map_speedup = 7.430363 / 0.001079
    amdahl = {
        str(fraction): amdahl_speedup(fraction, map_speedup)
        for fraction in (0.1, 0.5, 0.9, 0.99, 0.999)
    }

    return {
        "schema": "scdft-laptop-optimization-frontier-v1",
        "status": "evidence_bounded_feasibility_complete",
        "hardware": {
            "model": "Apple M5",
            "logical_cpus": 10,
            "memory_bytes": 34359738368,
            "os": "macOS 26.6.2 (25G83)",
        },
        "accepted_nb_d4_anchor": {
            "host_charge_s": point["canonical_HOST_charge_s"],
            "hours": point_hours,
            "cold_apply_steps": point["arms"]["cold"]["apply_steps"],
            "informed_apply_steps": point["arms"]["informed"]["apply_steps"],
            "rotations": sum(arm["rotations"] for arm in point["arms"].values()),
            "sha256": sha256(point_path),
        },
        "observed_stage_29_37": {
            "rows": stage_rows,
            "native_action_count": len(action_rows),
            "median_host_s": statistics.median(
                row["host_elapsed_s"] for row in action_rows
            ),
            "range_host_s": [
                min(row["host_elapsed_s"] for row in action_rows),
                max(row["host_elapsed_s"] for row in action_rows),
            ],
            "peak_bytes": max(row["peak_bytes"] for row in stage_rows),
        },
        "temporal_holdout_validation": {
            "method": "median stages 29-32 predicts later native stages 34-36",
            "prospectively_frozen": False,
            "predicted_host_s": predicted_action_s,
            "actual_host_s": [row["host_elapsed_s"] for row in temporal_holdout],
            "absolute_percentage_errors": holdout_errors,
            "max_absolute_percentage_error": max(holdout_errors),
            "interpretation": (
                "Retrospective temporal validation supports a stable Nb action-time "
                "anchor; it is not a prospective material-scaling validation."
            ),
        },
        "remaining_programme_nb_equivalent": programme,
        "material_scaling_proxies_not_runtime_predictions": material_facts,
        "optimization_evidence": {
            "block_width_8_native_wall_s": 782.83,
            "block_width_16_native_wall_s": 835.84,
            "two_x_width_throughput_gain": 2 * 782.83 / 835.84,
            "four_worker_al_gain_range": [2.041065, 2.127935],
            "geometry_map_local_speedup": map_speedup,
            "geometry_map_amdahl_total_speedup": amdahl,
            "geometry_fraction_measured": False,
            "kernel_low_rank_measured": False,
            "qualified_end_to_end_speedup_over_current_nb": 1.0,
        },
        "decision": {
            "within_3_to_4_oom_research_envelope": True,
            "reason": (
                "The Nb-equivalent full-programme gap to 200 laptop-hours is "
                "0.62 to 1.31 orders of magnitude before unmeasured material scaling."
            ),
            "thousandfold_speedup_supported": False,
            "strongest_credible_target": (
                "Profile-guided exact pair-geometry reuse plus a qualified parallel "
                "tile backend and certified reduction in operator actions."
            ),
            "next_gate": (
                "Measure build_tile, slab expansion, kernel, BLAS, and I/O fractions "
                "on one bounded saved-state action, then freeze a holdout prediction."
            ),
        },
    }


if __name__ == "__main__":
    print(json.dumps(reconstruct(), indent=2, sort_keys=True))

