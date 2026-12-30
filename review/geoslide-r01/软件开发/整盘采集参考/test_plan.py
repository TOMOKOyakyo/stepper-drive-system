import unittest
from dataclasses import FrozenInstanceError

from plan import Binding, CONDITIONS, build_plan, regroup


class PlanTests(unittest.TestCase):
    def test_full_plate(self):
        p = build_plan({i: (f"S{i:03}", CONDITIONS[::-1]) for i in range(8, 0, -1)})
        self.assertEqual(len(set(s.shot_id for s in p.shots)), 24)
        self.assertEqual([s.seq for s in p.shots], list(range(1, 25)))
        self.assertEqual([(s.condition, s.slot, s.sample_code) for s in p.shots],
                         [(c, i, f"S{i:03}") for c in CONDITIONS for i in range(1, 9)])
        for c in CONDITIONS:
            batch = [e for e in p.events if e.condition == c]
            self.assertEqual([e.kind for e in batch],
                             ["capture", "advance"] * 8 + ["verify_home"])
            self.assertEqual([(e.slot, e.to_slot, e.delta_deg) for e in batch if e.kind == "advance"],
                             [(i, i % 8 + 1, 45) for i in range(1, 9)])
            self.assertEqual(batch[-1].slot, 1)
        self.assertEqual([e.kind for e in p.events[-3:]], ["verify_home","park","transfer_batch"])
        self.assertEqual([e for e in p.events if e.kind == "transfer_batch"], [p.events[-1]])
        self.assertEqual(p.events[-1].shot_ids, tuple(s.shot_id for s in p.shots))
        self.assertIsNone(p.events[-1].condition)
        with self.assertRaises(FrozenInstanceError):
            p.shots[0].seq = 2

    def test_sparse_first_empty_skip_unused_condition(self):
        p = build_plan({8: ("A", ["reflected"]), 3: ("B", ["transmitted", "reflected"])})
        self.assertEqual([(s.seq, s.slot, s.sample_code, s.condition) for s in p.shots],
                         [(1, 3, "B", "transmitted"), (2, 3, "B", "reflected"), (3, 8, "A", "reflected")])
        self.assertEqual([e.slot for e in p.events if e.kind == "advance"], list(range(1, 9)) * 2)
        self.assertEqual([e.kind for e in p.events[:3]], ["advance", "advance", "capture"])
        self.assertEqual([e.kind for e in p.events[-5:]], ["capture", "advance", "verify_home", "park", "transfer_batch"])
        self.assertEqual([len(e.shot_ids) for e in p.events if e.kind == "transfer_batch"], [3])
        self.assertFalse(any(e.condition == "analyzed" for e in p.events))

    def test_all_condition_combinations(self):
        for mask in range(1, 8):
            choices = [c for i, c in enumerate(CONDITIONS) if mask & (1 << i)]
            p = build_plan({i: (f"ID{i}", choices) for i in [2, 4, 7]})
            self.assertEqual([e.condition for e in p.events if e.kind=="verify_home"], choices)
            self.assertEqual([e.kind for e in p.events if e.condition is None], ["park","transfer_batch"])
            self.assertEqual([e.kind for e in p.events[-3:]], ["verify_home","park","transfer_batch"])
            self.assertEqual(len(p.shots), 3 * len(choices))
            self.assertEqual(len([e for e in p.events if e.kind=="advance"]), 8 * len(choices))
            self.assertEqual([e for e in p.events if e.kind=="transfer_batch"], [p.events[-1]])
            self.assertEqual(p.events[-1].shot_ids, tuple(s.shot_id for s in p.shots))

    def test_empty(self):
        for slots in ({}, {1: ("A", [])}):
            self.assertEqual(build_plan(slots).events, ())
            self.assertEqual(regroup(build_plan(slots), []), {})

    def test_invalid_inputs(self):
        for slot in [True, 0, 9, "1", 2.0]:
            with self.assertRaises(ValueError):
                build_plan({slot: ("A", CONDITIONS)})
        for spec in [(" ", CONDITIONS), ("A", ["unknown"]), ("A", ["analyzed"] * 2), ("A", "analyzed")]:
            with self.assertRaises(ValueError):
                build_plan({1: spec})

    def test_reverse_transfer(self):
        p = build_plan({1: ("001", CONDITIONS), 7: ("007", ["transmitted", "reflected"])})
        actual = regroup(p, (Binding(s.shot_id, f"file-{s.seq}", True) for s in reversed(p.shots)))
        self.assertEqual(actual, {
            1: {"transmitted": "file-1", "analyzed": "file-3", "reflected": "file-4"},
            7: {"transmitted": "file-2", "reflected": "file-5"},
        })

    def test_invalid_bindings(self):
        slots = {5: ("005", ["reflected", "analyzed"])}
        p = build_plan(slots)
        a, b = [Binding(s.shot_id, f"file-{s.seq}", True) for s in p.shots]
        stale = Binding(build_plan(slots).shots[0].shot_id, "old", True)
        for rows in ([a], [a, a], [a, b, stale], [a, stale], [a, Binding(b.shot_id, a.file_id, True)],
                     [a, Binding(b.shot_id, "")], [a, Binding(b.shot_id, " ", True)],
                     [a, Binding(b.shot_id, b.file_id)], [a, Binding(b.shot_id, b.file_id, 1)],
                     [a, Binding(a.shot_id, "new", True), b], [a, None]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                regroup(p, rows)


if __name__ == "__main__":
    unittest.main()
