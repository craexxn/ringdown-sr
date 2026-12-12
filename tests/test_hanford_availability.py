import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "scripts" / "hanford_availability.py"
spec = importlib.util.spec_from_file_location("hanford_availability", SOURCE)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


def source(flag, intervals, **changes):
    body = {
        "dataset": h.PRODUCT,
        "start": h.START,
        "end": h.STOP,
        "id": flag,
        "segments": intervals,
    }
    body.update(changes)
    return json.dumps(body).encode()


class MaskTest(unittest.TestCase):
    def test_merge_and_intersection(self):
        s = h.START
        data = source(
            h.DATA,
            [[s + 110, s + 200], [s, s + 110], [s + 20, s + 40], [s + 500, s + 800]],
        )
        cw = source(h.NO_CW, [[s + 20, s + 84], [s + 300, s + 502], [s + 790, s + 900]])
        report = h.analyze({h.DATA: data, h.NO_CW: cw}, "test")
        self.assertEqual(
            report["intersection"]["gps_half_open"],
            [[s + 20, s + 84], [s + 500, s + 502], [s + 790, s + 800]],
        )
        self.assertEqual(
            report["window_seconds_to_count_of_contiguous_segments_at_least_this_long"],
            {"0.025": 3, "64": 1, "512": 0, "4096": 0},
        )

    def test_long_intervals_in_data_gaps(self):
        s = h.START
        raw = {
            h.DATA: source(h.DATA, [[s, s + 60], [s + 6000, s + 7000]]),
            h.NO_CW: source(h.NO_CW, [[s + 60, s + 6000], [s + 7000, s + 14000]]),
        }
        out = h.analyze(raw, "test")
        self.assertEqual(out["intersection"]["total_seconds"], 0)
        self.assertEqual(
            [x["overlapping_data"] for x in out["no_cw_intervals_at_least_4096s"]],
            [[], []],
        )

    def test_empty_no_cw_valid_with_bound_header(self):
        self.assertEqual(h.read_mask(source(h.NO_CW, []), h.NO_CW), [])

    def test_incomplete_documents_fail(self):
        invalid = [
            source(h.DATA, []),
            source(h.DATA, [[h.START, h.STOP]], start=h.START + 1),
            source(h.DATA, [[h.START, h.STOP]], end=h.STOP + 1),
            source(h.NO_CW, [[h.START, h.STOP]]),
            source(h.DATA, [[h.START, h.STOP]], dataset="O3a_4KHZ_R1"),
            b"{}",
            b"null",
            source(h.DATA, [[h.START, h.STOP]], next="https://invalid"),
            b'{"a":1,"a":2}',
            source(h.DATA, [[h.START, False]]),
            source(h.DATA, [[h.START - 1, h.STOP]]),
        ]
        for raw in invalid:
            with self.subTest(raw=raw), self.assertRaises((ValueError, TypeError)):
                h.read_mask(raw, h.DATA)

    def test_optional_filters_only_for_positive_upper_bound(self):
        empty = {"intersection": {"gps_half_open": []}}
        self.assertEqual(
            h.refine({}, empty, lambda _: self.fail("unexpected fetch"))["status"],
            "skipped_empty_upper_bound",
        )
        s = h.START
        report = {"intersection": {"gps_half_open": [[s, s + 700]]}}
        additional = {
            flag: source(flag, [[s + i, s + 600]]) for i, flag in enumerate(h.EXTRA)
        }
        result = h.refine({}, report, additional.__getitem__)
        self.assertEqual(
            result["intersection"]["gps_half_open"], [[s + len(h.EXTRA) - 1, s + 600]]
        )
        additional[h.EXTRA[0]] = b"{}"
        result = h.refine({}, report, additional.__getitem__)
        self.assertEqual(result["status"], "incomplete_no_refined_result")
        self.assertNotIn("intersection", result)

    def test_real_request_url(self):
        self.assertEqual(
            h.source_url(h.NO_CW),
            "https://gwosc.org/timeline/segments/json/O3b_4KHZ_R1/H1_NO_CW_HW_INJ/1256655618/12708000/",
        )

    def test_save_immutable_inputs_when_rerun(self):
        raw = {
            h.DATA: source(h.DATA, [[h.START, h.STOP]]),
            h.NO_CW: source(h.NO_CW, []),
        }
        report = h.analyze(raw, "test")
        with tempfile.TemporaryDirectory() as dirname:
            path = Path(dirname) / "probe.zip"
            h.save(path, raw, report)
            with zipfile.ZipFile(path) as stored:
                self.assertEqual(stored.read(h.DATA + ".json"), raw[h.DATA])
                self.assertEqual(json.loads(stored.read("pruefbericht.json")), report)
            with self.assertRaises(FileExistsError):
                h.save(path, raw, report)

    def test_failed_network_leaves_no_result(self):
        with tempfile.TemporaryDirectory() as dirname:
            path = Path(dirname) / "probe.zip"
            with (
                patch.object(h, "read_online", side_effect=OSError("test")),
                patch("sys.argv", ["probe", "--output", str(path)]),
                self.assertRaises(SystemExit) as exc,
            ):
                h.main()
            self.assertEqual(exc.exception.code, 1)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
