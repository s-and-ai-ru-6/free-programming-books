# R10-T040: Maintenance Workflow (`courses/free-courses-ko.md`)

One-command scoped maintenance pass and report generator for `courses/free-courses-ko.md`.

## Selected Entries

- Line 45 (`Algorithms & Data Structures`): **실전 알고리즘 강좌** — `https://www.youtube.com/playlist?list=PLRx0vPvlEmdDHxCvAQS1_6XV4deOwfVrz` (`- 동빈나`)
- Line 46 (`Algorithms & Data Structures`): **알고리즘 강좌** — `https://www.youtube.com/playlist?list=PLNvbgg5to7cfAx80VeQFW1Sq1mHGfiECo` (`- 권오흠`)
- Line 47 (`Algorithms & Data Structures`): **이상진의 자료구조 (2017)** — `https://www.youtube.com/playlist?list=PL7mmuO705dG12pP82RPUR3wdD5dbYu9gZ` (`- 프리렉`)

## Behavior

- Generates a deterministic, one-command report preserving exact source line numbers (`45`, `46`, `47`).
- Separates `before_metadata`, `observed_facts`, `recommendations`, `after_metadata`, and `manual_decision`.
- Validates HTTPS URLs, non-shortened YouTube playlist links, creator attribution rules, and alphabetical ordering.
- Produces byte-identical output from identical fixtures and never removes links on a single automated probe failure.

## Usage

```bash
# Offline self-test (required check; exits non-zero if any assertion fails)
python3 tools/course_checks/r10-t040.py --self-test

# One-command scoped maintenance report
python3 tools/course_checks/r10-t040.py --json
```
