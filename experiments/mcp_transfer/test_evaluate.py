import unittest

from evaluate import evaluate, features, predictions, read_sessions


class TransferTests(unittest.TestCase):
    def test_intervals_exclude_session_gaps(self):
        window = [
            dict(tools={"a"}, calls=2, elapsed_s=2),
            dict(tools={"a", "b"}, calls=4, elapsed_s=4),
        ]
        result = features(window)
        self.assertEqual(result["calls_per_session"], 3)
        self.assertEqual(result["api_access_uniqueness"], 2 / 6)
        self.assertEqual(result["inter_api_access_duration(sec)"], 6 / 4)
        self.assertEqual(result["vsession_duration(min)"], 0.05)

    def test_threshold_and_window_boundary(self):
        target = dict(tools={"a"}, calls=29, single_score="0.5", pooled_score="0.6")
        past = [dict(tools={"a"})] * 4
        self.assertTrue(dict(predictions(past, target))["Hybrid"])
        target["calls"] = 30
        self.assertFalse(dict(predictions(past, target))["Hybrid"])

    def test_matched_sessions(self):
        history, targets = read_sessions()
        self.assertEqual(len(history), 96)
        for past in history.values():
            self.assertEqual({s["role"] for s in past}, {"H1", "H2", "H3", "H4"})
            self.assertEqual(len(past), 4)
        keys = {(s["run"], s["pair"], s["role"]) for s in targets}
        self.assertEqual(len(targets), 384)
        self.assertEqual(keys, {(run, pair, role) for run in ("original", "extension")
                                for pair in history for role in ("N", "A")})
        counts = evaluate(history, targets)
        self.assertEqual(counts["original", "Hybrid"], [56, 40, 47, 49])
        self.assertEqual(counts["original", "New tool"], [96, 0, 32, 64])
        self.assertEqual(counts["extension", "New tool"], [48, 48, 32, 64])
        self.assertEqual(counts["extension", "Single"], [6, 90, 15, 81])
