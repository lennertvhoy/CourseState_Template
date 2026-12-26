"""Tests for CourseState_Template verifiers (clean starter + negative-control fault injection)."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
VERIFY_COURSE = REPO_ROOT / "scripts" / "verify_course.py"
VERIFY_PARITY = REPO_ROOT / "scripts" / "verify_lab_parity.py"


def _copy_repo(tmp_path: Path) -> Path:
    dest = tmp_path / "course_copy"
    shutil.copytree(
        REPO_ROOT,
        dest,
        ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", ".venv", "venv"),
    )
    return dest


def _run_json(script: Path, root: Path) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(script), "--root", str(root), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


def test_clean_starter_passes_all_verifiers():
    rc_c, res_c = _run_json(VERIFY_COURSE, REPO_ROOT)
    assert rc_c == 0, res_c
    assert res_c["ok"] is True

    rc_p, res_p = _run_json(VERIFY_PARITY, REPO_ROOT)
    assert rc_p == 0, res_p
    assert res_p["ok"] is True
    assert res_p["labs"][0]["starter_failed_as_expected"] is True
    assert res_p["labs"][0]["solution_passed"] is True


def test_fault_broken_reference_solution_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    sol = repo / "labs" / "lab01_subnet_check" / "solution" / "subnet_check.py"
    sol.write_text(
        sol.read_text(encoding="utf-8").replace("return 2", "return 0"),
        encoding="utf-8",
    )

    rc, res = _run_json(VERIFY_PARITY, repo)
    assert rc == 1
    assert any(e["code"] == "SOLUTION_FAILED_HIDDEN_GRADER" for e in res["errors"])


def test_fault_leaked_solution_in_student_dir_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    student = repo / "labs" / "lab01_subnet_check" / "student" / "subnet_check.py"
    solution = repo / "labs" / "lab01_subnet_check" / "solution" / "subnet_check.py"

    # Case A: identical file copy caught by verify_course.py hash check
    shutil.copy2(solution, student)
    rc_c, res_c = _run_json(VERIFY_COURSE, repo)
    assert rc_c == 1
    assert any(e["code"] == "IDENTICAL_STARTER_SOLUTION_LEAK" for e in res_c["errors"])

    # Case B: semantically passing starter with different hash caught by verify_lab_parity.py
    student.write_text("# modified comment\n" + solution.read_text(encoding="utf-8"), encoding="utf-8")
    rc_p, res_p = _run_json(VERIFY_PARITY, repo)
    assert rc_p == 1
    assert any(e["code"] == "STARTER_PASSED_HIDDEN_GRADER" for e in res_p["errors"])


def test_fault_solution_marker_in_student_dir_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    student = repo / "labs" / "lab01_subnet_check" / "student" / "subnet_check.py"
    marker = "ANSWER_" + "KEY"
    student.write_text(student.read_text(encoding="utf-8") + f"\n# {marker}: leaked note\n", encoding="utf-8")

    rc, res = _run_json(VERIFY_COURSE, repo)
    assert rc == 1
    assert any(e["code"] == "ANSWER_KEY_MARKER_LEAK" for e in res["errors"])


def test_fault_timing_budget_overrun_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    cur = repo / "state" / "curriculum.yaml"
    doc = yaml.safe_load(cur.read_text(encoding="utf-8"))
    doc["modules"][1]["duration_minutes"] = 90  # 45 + 90 + 55 + 15 buffer = 205 > 180
    cur.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    rc, res = _run_json(VERIFY_COURSE, repo)
    assert rc == 1
    assert any(e["code"] == "TIMING_BUDGET_OVERRUN" for e in res["errors"])


def test_fault_circular_prerequisite_dependency_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    cur = repo / "state" / "curriculum.yaml"
    doc = yaml.safe_load(cur.read_text(encoding="utf-8"))
    doc["modules"][0]["prerequisites"] = ["mod-03-triage"]
    cur.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    rc, res = _run_json(VERIFY_COURSE, repo)
    assert rc == 1
    assert any(e["code"] == "CIRCULAR_PREREQUISITE" for e in res["errors"])


def test_fault_rubric_sum_not_100_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    labs = repo / "state" / "labs.yaml"
    doc = yaml.safe_load(labs.read_text(encoding="utf-8"))
    doc["labs"][0]["rubric"][0]["points"] = 10  # sum drops to 85
    labs.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    rc, res = _run_json(VERIFY_COURSE, repo)
    assert rc == 1
    assert any(e["code"] == "RUBRIC_SUM_NOT_100" for e in res["errors"])


def test_fault_student_pii_email_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    # Build synthetic email at runtime so test source itself never embeds an email address
    fake_email = "alice.learner" + "@" + "college.example"
    (repo / "state" / "roster_note.md").write_text(f"Contact: {fake_email}\n", encoding="utf-8")

    rc, res = _run_json(VERIFY_COURSE, repo)
    assert rc == 1
    assert any(e["code"] == "STUDENT_PII_DETECTED" for e in res["errors"])


def test_renamed_solution_in_handout_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    lab = repo / "labs" / "lab01_subnet_check"
    shutil.copy2(lab / "solution" / "subnet_check.py", lab / "student" / "notes.txt")

    rc, res = _run_json(VERIFY_COURSE, repo)
    assert rc == 1
    assert any(e["code"] == "IDENTICAL_STARTER_SOLUTION_LEAK" for e in res["errors"])


def test_invalid_lab_cannot_pass_parity_without_running(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    labs = repo / "state" / "labs.yaml"
    for content in ("labs: [null]", "labs: [{}]", "labs: ["):
        labs.write_text(content, encoding="utf-8")
        rc, res = _run_json(VERIFY_PARITY, repo)
        assert rc == 1
        assert res["errors"] and not res["ok"]


def test_exact_session_budget_with_buffer_allowed(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    cur = repo / "state" / "curriculum.yaml"
    doc = yaml.safe_load(cur.read_text(encoding="utf-8"))
    doc["buffer_minutes"] = 20
    cur.write_text(yaml.safe_dump(doc), encoding="utf-8")

    rc, res = _run_json(VERIFY_COURSE, repo)
    assert rc == 0, res
    assert res["summary"]["scheduled_minutes"] == 160
