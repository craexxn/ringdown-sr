"""Weighted N205 width handling and package isolation from the N103 protocol."""

import numpy as np
import pytest

from ringdown_sr import confirmed_profile as profile
from ringdown_sr import confirmed_search as search
from ringdown_sr.losses import CovarianceLoss

T = np.arange(205) / 4096
Y = np.ones(205)
K = 4 * np.eye(205)
SEEDS = (5, 6, 7, 8)


@pytest.mark.parametrize("technical,iterations", [(True, 10), (False, 1000)])
def test_bound_n205_member(tmp_path, technical, iterations):
    out = tmp_path / "member"
    profile.prepare_window_width_member(
        out, T, Y, covariance=K, seed=5, technical=technical
    )
    request, arrays, manifest = profile.verify_prepared(out)
    assert request["format"] == profile.WINDOW_WIDTH_FORMAT
    assert request["budget"]["niterations"] == iterations
    assert manifest["sources"][profile.WINDOW_PLAN] == profile.WINDOW_PLAN_SHA256
    assert set(arrays) == {"time_s", "observed", "covariance"}
    # Even consistently rehashed input metadata cannot authorize a different axis.
    arrays["time_s"][-1] = np.nextafter(T[-1], np.inf)
    np.savez(out / "inputs.npz", **arrays)
    manifest["files"]["inputs.npz"] = profile._sha256((out / "inputs.npz").read_bytes())
    manifest["input_fingerprints"] = search._fingerprints(arrays)
    profile._write_json(out / "prepared.json", manifest)
    with pytest.raises(ValueError, match="N205 grid"):
        profile.verify_prepared(out)


def test_width_formats_cannot_exchange_grids_or_drop_weighting(tmp_path):
    out = tmp_path / "wrong"
    with pytest.raises(ValueError, match="N103 grid"):
        profile.prepare_main_width_member(out, T, Y, covariance=K, seed=5)
    with pytest.raises(ValueError, match="N205 grid"):
        profile.prepare_window_width_member(
            out, T[:103], Y[:103], covariance=K[:103, :103], seed=5
        )
    with pytest.raises(ValueError, match="covariance"):
        profile.prepare_window_width_member(out, T, Y, covariance=None, seed=5)
    assert not out.exists()


def test_n205_width_still_replays_last_prediction_and_whitening(tmp_path):
    out = tmp_path / "member"
    profile.prepare_window_width_member(out, T, Y, covariance=K, seed=5, technical=True)
    hooks = profile.WorkerHooks(out)
    tree = profile.equation_tree("exp(1.0) - exp(1.0)")
    zero = np.zeros(205)
    proof = hooks.prediction_replay(tree, T, zero, zero)
    assert [a["reason"] for a in proof["attempts"]] == [profile.WIDTH_REASON] * 4
    assert hooks.withheld_front([{"prediction_replay": proof}]) == (
        profile.WIDTH_STATUS,
        profile.WIDTH_FRONT,
    )
    assert (out / profile.WIDTH_MARKER).read_bytes() == b""
    wrong = zero.copy()
    wrong[-1] = 1.0
    with pytest.raises(ValueError, match="wide enclosure"):
        hooks.prediction_replay(tree, T, zero, wrong)

    # K = 4I, y = 1 and f = 0 give r_white = 1/2 and loss = 1/4 exactly.
    whitened = Y / 2

    def replay():
        return hooks.loss_replay(
            Y,
            zero,
            zero,
            0.25,
            0.25,
            0.25,
            0.25,
            CovarianceLoss(K),
            prediction_check=proof,
            covariance=K,
            native_factor=K / 2,
            native_whitened=whitened,
        )

    assert replay()["status"] == "scalar_checks_passed_prediction_indeterminate"
    whitened[-1] = 1.0
    with pytest.raises(ValueError, match="backward-error bound"):
        replay()


@pytest.mark.parametrize(
    "opt_in,policy,technical",
    [(1, True, False), (True, False, False), (True, True, True)],
)
def test_window_package_requires_explicit_full_width_policy(
    tmp_path, opt_in, policy, technical
):
    with pytest.raises(ValueError, match="boolean|N205 width"):
        search.run_confirmed_package(
            T,
            Y,
            covariance=K,
            output=tmp_path / "invalid",
            seeds=SEEDS,
            window_width=opt_in,
            withhold_on_reference_width=policy,
            technical=technical,
        )
    assert not (tmp_path / "invalid").exists()


def test_window_width_withholds_all_four_without_replacing_winner(
    tmp_path, monkeypatch
):
    """Simulate worker results while retaining preparation and package replay."""
    out = tmp_path / "package"
    calls = []
    software = {"software_commit": "a" * 40, "source_sha256": {}}
    provenance = {
        "git": {"available": True, "commit": "a" * 40, "dirty": False, "changes": []},
        "python_source_sha256": {},
        "python_source_set_sha256": search.sources.sha256(
            search.sources.json_bytes({})
        ),
        "project_file_sha256": {},
    }
    monkeypatch.setattr(search, "freeze_software", lambda consumed: software)
    monkeypatch.setattr(search, "_provenance", lambda: provenance)
    monkeypatch.setattr(
        profile.symbolic, "_initial_metadata", lambda: {"provenance": provenance}
    )

    def verify(directory):
        request, _, binding = profile.verify_prepared(directory)
        withheld = request["seed"] == SEEDS[0]
        candidate = {"loss": 1.0, "complexity": 1}
        return {
            **{
                name: request[name]
                for name in ("seed", "format", "profile", "technical")
            },
            "requested_iterations": request["budget"]["niterations"],
            "input_fingerprints": binding["input_fingerprints"],
            "provenance": binding["provenance"],
            "status": profile.WIDTH_STATUS if withheld else "completed",
            "numerical_environment": {"threads": 1},
            "costs": {
                name: 10 if name == "callback_calls_during_fit" else 1.0
                for name in search.costs.COST_FIELDS
            },
            "selected": None if withheld else candidate,
            "selected_index": None if withheld else 0,
            "candidates": [] if withheld else [candidate],
            **(
                {"width_evidence": {"reason": profile.WIDTH_REASON}} if withheld else {}
            ),
        }

    def run(directory, *, deadline):
        record = verify(directory)
        calls.append(record["seed"])
        return record

    monkeypatch.setattr(profile, "run_member", run)
    monkeypatch.setattr(profile, "verify_member", verify)
    search.run_confirmed_package(
        T,
        Y,
        covariance=K,
        output=out,
        seeds=SEEDS,
        withhold_on_reference_width=True,
        window_width=True,
    )
    report = search.verify_confirmed_package(out)
    assert tuple(calls) == SEEDS
    assert report["window_width"] is True
    assert report["reference_width_members"] == [0]
    assert report["package_status"] == "failed"
    assert report["selected_candidate"] is report["selected_member"] is None
    assert report["costs"]["callback_calls_during_fit"] == 40
    monkeypatch.setattr(
        profile,
        "verify_member",
        lambda d: {**verify(d), "format": profile.MAIN_WIDTH_FORMAT},
    )
    with pytest.raises(ValueError, match="policy or budget"):
        search.verify_confirmed_package(out)
