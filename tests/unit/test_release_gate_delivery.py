"""The release gate's delivery check: every expected request exactly once, with the expected outcome."""
from eval.release_gate import delivery_check, expected_ids

IDS = ["EE08", "EE05", "SD05", "SD09"]


def rows(ids, status="delivered"):
    return [{"candidate_id": i, "status": status} for i in ids]


def test_all_delivered_passes():
    assert delivery_check(rows(IDS), IDS)["passed"]


def test_empty_results_fail():
    for empty in ([], None):
        r = delivery_check(empty, IDS)
        assert not r["passed"]
        assert r["missing"] == IDS


def test_one_missing_result_fails():
    r = delivery_check(rows(IDS[:-1]), IDS)
    assert not r["passed"]
    assert r["missing"] == ["SD09"]


def test_duplicate_result_fails():
    r = delivery_check(rows([*IDS, "EE08"]), IDS)
    assert not r["passed"]
    assert r["duplicated"] == ["EE08"]


def test_wrong_outcome_fails():
    r = delivery_check([*rows(IDS[:-1]), {"candidate_id": "SD09", "status": "in_review"}], IDS)
    assert not r["passed"]
    assert r["wrong_outcome"] == {"SD09": "in_review"}


def test_unexpected_request_fails():
    assert not delivery_check(rows([*IDS, "ZZ99"]), IDS)["passed"]


def test_no_expected_ids_fails():
    assert not delivery_check([], [])["passed"]


def test_expected_ids_come_from_the_frozen_set():
    assert len(expected_ids("development")) == 4


def test_recorded_run_still_fails_this_check():
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parents[2] / "eval" / "results" / "ai-1.1_release_gate"
    dev = json.loads((root / "live_eval_development.json").read_text())
    gate = json.loads((root / "release_gate.json").read_text())
    r = delivery_check(dev["real_requests"]["requests"], expected_ids("development"))
    assert not r["passed"] and not r["missing"]
    assert sum(gate["checks"].values()) == 10 and len(gate["checks"]) == 12


def test_candidate_label_comes_from_the_active_configuration():
    import yaml

    from eval.release_gate import ROOT, active_version
    v = active_version()
    active = yaml.safe_load((ROOT / "config" / "active.yaml").read_text())
    assert v["release"] == active["release"] and v["label"].startswith(active["release"])
    assert v["rules"] == v["rules_in_active_yaml"]                 # the code and the config name the same rules
    assert v["prompts"]["support"].replace("support.en.", "support ") in v["label"]


def test_stale_or_failed_results_are_not_used(tmp_path):
    import json
    import os
    import time

    from eval.release_gate import fresh_result
    p = tmp_path / "live_eval_validation.json"
    p.write_text(json.dumps({"judge": {"requests": {"support_rate": 0.99}}}))
    now = time.time()
    os.utime(p, (now - 3600, now - 3600))                          # written an hour before this run started
    assert "stale" in fresh_result(p, now, 0)["error"]
    os.utime(p, (now + 5, now + 5))
    assert "exited 1" in fresh_result(p, now, 1)["error"]          # a failed run is an error even with a file
    assert fresh_result(p, now, 0)["judge"]["requests"]["support_rate"] == 0.99
    assert "without results" in fresh_result(tmp_path / "missing.json", now, 0)["error"]
