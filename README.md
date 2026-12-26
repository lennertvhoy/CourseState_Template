# CourseState

Your subnet exercise passes every test. So does the file you were about to hand out.

CourseState helps instructors catch that mistake before class. It runs the same tests against the unfinished starter and the reference solution. It also checks whether the lesson fits the time you have.

## Try the workshop

Use Git and Python 3.11 or later with `venv` and `pip`. These commands run in Bash on Linux or macOS. You need internet access for setup. The checks run locally without an account or a coding agent.

```bash
git clone https://github.com/lennertvhoy/CourseState_Template.git
cd CourseState_Template
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt pytest
python scripts/verify_course.py
python scripts/verify_lab_parity.py
python -m pytest -q
```

On Windows with PowerShell, use `py -3 -m venv .venv` and `.\.venv\Scripts\Activate.ps1` for the two environment steps.

Both scripts should print `PASS` and the test suite should pass. **The starter is supposed to fail** at least one test. In the sample lab, the starter fails all five tests and the reference passes all five. A syntax error that prevents the tests from loading fails the check too.

## Before you share the lab

- [The schedule](state/curriculum.yaml) has 160 minutes of teaching and a 15-minute buffer. That leaves five minutes in a three-hour session. Add ten minutes to a module and the first check reports `TIMING_BUDGET_OVERRUN`. It also catches missing prerequisites and cycles.
- [The lab plan](state/labs.yaml) links a 100-point rubric to an exercise on which addresses belong to a network. The second check runs the grader in separate temporary folders. It executes Python code, so only run labs you trust.
- Share **only the [student folder](labs/lab01_subnet_check/student/)**. The repository includes the solution and grader. The checks flag copied answers, known solution markers and some patterns of personal data. Review the handout yourself and keep real student records out of the repository.

### Check the rules students receive

For each assertion in the [hidden tests](labs/lab01_subnet_check/grader/test_hidden.py), point to a sentence in the [student handout](labs/lab01_subnet_check/student/subnet_check.py) that lets someone predict the result. If you can only find the rule in the [reference solution](labs/lab01_subnet_check/solution/subnet_check.py), add it to the handout before class.

For example, the handout says to accept an address anywhere in the subnet. That means `172.16.5.12/24` describes the same network as `172.16.5.0/24`, which includes `172.16.5.200`. Python’s `IPv4Network` rejects the first form by default because the host bits are set. The reference uses `strict=False` to clear them. Switching to strict parsing fails just [the host bits test](labs/lab01_subnet_check/grader/test_hidden.py#L21-L22).

Ask a colleague to read only the handout. Can they explain why the last address in a `/24` belongs to the network but doesn't count as a usable host? Check the separate rules for `/31` and `/32` too.

## Related templates and benchmarks

For learners scheduling their own review, see [StudyState](https://github.com/lennertvhoy/StudyState_Template). For tracking changes to the code behind a lab, see [ProjectState](https://github.com/lennertvhoy/ProjectState_Template).

The [coding-agent benchmark](https://lennertvhoy.github.io/harness-benchmark/) [NL] and its [data](https://github.com/lennertvhoy/stateport-scaffolding-bench) compare ways of giving instructions to coding agents.

<!-- BENCHMARK_AB_SECTION -->
In a [separate comparison](https://github.com/lennertvhoy/stateport-scaffolding-bench/tree/main/followup), two models each tried two tasks. Long instructions passed every hidden check in **4/4 runs** and shorter instructions with executable checks in **4/4**. The shorter version used **0.8304×** as many tokens (geometric mean of four paired ratios). On separate requests to leave files unchanged, the models stopped cleanly in 2/2 and 2/2 runs respectively.

These [12 recorded runs](https://github.com/lennertvhoy/stateport-scaffolding-bench/blob/main/followup/CourseState.jsonl) used [earlier verifiers](https://github.com/lennertvhoy/CourseState_Template/tree/3ce7b3bf313c53fbf65163f20e2b9eb87160b0d3/scripts). They do not measure the fixes in this checkout.
<!-- END_BENCHMARK_AB_SECTION -->

[MIT license](LICENSE)
