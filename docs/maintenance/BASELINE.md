# Maintenance Baseline (60-Day GitHub Actions Snapshot)

Captured on **2026-12-24** from lbliii/rosettes GitHub Actions history for runs created 2026-10-25 through 2026-12-24. Of 307 stored workflow runs, 305 fall in that window, but CI activity in the window starts on 2026-12-12 16:46 UTC (11:46 AM ET), so the sampled period is about 12 days rather than a full 60 days. The newest run is from 2026-12-21 04:23 UTC (2026-12-20 11:23 PM ET). Use this for weekly flaky-test, CI-speed, and tech-debt maintenance.

## 1. CI workflow duration baseline (p50 / p90)

Durations are measured from run_started_at to updated_at for completed runs with conclusion success or failure.

| Workflow | Event | Sampled (success+failure / all) | Created window (UTC) | Success / Failure / Cancelled | Reruns (attempt > 1) | p50 | p90 |
|---|---|---:|---|---|---:|---:|---:|
| Tests | pull_request | 59/59 | 2026-12-13 .. 2026-12-21 | 59 / 0 / 0 | 0 | 0.7m (41s) | 1.3m (76s) |
| Tests | push | 43/43 | 2026-12-12 .. 2026-12-21 | 43 / 0 / 0 | 0 | 0.6m (38s) | 1.3m (78s) |
| Type Check | pull_request | 59/59 | 2026-12-13 .. 2026-12-21 | 59 / 0 / 0 | 0 | 0.3m (17s) | 0.5m (31s) |
| Type Check | push | 43/43 | 2026-12-12 .. 2026-12-21 | 43 / 0 / 0 | 0 | 0.3m (16s) | 0.4m (25s) |
| Deploy to GitHub Pages | pull_request | 57/57 | 2026-12-13 .. 2026-12-21 | 52 / 5 / 0 | 3 | 1.2m (70s) | 1.6m (98s) |
| Deploy to GitHub Pages | push | 43/43 | 2026-12-12 .. 2026-12-21 | 42 / 1 / 0 | 0 | 1.7m (102s) | 2.1m (123s) |
| Upload Python Package | release | 1/1 | 2026-12-20 .. 2026-12-20 | 1 / 0 / 0 | 0 | 1.0m (58s) | 1.0m (58s) |

Tests and Type Check had no failures in the window.

## 2. Flaky-test and flaky-job inventory

Signals: reruns (attempt > 1), and failures that do not track a code change.

### A. Reruns

| Date (UTC) | Run ID | Workflow | Attempt 1 failure | Later attempt |
|---|---|---|---|---|
| 2026-12-16 | 49879114167 | Deploy to GitHub Pages (PR) | "Install the isolated Furatena publisher": "No solution found when resolving dependencies" (attempts 1 and 2) | passed on attempt 3 |
| 2026-12-20 | 50638630405 | Deploy to GitHub Pages (PR) | publisher install: "No solution found" | passed |
| 2026-12-20 | 50673362461 | Deploy to GitHub Pages (PR) | publisher install: "No solution found" | passed |

### B. Other failures

| Date (UTC) | Run ID | Workflow | Failure |
|---|---|---|---|
| 2026-12-12 | 48999567367 | Deploy to GitHub Pages (push main) | "Build documentation site": the docs CLI printed its command help and exited 2 (the docs build still used the old Bengal CLI) |
| 2026-12-17 | 50180746474 | Deploy to GitHub Pages (PR) | publisher install: "No solution found" |
| 2026-12-20 | 50634764477, 50638652711, 50685148645 | Deploy to GitHub Pages (PR) | publisher install: "No solution found" |
| 2026-12-20 | 50634962358 | Deploy to GitHub Pages (PR) | "Check theme screenshots and keyboard controls": "Locator expected to be visible" (unexpected value "hidden") |

### C. Main after merge

The only push-to-main failure in the window is 48999567367 on 2026-12-12. Later push-to-main runs passed.

### Top candidates

1. **Pages "Install the isolated Furatena publisher"** - 7 failed runs (one rerun twice) with dependency resolution errors ("No solution found"); three reruns later passed. Depends on published package availability.
2. **Pages "Check theme screenshots and keyboard controls"** - one locator visibility failure on a docs PR.
3. One-off: the 2026-12-12 docs build failure on main, from the earlier docs CLI.

### Local observations (not CI failures)

- tests/security/test_redos.py::test_lexer_linear_scaling compares wall-clock times of 1K and 2K lines and failed 3 of 10 local runs on a loaded machine (ratios 5.9x to 37.9x against a limit of 4.0x). CI did not fail in the window.
- tests/properties/test_lexer_invariants.py::test_token_concatenation_reconstructs_input[env] fails when Hypothesis replays a stored example containing U+00A0, because the env lexer drops that character. With a fresh example database it passed for seeds 1 to 5.

## 3. CI parity (pull request vs push to main)

- .github/workflows/tests.yml (Tests) runs on pull_request, push to main, and workflow_dispatch with the same jobs for every event: test (3.14t, plus coverage), typecheck, lint, fixtures, benchmarks (informational), security, and thread-safety. There is no schedule and no job limited to one event.
- Type Check (ty.yml) runs on pull_request and push to main. Deploy to GitHub Pages runs on pull_request and push to main; only push to main uploads and deploys the Pages artifact, while PRs attach a preview artifact. merge_group is not configured.
- The main-protection ruleset (id 12870866) requires a pull request (0 approvals) and blocks deletion and force pushes, but lists no required status checks and no merge queue.
- **Recommendation:** no workflow change is needed for PR-vs-push parity. Consider adding required status checks to the ruleset so a red PR cannot merge. Any ruleset change is the owner's decision. TODO(lawrence): decide whether CI checks should be required on main.
