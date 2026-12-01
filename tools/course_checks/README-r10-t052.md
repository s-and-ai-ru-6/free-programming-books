# R10-T052: Redirect Verification Checker

- **Student:** Ayush Dangi (`2601010088`)
- **Task:** `R10-T052`
- **Target file:** `books/free-programming-books-ru.md` (`### 0 - Language Agnostic`)

## Selected Entries

1. **Введение в методы машинной обработки данных** — `https://mkurnosov.net/files/dsa-book-2020.pdf` (Line 84)
2. **Операционные системы** — `https://vseloved.github.io/pdf/os-ru.pdf` (Line 85)
3. **Документация по Markdown: Спецификация стандарта языка текстовой разметки** — `https://github.com/Cultus-Tenebrae/Markdown-documentation/releases/latest` (Line 135)

## Usage

Run offline self-tests:

```bash
python3 tools/course_checks/r10-t052.py --self-test
```

Run bounded live check (timeout 8s, max 5 redirects, sequential):

```bash
python3 tools/course_checks/r10-t052.py --live
```
