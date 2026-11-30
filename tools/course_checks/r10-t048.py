#!/usr/bin/env python3
"""R10-T048: check bullet syntax, headings, spacing and ordering of the Kazakh course list."""
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIST = HERE.parents[1] / "courses/free-courses-kk.md"
FIXTURES = HERE / "fixtures/r10-t048"
ENTRY = re.compile(r"^\* \[(?P<title>[^\]]+)\]\((?P<url>(?:[^()\s]|\([^()\s]*\))+)\)(?: .*)?$")
INDEX = re.compile(r"^\s*\* \[(?P<title>[^\]]+)\]\(#[^)\s]+\)$")


def check(text):
    """Return [(line number, message)] following docs/CONTRIBUTING.md."""
    lines = text.split("\n")
    errors = []
    if not text.endswith("\n"):
        errors.append((len(lines), "file must end with a newline"))
    section, indexed, previous, last_section = None, [], None, None
    for number, line in enumerate(lines, 1):
        if line.startswith("#"):
            match = re.match(r"^(###|####) (?:<a [^>]*></a>)?(.+?)\s*$", line)
            if not match:
                errors.append((number, "heading must be ### or ####"))
                continue
            section, previous = match.group(2), None
            if number > 1 and (lines[max(0, number - 3):number - 1] != ["", ""]):
                errors.append((number, "need 2 blank lines before heading"))
            if number < len(lines) and (lines[number] != "" or lines[number + 1:number + 2] == [""]):
                errors.append((number, "need 1 blank line after heading"))
        elif line.lstrip().startswith(("* ", "- ", "+ ", "*[")):
            if section == "Index":
                match = INDEX.match(line)
                if match:
                    indexed.append(match["title"])
                else:
                    errors.append((number, "malformed index row"))
                continue
            match = ENTRY.match(line.rstrip())
            if not match:
                errors.append((number, "malformed row"))
                continue
            title = match["title"].casefold()
            if previous and title < previous:
                errors.append((number, "entry out of alphabetical order"))
            previous = title
            if lines[number - 2] == "" and lines[number - 3].startswith("*"):
                errors.append((number, "blank line between entries"))
            if section != last_section:
                if section not in indexed:
                    errors.append((number, "section missing from Index: %s" % section))
                elif last_section in indexed and section.casefold() < last_section.casefold():
                    errors.append((number, "section out of alphabetical order: %s" % section))
                last_section = section
    return errors


class SelfTest(unittest.TestCase):
    def read(self, name):
        return (FIXTURES / name).read_text(encoding="utf-8")

    def test_valid_non_english(self):
        text = self.read("valid.md")
        self.assertEqual(check(text), [])
        match = ENTRY.match(text.split("\n")[7])
        self.assertEqual((match["title"], match["url"]),
                         ("Бағдарламалау негіздері.", "https://example.org/view.php?id=1"))

    def test_malformed_rejected_with_line(self):
        self.assertEqual(check(self.read("malformed.md")), [
            (9, "malformed row"), (11, "blank line between entries"),
            (12, "entry out of alphabetical order"),
            (13, "need 2 blank lines before heading"),
            (15, "section missing from Index: Zig")])


def main():
    if "--self-test" in sys.argv:
        result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(SelfTest))
        return 0 if result.wasSuccessful() else 1
    errors = check(LIST.read_text(encoding="utf-8"))
    for number, message in errors:
        print("line %d: %s" % (number, message))
    print("%d problem(s) in %s" % (len(errors), LIST.name))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
