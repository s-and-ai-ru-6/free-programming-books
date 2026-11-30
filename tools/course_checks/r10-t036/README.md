# Turkish book catalogue offline check (R10-T036)

Run from the repository root with Python 3.

```sh
python3 tools/course_checks/r10-t036.py
python3 tools/course_checks/r10-t036.py --self-test
```

The checker reads the `Algoritma ve Veri Yapıları` section of
`books/free-programming-books-tr.md`. It reports the original line number for
each selected row, validates the PDF link and format marker, and checks the
linked author credit on the second row. It preserves URL text, including
percent-encoded characters, queries and fragments.

The assigned links are:

- [Algoritma ve Programlama Soru Bankası](https://ia601404.us.archive.org/34/items/algoritma-ve-programlama-soru-bankasi/algoritma-ve-programlama-soru-bankas%C4%B1.pdf)
- [Algoritma ve Programlamaya Giriş Ders Notları](https://ia601404.us.archive.org/12/items/algoritma-ve-programlamaya-giris-ders-notlari/Algoritma%20ve%20Programlamaya%20Giri%C5%9F%20Ders%20Notlar%C4%B1.pdf)
- [İbrahim Küçükkoç](http://ikucukkoc.baun.edu.tr), the second book's author. The catalogue now links to the [same profile over HTTPS](https://ikucukkoc.baun.edu.tr).

The offline fixtures cover valid rows, malformed Markdown, invalid URL escapes,
a missing author credit, and supported URL punctuation. Exit status `1` means
a validation or assertion failed. Exit status `2` means a usage or input error.
Availability is a separate manual check. [Verification evidence](../../../work/R10-T036/results.md)
