# R10-T046 checker

List: `casts/free-podcasts-screencasts-fi.md`

## Selected entries

- line 3: `* [Kahvit näppikselle](https://www.aalto.fi/fi/podcastit/podcast-kahvit-nappikselle) - Aalto-yliopisto (podcast)`
- line 4: `* [Koodarikuiskaajan podcast](https://koodarikuiskaaja.simplecast.com) - Elisa Heikura (podcast)`
- line 5: `* [Koodia pinnan alla](https://koodiapinnanalla.fi) - Markus Hjort ja Yrjö Kari-Koskinen (podcast)`

## What it does

Parses and validates `* [Title](url) - Creator (podcast|screencast)` rows. The self-test blocks socket connections and DNS, so it runs offline. `--live` is optional and never edits the list.

## Run

```bash
python3 tools/course_checks/r10-t046.py --self-test
python3 tools/course_checks/r10-t046.py
```
