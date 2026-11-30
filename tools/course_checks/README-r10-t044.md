# R10-T044: Category Consistency (`more/free-programming-playgrounds.md`)

Scoped category placement and heading consistency checker for `more/free-programming-playgrounds.md`.

## Selected Entries

- Line 61 (`Algorithms`): **Data Structures Visualization** — `https://www.cs.usfca.edu/~galles/visualization/Algorithms.html`
- Line 62 (`Algorithms`): **The Algorithm Visualizer** — `https://algorithm-visualizer.org`
- Line 63 (`Algorithms`): **visualising data structures and algorithms through animation** — `https://visualgo.net/en`

## Behavior

- Maps the 3 selected entries to `### Algorithms` while preserving source line numbers.
- Detects repeated `###`/`####` headings and misplaced entries using verified subject evidence (never reclassifying entries solely from title keywords).
- Includes offline fixtures for valid placement (with a JavaScript-named algorithm visualizer), deliberately misplaced entries, and repeated headings.
- Never removes any link automatically on transient/TLS probe errors.

## Usage

```bash
# Offline self-test (required check; exits non-zero if any assertion fails)
python3 tools/course_checks/r10-t044.py --self-test

# Scoped category report on more/free-programming-playgrounds.md
python3 tools/course_checks/r10-t044.py --json
```
