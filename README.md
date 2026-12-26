# CourseState Template

Plain-file IT teaching and coding-lab authoring scaffolding for instructors and workshop leads working alongside coding agents.

CourseState keeps your session schedule, module prerequisites, grading rubrics, and lab starter/solution files in plain YAML and Python, verified before class by deterministic local scripts.

## Scope and prerequisites

- **What it does:** Checks prerequisite graphs for cycles or missing references, enforces session timing budgets, verifies 100-point rubrics, scans starter directories for leaked answer keys, scans course files for student personally identifiable information (PII), and runs every lab's hidden grader against both `student/` (must fail) and `solution/` (must pass 100%).
- **What it does not do:** It does not act as a learning management system (LMS) or store student grades, attendance, or account credentials.
- **Supported platforms:** Linux, macOS, and Windows.
- **Requirements:** Python 3.11+, PyYAML (`PyYAML>=6.0`), and `pytest`. No cloud account or paid API is required.

## Quickstart

```bash
git clone https://github.com/lennertvhoy/CourseState_Template.git
cd CourseState_Template
python3 -m venv .venv
source .venv/bin/activate  # On Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt pytest

python3 scripts/verify_course.py
python3 scripts/verify_lab_parity.py
pytest -q
```

All three commands exit `0` on the starter template.

## Repository layout

| Path | Role |
| --- | --- |
| `AGENTS.md` | Compact coding-agent contract: read order, verifier commands, and fail-closed boundaries. |
| `PROJECT.md` | Instructor audience, goal, scope, non-goals, and durable constraints. |
| `STATE.yaml` | Current course slice, active lab IDs, frozen rubric files, and safety boundaries. |
| `state/curriculum.yaml` | Course title, target audience, session duration budget, buffer minutes, and module prerequisites. |
| `state/labs.yaml` | Lab registry linking starter directories, reference solutions, hidden graders, and 100-point rubrics. |
| `labs/lab01_subnet_check/` | Working sample lab (`student/`, `solution/`, `grader/test_hidden.py`) for IPv4 subnet membership. |
| `scripts/verify_course.py` | Verifies prerequisite DAG, timing budget, rubric totals, starter answer-key hygiene, and PII absence. |
| `scripts/verify_lab_parity.py` | Runs each lab's hidden grader in isolation against both `student/` (must fail) and `solution/` (must pass). |
| `tests/test_course_verifiers.py` | Starter check plus negative-control fault injection tests covering seven failure modes. |

## What the verifiers catch

1. Broken reference solutions that no longer pass the lab's hidden grader.
2. Answer keys leaked into `student/` directories, whether by identical file copy, forbidden markers (`ANSWER_KEY`, `SOLUTION_ONLY`), or a modified starter that passes the hidden grader.
3. Session timing budget overruns when module durations plus buffer minutes exceed `total_session_minutes`.
4. Circular or dangling module prerequisite references in `state/curriculum.yaml`.
5. Grading rubrics whose criterion weights do not total exactly `100` points.
6. Student emails, student IDs, or personal grade records committed to course files.

## Verification and benchmarks

<!-- BENCHMARK_AB_SECTION -->
Live paired A/B benchmark results comparing this lean verifier-backed template against a heavy-prose baseline are not yet published in this README. Run `pytest -q` locally to verify the template and its seven negative-control fault checks.
<!-- END_BENCHMARK_AB_SECTION -->

## License

MIT. See [LICENSE](LICENSE).
