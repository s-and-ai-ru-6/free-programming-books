# R10-T049 checker

List: `courses/free-courses-kn.md`

## Selected entries

- line 12: `* [C programming in Kannada](https://youtube.com/playlist?list=PLUZkVL-W-8GLVwteCNH_HNoIAhbfBHnLb) - script kiddie`
- line 13: `* [Complete C Language Course in KANNADA](https://youtube.com/playlist?list=PLjvPj4x59YBUYkNJr4kCKOXsP3NyM4-ik) - The Coding Class: Yuvaraj Madha`
- line 18: `* [CSS in Kannada (ಕನ್ನಡದಲ್ಲಿ) - Beginner to Advanced.](https://youtube.com/playlist?list=PLBGSzVCM24iHnpfOMnhuyiyEo_NGSxdPD) - DEBUG CODING`

## What it does

Labels a signed-out request: `playlist public without sign-in`, `sign-in required`, or `unverified`. Anything ambiguous is `unverified`. No cookies or credentials are stored. Payment is not detected automatically. `--live` fetches the three playlists sequentially.

## Run

```bash
python3 tools/course_checks/r10-t049.py --self-test
python3 tools/course_checks/r10-t049.py
```
