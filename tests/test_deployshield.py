import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from decision import evaluate
from impact import analyze_impact
from intelligent_decision import intelligent_evaluate


GRAPH = {
    "gateway": ["orders"],
    "orders": ["payments", "inventory"],
    "payments": [],
    "inventory": []
}


class DeploymentDecisionTests(unittest.TestCase):

    @patch("decision.time.sleep")
    @patch("decision.probe")
    def test_healthy_release_promotes(self, probe, sleep):
        probe.return_value = {"success": True}
        self.assertEqual(evaluate(3)["decision"], "PROMOTE")

    @patch("decision.time.sleep")
    @patch("decision.probe")
    def test_candidate_failure_rolls_back(self, probe, sleep):
        probe.side_effect = [
            {"success": True},
            {"success": False}
        ] * 3

        self.assertEqual(evaluate(3)["decision"], "ROLLBACK")

    @patch("decision.time.sleep")
    @patch("decision.probe")
    def test_shared_failure_pauses(self, probe, sleep):
        probe.return_value = {"success": False}
        self.assertEqual(evaluate(3)["decision"], "PAUSE")


class DependencyImpactTests(unittest.TestCase):

    def test_payment_blast_radius(self):
        result = analyze_impact(GRAPH, "payments")
        self.assertEqual(result["blast_radius"], 3)
        self.assertTrue(result["business_at_risk"])

    def test_inventory_blast_radius(self):
        result = analyze_impact(GRAPH, "inventory")
        self.assertEqual(result["blast_radius"], 3)

    def test_order_blast_radius(self):
        result = analyze_impact(GRAPH, "orders")
        self.assertEqual(result["blast_radius"], 2)

    def test_gateway_blast_radius(self):
        result = analyze_impact(GRAPH, "gateway")
        self.assertEqual(result["blast_radius"], 1)

    def test_unknown_service(self):
        with self.assertRaises(ValueError):
            analyze_impact(GRAPH, "unknown")


class IntelligentEngineTests(unittest.TestCase):

    @patch("intelligent_decision.discover")
    @patch("intelligent_decision.evaluate")
    def test_dependency_evidence_available(self, evaluate, discover):
        evaluate.return_value = {"decision": "PROMOTE"}

        discover.return_value = {
            "traces_analyzed": 20,
            "dependencies": GRAPH
        }

        result = intelligent_evaluate()

        self.assertEqual(result["decision"], "PROMOTE")
        self.assertEqual(
            result["candidate_change_impact"]["blast_radius"], 3
        )

    @patch("intelligent_decision.discover")
    @patch("intelligent_decision.evaluate")
    def test_missing_evidence_blocks_promotion(self, evaluate, discover):
        evaluate.return_value = {"decision": "PROMOTE"}
        discover.return_value = {"dependencies": {}}

        self.assertEqual(
            intelligent_evaluate()["decision"], "PAUSE"
        )


if __name__ == "__main__":
    unittest.main()
