import math
import unittest

import analyze


class AnalysisTests(unittest.TestCase):
    def test_orders_of_magnitude(self):
        self.assertEqual(analyze.orders_of_magnitude(1000, 1), 3)
        self.assertEqual(analyze.orders_of_magnitude(1, 1000), 0)
        with self.assertRaises(ValueError):
            analyze.orders_of_magnitude(0, 1)

    def test_amdahl_boundary(self):
        self.assertEqual(analyze.amdahl_speedup(0, 1000), 1)
        self.assertEqual(analyze.amdahl_speedup(1, 1000), 1000)
        self.assertAlmostEqual(analyze.amdahl_speedup(0.9, 1000), 9.9108, places=3)

    def test_reconstruction_invariants(self):
        result = analyze.reconstruct()
        anchor = result["accepted_nb_d4_anchor"]
        self.assertEqual(anchor["host_charge_s"], 23303)
        self.assertEqual(anchor["cold_apply_steps"], 14)
        self.assertEqual(anchor["informed_apply_steps"], 10)
        observed = result["observed_stage_29_37"]
        self.assertEqual(observed["native_action_count"], 7)
        self.assertTrue(749 <= observed["median_host_s"] <= 778)
        programme = result["remaining_programme_nb_equivalent"]
        self.assertEqual(programme["lean"]["remaining_points"], 130)
        self.assertEqual(programme["registered_worst"]["remaining_points"], 624)
        self.assertLess(programme["registered_worst"]["orders_over_200_hours"], 2)
        self.assertTrue(result["decision"]["within_3_to_4_oom_research_envelope"])
        self.assertFalse(result["decision"]["thousandfold_speedup_supported"])
        holdout = result["temporal_holdout_validation"]
        self.assertFalse(holdout["prospectively_frozen"])
        self.assertLess(holdout["max_absolute_percentage_error"], 0.04)

    def test_material_proxies_are_finite(self):
        facts = analyze.reconstruct()["material_scaling_proxies_not_runtime_predictions"]
        self.assertEqual(facts["Nb"]["pair_proxy_vs_nb"], 1)
        self.assertGreater(facts["V3Si"]["pair_proxy_vs_nb"], 1)
        self.assertTrue(all(math.isfinite(v["pair_proxy_vs_nb"]) for v in facts.values()))


if __name__ == "__main__":
    unittest.main()

