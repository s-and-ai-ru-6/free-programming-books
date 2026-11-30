# R10-T045 checker

List: `books/free-programming-books-ml.md`

## Selected entries

- line 8: `* [XI_Computer_Science_Part_I](https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_1.pdf) - SCERT (PDF)`
- line 9: `* [XI_Computer_Science_Part_II](https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XI/CompSciencepart1/XI_Computer_Science_Part_II.pdf) - SCERT (PDF)`
- line 10: `* [XII_Computer_Science_Part_I](https://samagra.kite.kerala.gov.in/files/samagra-resource/uploads/tbookscmq/Class_XII/MAL_MED/Computer%20Science%20Part%201%20.pdf) - SCERT (PDF)`

## What it does

Checks the fields this list stores: title, URL, creator, format. `--live` sends one HEAD request per selected PDF (20 s timeout, sequential).

## Run

```bash
python3 tools/course_checks/r10-t045.py --self-test
python3 tools/course_checks/r10-t045.py
```
