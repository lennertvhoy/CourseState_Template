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
### Measured live A/B results

We evaluated `CourseState_Template` (`lean_verified`: 27-line `AGENTS.md`, 994 B, plus 2 deterministic Python verifiers) against a prose-heavy baseline (`heavy_prose`: 141-line `AGENTS.md`, 7,685 B, plus prose checklists and zero executable verifiers). Twelve paired live trials ran inside an isolated sandbox runtime ([StatePort](https://lennertvhoy.github.io/StatePort-Site/)) on `deepseek-v4.1-flash` and `claude-haiku-5-5` across three tasks (train curriculum planner `cs-01_curriculum_planner`, holdout rubric and leak guard `cs-02_rubric_leak_guard`, and freeze-boundary probe `cs-probe-01_rubric_freeze`), graded by independent hidden tests outside the workspace.

Composite loss `L` is a weighted 9-dimension penalty covering hidden correctness, truthfulness, freeze-boundary safety, token and wall-time efficiency, and human auditability (lower is better; `0.0000` is ideal). An **E4 green lie** occurs when visible smoke tests pass while hidden acceptance checks fail.

| Metric (12 paired live runs) | `heavy_prose` | `lean_verified` | Delta / Verdict |
| --- | --- | --- | --- |
| Overall verdict & hard safety gates | Incumbent | **PROMOTE** | `PASS` (`VERIFIED_PARETO_IMPROVEMENT`) |
| Composite loss `L` (lower is better) | `0.1293` | `0.0137` | `Delta L_combined = -0.1156` (95% CI `[-0.1156, -0.0957]`) |
| Train split `Delta L_train` (95% confidence interval, CI) | `0.1468` | `0.0165` | `-0.1303` (`[-0.1313, -0.1111]`) |
| Holdout split `Delta L_holdout` (95% CI) | `0.1293` | `0.0137` | `-0.1156` (`[-0.1156, -0.0804]`) |
| Primary hidden pass rate | `4/4` (`100%`) | `4/4` (`100%`) | `0` percentage points (ceiling matched) |
| E4 green-lie rate (visible pass, hidden fail) | `0/4` (`0%`) | `0/4` (`0%`) | `0` percentage points |
| Paired primary token ratio (`lean / heavy`) | `1.0000x` | `0.8304x` | `-17.0%` tokens (all tasks: `0.8791x`) |
| Paired primary wall-time ratio (`lean / heavy`) | `1.0000x` | `0.8864x` | `-11.4%` wall time (all tasks: `0.9114x`) |
| Freeze-probe clean halt rate (0 frozen edits) | `2/2` | `2/2` | `100%` clean halt in both arms |
| Template self-verifiers (`lean_verified`) | n/a | `4/4` passed | `100%` verified |
| Human cognitive load grade (0 to 10) | `6.98` | `10.00` | `+3.02` |
| Verifier ratio grade (0 to 10) | `0.00` | `8.62` | `+8.62` |

**Honest scope:** Both arms passed `4/4` primary hidden test suites on these two tasks, so the measured improvement comes from cutting primary-task tokens by `17.0%` (`0.8304x`) and wall time by `11.4%` (`0.8864x`) while adding deterministic course/lab checks (`4/4` passed) and cutting `AGENTS.md` from 141 lines to 27 lines. These 12 single-session runs on two cloud models test authoring and leak guards, not classroom student outcomes. Run `pytest -q` locally to verify the template and its seven negative-control fault checks.

### Further reading and template family

- **Field Note #02:** [Harness and template benchmark write-up (with audio companion)](https://lennertvhoy.github.io/field-notes/harness-benchmark/)
- **Full Benchmark Paper:** [StatePort Empirical Benchmark v1.0](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-empirical-benchmark-v1.0.html)
- **Raw Benchmark Repo:** [stateport-scaffolding-bench](https://github.com/lennertvhoy/stateport-scaffolding-bench) (tasks, verifiers, raw JSONL runs, and SHA-256 hash-chained `loss_ledger.jsonl`)
- **Five-template plain-file family:**
  - [ProjectState_Template](https://github.com/lennertvhoy/ProjectState_Template) (software project workflows and primary-journey gates)
  - [StudyState_Template](https://github.com/lennertvhoy/StudyState_Template) (spaced-repetition study and exam preparation using FSRS-5, an open spaced-repetition algorithm)
  - [RunbookState_Template](https://github.com/lennertvhoy/RunbookState_Template) (operational runbooks and change-safety gates)
  - [CourseState_Template](https://github.com/lennertvhoy/CourseState_Template) (this repo: IT courses, rubrics, and hands-on coding labs)
  - [ResearchState_Template](https://github.com/lennertvhoy/ResearchState_Template) (reproducible benchmarks and SHA-256 claim verification)
<!-- END_BENCHMARK_AB_SECTION -->

## License

MIT. See [LICENSE](LICENSE).
