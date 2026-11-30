# Dutch podcast metadata check (R10-T035)

Run from the repository root with Python 3.

```sh
python3 tools/course_checks/r10-t035.py
python3 tools/course_checks/r10-t035.py --self-test
```

The checker reads only the Podcasts section of `casts/free-podcasts-screencasts-nl.md`.
It checks the title, URL, creator credit and format for the assigned
[Code Klets entry](https://open.spotify.com/show/0Sf8c3aGZmtGiNUEwgDTSu?si=bc273e44deae4584),
and flags the assigned [TDS Team entry](https://open.spotify.com/show/63diy2DtpHzQfeNVxAPZgU)
if it appears in the Dutch section. Catalogue findings include one-based line numbers
for entries present in the input. The checker runs offline against values recorded
in the [metadata evidence table](../../../work/R10-T035/metadata.md).

The fixtures exercise valid metadata, a missing creator credit and a misplaced English
podcast. Exit status `1` indicates a catalogue error or failed fixture assertion.
Exit status `2` indicates a usage or input error.
