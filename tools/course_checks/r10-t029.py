#!/usr/bin/env python3
"""R10-T029: access-requirement checker for the lectii.utm.md entries in
courses/free-courses-ro.md.

Offline: catalogue syntax/order/heading checks + classification of saved
observations (fixtures). Optional --live: one request per URL, sequential,
10 s timeout, fixed list of 3. Read-only: never edits or removes a link.
Unavailable resources are labelled 'unverified', never 'free' or 'broken'.
No credentials, cookies or page bodies are stored.
"""
import argparse, datetime, json, re, sys, time, unicodedata
from pathlib import Path
from urllib.parse import urlparse

TARGET_FILE = Path("courses/free-courses-ro.md")
ENTRIES = {
    "https://lectii.utm.md/courses/structuri-de-date-si-algoritmi/": "Structuri de Date și Algoritmi",
    "https://lectii.utm.md/courses/programarea-calculatoarelor/": "Programarea calculatoarelor",
    "https://lectii.utm.md/courses/programarea-orientata-pe-obiecte/": "Programarea Orientată pe Obiecte",
}
LABELS = {"login-required", "registration-signals", "payment-signals",
          "no-barrier-signals", "unverified"}

HEADING_RE = re.compile(r"^(#{1,6})\s+(\S.*?)\s*$")
BULLET_START_RE = re.compile(r"^\s*[*+-]\s")
ENTRY_RE = re.compile(r"^\* \[(?P<title>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)(?P<rest> \S.*)?$")
CRED_RE = re.compile(r"(password|passwd|pwd|token|apikey|api_key|secret|session)=", re.I)
ACCESS_KW = re.compile(r"login|log in|registration|register|sign.?up|account|payment|paid|autentific|înregistr|inregistr", re.I)
LOGIN_URL_RE = re.compile(r"/(wp-)?(login|signin|sign-in|auth|my-account)", re.I)
SIGNALS = {
    "login": re.compile(r"\blog ?in\b|sign ?in|autentific|conecteaz"),
    "registration": re.compile(r"register|sign ?up|create (an )?account|enrol|înscri|inscri|înregistr|inregistr"),
    "payment": re.compile(r"add to cart|buy now|checkout|cumpără|cumpara|\$\s?\d|€\s?\d"),
}


def fold(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).casefold()


def parse_headings(lines):
    return [(i, len(m.group(1)), m.group(2))
            for i, l in enumerate(lines, 1) if (m := HEADING_RE.match(l))]


def find_section(lines, entry_line):
    heads = parse_headings(lines)
    above = [h for h in heads if h[0] < entry_line]
    if not above:
        return 1, len(lines), "(no heading)"
    start, level, text = above[-1]
    end = len(lines)
    for ln, lvl, _ in heads:
        if ln > start and lvl <= level:
            end = ln - 1
            break
    return start, end, text


# ---------------- catalogue checks (offline) ----------------
def check_catalogue(text):
    lines = text.splitlines()
    out, locs = [], {}
    for url, title in ENTRIES.items():
        hits = [i for i, l in enumerate(lines, 1) if url in l]
        if not hits:
            out.append(("FAIL", 0, f"entry not found: {title!r} <{url}>"))
            continue
        if len(hits) > 1:
            out.append(("FAIL", hits[1], f"{title!r} appears {len(hits)} times (lines {hits})"))
        ln = hits[0]
        locs[url] = ln
        line = lines[ln - 1]
        m = ENTRY_RE.match(line)
        if not m:
            out.append(("FAIL", ln, "malformed entry: expected '* [Title](https://url)' optionally followed by ' text'"))
        else:
            if m.group("url") != url:
                out.append(("FAIL", ln, f"url changed: {m.group('url')!r}"))
            t = m.group("title")
            if t != title:
                if fold(t) == fold(title):
                    out.append(("WARN", ln, f"diacritic variant: {t!r} vs {title!r}"))
                else:
                    out.append(("FAIL", ln, f"title changed: {t!r} != {title!r}"))
        if CRED_RE.search(line):
            out.append(("FAIL", ln, "credential-like text in catalogue line"))
        if line != line.rstrip():
            out.append(("FAIL", ln, "trailing whitespace"))

    prev = None
    for ln, lvl, txt in parse_headings(lines):
        if prev is not None and lvl > prev + 1:
            out.append(("FAIL", ln, f"heading level jumps from H{prev} to H{lvl}: {txt!r}"))
        prev = lvl

    done = set()
    for url, ln in locs.items():
        start, end, head = find_section(lines, ln)
        if start in done:
            continue
        done.add(start)
        items = []
        for i in range(start + 1, end + 1):
            m = ENTRY_RE.match(lines[i - 1])
            if m:
                items.append((i, m.group("title")))
        for p in range(1, len(items)):
            if fold(items[p][1]) < fold(items[p - 1][1]):
                out.append(("FAIL", items[p][0],
                            f"out of order in {head!r}: {items[p][1]!r} before {items[p-1][1]!r}"))
                out.append(("INFO", items[p][0],
                            "proposed order: " + " | ".join(t for _, t in sorted(items, key=lambda x: fold(x[1])))))
                break

    if not any(l == "FAIL" for l, _, _ in out):
        out.append(("PASS", min(locs.values()), f"{len(locs)} entries OK"))
    return out


# ---------------- access classification ----------------
def classify(obs):
    err, st = obs.get("error"), obs.get("status")
    final, orig = obs.get("final_url") or "", obs.get("url") or ""
    if err or st is None:
        return "unverified", f"request failed: {err or 'no response'}", []
    if st >= 400:
        return "unverified", f"HTTP {st} (may be bot blocking or an access wall; not conclusive)", []
    if LOGIN_URL_RE.search(urlparse(final).path) and not LOGIN_URL_RE.search(urlparse(orig).path):
        return "login-required", f"redirected to {urlparse(final).path}", ["login-redirect"]
    text = (obs.get("text") or "").lower()
    sig = [k for k, rx in SIGNALS.items() if rx.search(text)]
    if "payment" in sig:
        return "payment-signals", "payment wording on landing page; verify manually", sig
    if sig:
        return "registration-signals", "login/registration wording on landing page; verify manually", sig
    return "no-barrier-signals", "no login/registration/payment wording on landing page (not proof of open access)", []


def access_review(text, obs_map):
    lines = text.splitlines()
    out = []
    for url, title in ENTRIES.items():
        obs = obs_map.get(url)
        hits = [i for i, l in enumerate(lines, 1) if url in l]
        if obs is None or not hits:
            continue
        ln = hits[0]
        m = ENTRY_RE.match(lines[ln - 1])
        notes = [n for n in re.findall(r"\(([^)]*)\)", (m.group("rest") or "") if m else "") if ACCESS_KW.search(n)]
        label, reason, _ = classify(obs)
        src = f"source: {url}"
        if label == "unverified":
            out.append(("INFO", ln, f"{title!r} unverified: {reason}; entry kept ({src})"))
        elif label != "no-barrier-signals" and not notes:
            out.append(("WARN", ln, f"{title!r}: {label} ({reason}) but description has no access note ({src})"))
        elif label == "no-barrier-signals" and notes:
            out.append(("WARN", ln, f"{title!r}: note {notes} but landing page shows no barrier; may be behind enrolment ({src})"))
        else:
            out.append(("INFO", ln, f"{title!r}: {label}, description consistent ({src})"))
    return out


def evidence_record(obs, label, reason, signals):
    p = urlparse(obs.get("final_url") or obs["url"])
    return {  # fixed keys only: no body, no cookies, no query strings
        "source_url": obs["url"],
        "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "http_status": obs.get("status"),
        "final_url": f"{p.scheme}://{p.netloc}{p.path}",
        "label": label, "reason": reason, "signals": signals,
    }


# ---------------- live (advisory) ----------------
def fetch(url):
    import urllib.request, urllib.error
    req = urllib.request.Request(url, headers={"User-Agent": "r10-t029-check (student coursework)"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            body = r.read(100000).decode("utf-8", "replace")
            return {"url": url, "status": r.status, "final_url": r.geturl(), "text": body, "error": None}
    except urllib.error.HTTPError as e:
        return {"url": url, "status": e.code, "final_url": url, "text": "", "error": None}
    except Exception as e:
        return {"url": url, "status": None, "final_url": url, "text": "", "error": str(e)}


def report(findings):
    for lvl, ln, msg in findings:
        print(f"[{lvl}] line {ln}: {msg}")
    return 1 if any(l == "FAIL" for l, _, _ in findings) else 0


def run_file(path, live, evidence_out):
    text = Path(path).read_text(encoding="utf-8")
    code = report(check_catalogue(text))
    if live:
        records, obs_map = [], {}
        for url in ENTRIES:  # fixed list, sequential (concurrency 1)
            obs = fetch(url)
            obs_map[url] = obs
            label, reason, sig = classify(obs)
            records.append(evidence_record(obs, label, reason, sig))
            time.sleep(1)
        report(access_review(text, obs_map))
        Path(evidence_out).parent.mkdir(parents=True, exist_ok=True)
        Path(evidence_out).write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[INFO] evidence written to {evidence_out}")
    return code


# ---------------- self-test ----------------
def self_test():
    fx = Path(__file__).resolve().parents[2] / "work/R10-T029/fixtures"
    failed = 0

    def rd(n):
        return (fx / n).read_text(encoding="utf-8")

    def verdict(name, ok, detail):
        nonlocal failed
        print(f"{name}: {detail} -> {'ok' if ok else 'MISMATCH'}")
        if not ok:
            failed += 1

    # catalogue fixtures: name -> (should_pass, expected FAIL line or None)
    cat = {"good.md": (True, None), "with_note.md": (True, None),
           "missing.md": (False, 0), "malformed.md": (False, 5),
           "unsorted.md": (False, 7), "cred_url.md": (False, 5)}
    for name, (sp, el) in cat.items():
        if not (fx / name).exists():
            verdict(name, False, "fixture missing"); continue
        fails = [ln for l, ln, _ in check_catalogue(rd(name)) if l == "FAIL"]
        ok = (not fails) == sp and (sp or el is None or el in fails)
        verdict(name, ok, f"expected {'pass' if sp else f'fail@{el}'}, actual {'pass' if not fails else f'fail@{fails}'}")

    # observation fixtures: name -> expected label
    obs_cases = {"obs_open.json": "no-barrier-signals", "obs_login_redirect.json": "login-required",
                 "obs_register.json": "registration-signals", "obs_payment.json": "payment-signals",
                 "obs_timeout.json": "unverified", "obs_403.json": "unverified"}
    labels = {}
    for name, exp in obs_cases.items():
        if not (fx / name).exists():
            verdict(name, False, "fixture missing"); continue
        obs = json.loads(rd(name))
        label, reason, sig = classify(obs)
        labels[name] = obs
        ok = label == exp and label in LABELS
        verdict(name, ok, f"expected {exp}, actual {label}")
        rec = json.dumps(evidence_record(obs, label, reason, sig), ensure_ascii=False)
        ok = set(json.loads(rec)) == {"source_url", "checked_at", "http_status", "final_url", "label", "reason", "signals"}
        ok = ok and (obs.get("text") or "\0") not in rec and "?" not in json.loads(rec)["final_url"]
        verdict(name + " evidence", ok, "fixed keys, no body, no query string")

    # unverified must never be called free or broken
        if "obs_timeout.json" in labels:
            if (fx / "good.md").exists():
                msgs = [
                    m.lower()
                    for _, _, m in access_review(
                        rd("good.md"),
                        {u: dict(labels["obs_timeout.json"], url=u) for u in ENTRIES}
                    )
                ]
                ok = bool(msgs) and all(
                    "unverified" in m and "broken" not in m and "free" not in m
                    for m in msgs
                )
                verdict("unverified wording", ok, "labelled unverified, not free/broken")
            else:
                verdict("unverified wording", False, "good.md fixture missing")

    # description vs evidence
    def warns(cat_name, obs_name):
        o = labels[obs_name]
        return [1 for l, _, _ in access_review(rd(cat_name), {u: dict(o, url=u) for u in ENTRIES}) if l == "WARN"]
    if {"obs_login_redirect.json", "obs_open.json"} <= set(labels):
        verdict("good.md + login", len(warns("good.md", "obs_login_redirect.json")) == 3, "3 warnings (missing access note)")
        verdict("with_note.md + login", len(warns("with_note.md", "obs_login_redirect.json")) == 1, "1 entry has no access note, 1 warning")
        verdict("with_note.md + open", len(warns("with_note.md", "obs_open.json")) == 2, "2 entries have notes, 2 warnings")

    print("SELF-TEST", "PASSED" if failed == 0 else "FAILED")
    return 0 if failed == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--file", default=str(TARGET_FILE))
    ap.add_argument("--live", action="store_true", help="3 sequential requests, 10 s timeout, advisory only")
    ap.add_argument("--evidence-out", default="work/R10-T029/live-evidence.json")
    a = ap.parse_args()
    sys.exit(self_test() if a.self_test else run_file(a.file, a.live, a.evidence_out))


if __name__ == "__main__":
    main()
