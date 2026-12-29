"""Tests for the evaluation CLI (scripts/evaluate_extractions.py)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_cli():
    spec = importlib.util.spec_from_file_location(
        "evaluate_extractions", REPO_ROOT / "scripts" / "evaluate_extractions.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cli = _load_cli()


def _load_fixtures():
    spec = importlib.util.spec_from_file_location("tc", REPO_ROOT / "tests" / "test_core.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


tc = _load_fixtures()


def _write(path: Path, paper) -> None:
    path.write_text(paper.model_dump_json(indent=1), encoding="utf-8")


def test_cli_scores_directory_pair(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    gold_dir = tmp_path / "gold"
    pred_dir = tmp_path / "pred"
    gold_dir.mkdir()
    pred_dir.mkdir()

    in_scope = tc._make_clean_paper()
    trap = tc._make_trap_gt()
    _write(gold_dir / "in_scope.json", in_scope)
    _write(gold_dir / "trap.json", trap)

    # Perfect prediction for the in-scope paper, declared rejection for the trap.
    _write(pred_dir / "in_scope.json", in_scope)
    rejected = trap.model_copy(deep=True)
    rejected.abstained = True
    rejected.abstention_reason = "review article"
    _write(pred_dir / "trap.json", rejected)

    out_json = tmp_path / "scores.json"
    code = cli.main(["--gold", str(gold_dir), "--pred", str(pred_dir), "--json", str(out_json)])
    assert code == 0
    stdout = capsys.readouterr().out
    assert "macro average" in stdout

    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["aggregate"]["composite_score"] == 1.0
    assert payload["aggregate"]["n_papers"] == 2
    assert len(payload["papers"]) == 2


def test_cli_missing_prediction_is_scored_as_empty(tmp_path: Path) -> None:
    gold_dir = tmp_path / "gold"
    pred_dir = tmp_path / "pred"
    gold_dir.mkdir()
    pred_dir.mkdir()
    _write(gold_dir / "in_scope.json", tc._make_clean_paper())

    results, notes = cli.evaluate_files(cli._collect(gold_dir, pred_dir), on_missing="empty")
    assert len(results) == 1
    assert results[0].composite_score == 0.0
    assert any("no prediction" in n for n in notes)


def test_cli_invalid_prediction_is_reported_and_scored_as_empty(tmp_path: Path) -> None:
    gold_dir = tmp_path / "gold"
    pred_dir = tmp_path / "pred"
    gold_dir.mkdir()
    pred_dir.mkdir()
    _write(gold_dir / "in_scope.json", tc._make_clean_paper())
    (pred_dir / "in_scope.json").write_text('{"paper_id": "x"}', encoding="utf-8")

    results, notes = cli.evaluate_files(cli._collect(gold_dir, pred_dir))
    assert len(results) == 1
    assert results[0].composite_score == 0.0
    assert any("PREDICTION INVALID" in n for n in notes)


def test_cli_single_file_mode(tmp_path: Path) -> None:
    paper = tc._make_clean_paper()
    g = tmp_path / "g.json"
    p = tmp_path / "p.json"
    _write(g, paper)
    _write(p, paper)
    assert cli.main(["--gold-file", str(g), "--pred-file", str(p)]) == 0
