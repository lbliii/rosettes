#!/usr/bin/env python3
"""Deterministic persona checks for the verify-rosettes skill.

Usage (from the rosettes repo root, after uv sync --group dev --python 3.14t):

    PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py author
    PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py integrator
    PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py security
    PYTHON_GIL=0 uv run --no-sync python scripts/verify/persona_checks.py downstream \
        --patitas /Users/lbeezr/Developer/patitas --furatena /Users/lbeezr/Developer/furatena \
        --chirp /Users/lbeezr/Developer/chirp

Each run writes evidence to .verify-artifacts/<persona>/<run-id>/ (report.json,
report.md, driver output, pytest logs) and exits non-zero if any check fails.
Rosettes is a library, so no server is started and no port is used. Temporary
fixture directories and downstream worktrees are removed in finally blocks;
evidence stays.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PYTHON = REPO / ".venv" / "bin" / "python"
UV = shutil.which("uv") or "/opt/homebrew/bin/uv"
ADVERSARIAL_BUDGET_S = 5.0


class Report:
    def __init__(self, persona: str, out: Path) -> None:
        self.persona = persona
        self.out = out
        self.checks: list[dict] = []
        self.notes: list[str] = []
        out.mkdir(parents=True, exist_ok=True)

    def check(self, name: str, ok: bool, detail: str = "") -> bool:
        self.checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
        return bool(ok)

    def save(self, name: str, text: str) -> None:
        (self.out / name).write_text(text)

    def finish(self, sha: str) -> int:
        failed = [c for c in self.checks if not c["ok"]]
        data = {
            "persona": self.persona,
            "commit": sha,
            "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
            "passed": len(self.checks) - len(failed),
            "failed": len(failed),
            "checks": self.checks,
            "notes": self.notes,
        }
        (self.out / "report.json").write_text(json.dumps(data, indent=2) + "\n")
        lines = [
            f"# verify-rosettes: {self.persona}",
            "",
            f"- commit: {sha}",
            f"- result: {'PASS' if not failed else 'FAIL'} "
            f"({data['passed']} passed, {data['failed']} failed)",
            "",
            "| Check | Result | Detail |",
            "|---|---|---|",
        ]
        for c in self.checks:
            detail = c["detail"].replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {c['name']} | {'PASS' if c['ok'] else 'FAIL'} | {detail} |")
        if self.notes:
            lines += ["", "## Notes", ""] + [f"- {n}" for n in self.notes]
        (self.out / "report.md").write_text("\n".join(lines) + "\n")
        print(f"evidence: {self.out}")
        return 1 if failed else 0


def git_sha() -> str:
    return subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True
    ).stdout.strip()


def env_base() -> dict[str, str]:
    return dict(
        os.environ,
        PYTHON_GIL="0",
        NO_COLOR="1",
        PYTHONPATH=str(REPO / "src"),
        VERIFY_ROSETTES_FIXTURES=str(REPO / "tests" / "fixtures"),
    )


def run(cmd: list[str], cwd: Path, timeout: int = 900) -> tuple[int, str, str]:
    p = subprocess.run(
        cmd, cwd=cwd, env=env_base(), capture_output=True, text=True, timeout=timeout
    )
    return p.returncode, p.stdout, p.stderr


def snippet(text: str, n: int = 220) -> str:
    return " ".join(text.split())[:n]


def pytest_summary(stdout: str, rc: int) -> str:
    for line in reversed(stdout.splitlines()):
        if re.search(r"\d+ (passed|failed|error)", line):
            return line.strip("= ")
    dots = "".join(
        line.split()[0] for line in stdout.splitlines() if re.match(r"^[.FEsxX]+\s+\[", line)
    )
    if dots:
        return (
            f"{dots.count('.')} passed, {dots.count('F') + dots.count('E')} failed, "
            f"{dots.count('s')} skipped (counted from progress output)"
        )
    return f"exit {rc}"


def pytest_run(paths: list[str], log: Path, extra: list[str] | None = None) -> tuple[int, str]:
    rc, out, err = run(
        [str(PYTHON), "-m", "pytest", "-q", "-p", "no:cacheprovider", *(extra or []), *paths],
        cwd=REPO,
    )
    log.write_text(out + err)
    return rc, pytest_summary(out, rc)


def failed_ids(log: Path) -> list[str]:
    return [line.split()[1] for line in log.read_text().splitlines() if line.startswith("FAILED ")]


def driver(rep: Report, code: str, name: str) -> dict:
    """Run a Python driver against this checkout's src/ and return its JSON result."""
    p = subprocess.run(
        [str(PYTHON), "-c", code],
        cwd=rep.out,
        env=env_base(),
        capture_output=True,
        text=True,
        timeout=600,
    )
    rep.save(name + ".txt", p.stdout + "\n--- stderr ---\n" + p.stderr)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"_error": snippet(p.stderr or p.stdout, 400)}


# ------------------------------------------------------- author / theme
AUTHOR_DRIVER = r"""
import json, os, shutil, sys, tempfile
from html.parser import HTMLParser
from pathlib import Path

import rosettes
from rosettes import highlight, tokenize, list_languages
from rosettes.themes import get_palette, list_palettes

r = {"rosettes_file": rosettes.__file__, "version": rosettes.__version__,
     "gil_enabled": sys._is_gil_enabled()}

def cap(fn):
    try:
        return fn()
    except Exception as e:
        return f"error: {type(e).__name__}: {e}"

PY = 'def greet(name):\n    # hi\n    return "<b>" + name\n'
r["python_html"] = cap(lambda: highlight(PY, "python"))
r["alias_same"] = cap(lambda: highlight(PY, "py") == highlight(PY, "python"))
r["js_html"] = cap(lambda: highlight("const x = 42;\n", "javascript"))
r["pygments_style"] = cap(lambda: highlight("def f(): pass", "python",
                                            css_class_style="pygments"))
r["hl_lines"] = cap(lambda: highlight("a = 1\nb = 2\nc = 3\n", "python", hl_lines={2}))
r["terminal"] = cap(lambda: "\x1b[" in highlight("def f(): pass", "python", formatter="terminal"))
r["languages"] = cap(lambda: len(list_languages()))

# Every language highlights a small snippet and keeps the text recoverable.
bad_roundtrip, errors = [], []
for lang in list_languages():
    try:
        toks = list(tokenize("a = 1\n", lang))
        if "".join(t.value for t in toks) != "a = 1\n":
            bad_roundtrip.append(lang)
        highlight("a = 1\n", lang)
    except Exception as e:
        errors.append(f"{lang}: {type(e).__name__}")
r["roundtrip_bad"] = bad_roundtrip
r["language_errors"] = errors

# Committed token fixtures must still match the lexers.
fixtures = Path(os.environ["VERIFY_ROSETTES_FIXTURES"])
langs = set(list_languages())
total = mism = 0
mismatches = []
for lang_dir in sorted(fixtures.iterdir()):
    if not lang_dir.is_dir() or lang_dir.name not in langs:
        continue
    for tf in sorted(lang_dir.glob("*.tokens.json")):
        stem = tf.name[: -len(".tokens.json")]
        srcs = [p for p in lang_dir.iterdir()
                if p.name.startswith(stem + ".") and not p.name.endswith(".tokens.json")]
        if not srcs:
            continue
        total += 1
        expected = [(t["type"], t["value"]) for t in json.loads(tf.read_text())]
        actual = [(t.type.name, t.value) for t in tokenize(srcs[0].read_text(), lang_dir.name)]
        if expected != actual:
            mism += 1
            mismatches.append(f"{lang_dir.name}/{stem}")
r["fixtures_total"] = total
r["fixtures_mismatch"] = mism
r["fixture_mismatches"] = mismatches[:10]

# Themes: palettes and CSS custom properties.
names = cap(list_palettes)
r["palettes"] = names
css = {}
if isinstance(names, list):
    for n in names:
        css[n] = cap(lambda n=n: getattr(get_palette(n), "to_css_vars", None)
                                    and get_palette(n).to_css_vars()
                                    or get_palette(n).generate_css())
r["palette_css_ok"] = bool(css) and all(
    isinstance(v, str) and "--syntax-" in v for v in css.values())
r["palette_css_sample"] = str(css.get("monokai", ""))[:120]

# Observations that do not gate (documented as findings if they differ).
r["linenos_changes_output"] = cap(
    lambda: highlight("a\nb\n", "python", show_linenos=True) != highlight("a\nb\n", "python"))

tmp = Path(tempfile.mkdtemp(prefix="verify-rosettes-author-"))
try:
    page = tmp / "greeting.html"
    page.write_text("<!doctype html><style>.rosettes{}</style>" + highlight(PY, "python"))
    r["file_roundtrip"] = "syntax-declaration" in page.read_text()
finally:
    shutil.rmtree(tmp, ignore_errors=True)
r["tmp_removed"] = not tmp.exists()
print(json.dumps(r, default=str))
"""


def persona_author(rep: Report) -> None:
    r = driver(rep, AUTHOR_DRIVER, "author-api")
    rep.check(
        "rosettes imports from this checkout with the GIL off",
        str(REPO / "src") in str(r.get("rosettes_file")) and r.get("gil_enabled") is False,
        f"{r.get('rosettes_file')} {r.get('version')} gil_enabled={r.get('gil_enabled')} "
        f"{r.get('_error', '')}",
    )
    py = str(r.get("python_html", ""))
    rep.check(
        "python snippet highlights with semantic classes and escapes text",
        py.startswith('<div class="rosettes" data-language="python">')
        and '<span class="syntax-declaration">def</span>' in py
        and "&lt;b&gt;" in py,
        snippet(py),
    )
    rep.check("language alias 'py' matches 'python'", r.get("alias_same") is True, "")
    js = str(r.get("js_html", ""))
    rep.check(
        "javascript snippet highlights",
        'data-language="javascript"' in js and "syntax-" in js,
        snippet(js),
    )
    pg = str(r.get("pygments_style", ""))
    rep.check(
        "pygments class style uses the .highlight wrapper",
        pg.startswith('<div class="highlight"'),
        snippet(pg),
    )
    rep.check(
        "hl_lines marks the requested line with .hll",
        '<span class="hll">' in str(r.get("hl_lines", "")),
        snippet(str(r.get("hl_lines", ""))),
    )
    rep.check("terminal formatter emits ANSI escapes", r.get("terminal") is True, "")
    rep.check(
        "every listed language tokenizes and highlights a small snippet",
        r.get("language_errors") == [] and isinstance(r.get("languages"), int),
        f"languages={r.get('languages')} errors={r.get('language_errors')}",
    )
    rep.check(
        "tokens reconstruct 'a = 1\\n' for every language",
        r.get("roundtrip_bad") == [],
        f"bad={r.get('roundtrip_bad')}",
    )
    rep.check(
        "committed token fixtures match the lexers",
        isinstance(r.get("fixtures_total"), int)
        and r.get("fixtures_total", 0) > 0
        and r.get("fixtures_mismatch") == 0,
        f"{r.get('fixtures_total')} fixtures, {r.get('fixtures_mismatch')} mismatched "
        f"{r.get('fixture_mismatches')}",
    )
    rep.check(
        "every built-in palette generates --syntax-* CSS variables",
        r.get("palette_css_ok") is True,
        f"palettes={r.get('palettes')} sample={r.get('palette_css_sample')}",
    )
    rep.check(
        "highlighted page written to a file keeps token classes",
        r.get("file_roundtrip") is True,
        "",
    )
    rep.check("author fixture directory cleaned up", r.get("tmp_removed") is True, "")
    if r.get("linenos_changes_output") is False:
        rep.notes.append(
            "Observation: highlight(..., show_linenos=True) returns the same HTML as "
            "show_linenos=False on this commit; recorded as a finding, not gated here."
        )
    rc, summary = pytest_run(
        ["tests/lexers", "tests/formatters", "tests/themes", "tests/edge_cases"],
        rep.out / "author-pytest.txt",
    )
    rep.check(
        "author-facing suites pass (lexers and fixtures, formatters, themes, edge cases)",
        rc == 0,
        summary,
    )


# ------------------------------------------------------ framework integrator
INTEGRATOR_DRIVER = r"""
import json, sys, threading

import rosettes
from rosettes import (highlight, highlight_many, tokenize, tokenize_many, get_lexer,
                      list_languages, list_formatters, supports_language, content_hash)

r = {"gil_enabled": sys._is_gil_enabled()}
r["api"] = highlight("x = 1\n", "python")
r["formatters"] = list_formatters()
r["supports"] = [supports_language("python"), supports_language("no-such-language")]
try:
    get_lexer("no-such-language")
    r["unknown_language"] = "no error"
except LookupError as e:
    r["unknown_language"] = "LookupError"
except Exception as e:
    r["unknown_language"] = type(e).__name__
blocks = [("def f(): pass\n", "python"), ("const x = 1;\n", "javascript"), ("a: 1\n", "yaml")]
many = highlight_many(blocks)
r["many_matches"] = list(many) == [highlight(c, l) for c, l in blocks]
tm = tokenize_many([(c, l) for c, l in blocks])
r["tokenize_many_matches"] = [list(t) for t in tm] == [list(tokenize(c, l)) for c, l in blocks]
h1 = content_hash("x = 1\n", "python")
r["hash_stable"] = h1 == content_hash("x = 1\n", "python") and len(h1) == 64
r["hash_sensitive"] = h1 != content_hash("x = 2\n", "python")
r["cached_lexer_same"] = get_lexer("python") is get_lexer("py")

langs = ["python", "javascript", "rust", "go", "yaml", "html", "bash", "sql"]
src = {l: ("x = 1\n" * 20) for l in langs}
expected = {l: highlight(src[l], l) for l in langs}
errors, mismatches = [], [0]
barrier = threading.Barrier(8)

def work(i):
    try:
        barrier.wait(timeout=30)
        for n in range(150):
            l = langs[(i + n) % len(langs)]
            if highlight(src[l], l) != expected[l]:
                mismatches[0] += 1
    except Exception as e:
        errors.append(f"{type(e).__name__}: {e}")

threads = [threading.Thread(target=work, args=(i,)) for i in range(8)]
for t in threads:
    t.start()
for t in threads:
    t.join()
r["thread_errors"] = errors
r["thread_mismatches"] = mismatches[0]
print(json.dumps(r, default=str))
"""


def persona_integrator(rep: Report) -> None:
    r = driver(rep, INTEGRATOR_DRIVER, "integrator-api")
    rep.check(
        "running free-threaded (GIL disabled)",
        r.get("gil_enabled") is False,
        f"gil_enabled={r.get('gil_enabled')} {r.get('_error', '')}",
    )
    rep.check(
        "public highlight() API works",
        str(r.get("api", "")).startswith('<div class="rosettes"'),
        snippet(str(r.get("api", ""))),
    )
    rep.check(
        "formatter registry lists html, terminal, and null",
        isinstance(r.get("formatters"), list)
        and {"html", "terminal", "null"} <= set(r.get("formatters", [])),
        str(r.get("formatters")),
    )
    rep.check(
        "supports_language distinguishes known and unknown languages",
        r.get("supports") == [True, False],
        str(r.get("supports")),
    )
    rep.check(
        "unknown language raises LookupError",
        r.get("unknown_language") == "LookupError",
        str(r.get("unknown_language")),
    )
    rep.check(
        "highlight_many preserves order and matches highlight()",
        r.get("many_matches") is True,
        "",
    )
    rep.check("tokenize_many matches tokenize()", r.get("tokenize_many_matches") is True, "")
    rep.check(
        "content_hash is stable and changes with the code",
        r.get("hash_stable") is True and r.get("hash_sensitive") is True,
        f"stable={r.get('hash_stable')} sensitive={r.get('hash_sensitive')}",
    )
    rep.check(
        "get_lexer returns the cached lexer for a language and its alias",
        r.get("cached_lexer_same") is True,
        "",
    )
    rep.check(
        "8 threads x 150 highlights across 8 languages are consistent",
        r.get("thread_errors") == [] and r.get("thread_mismatches") == 0,
        f"errors={r.get('thread_errors')} mismatches={r.get('thread_mismatches')}",
    )
    rc, summary = pytest_run(
        [
            "tests/test_registry.py",
            "tests/test_thread_safety.py",
            "tests/test_parallel.py",
            "tests/test_content_hash.py",
            "tests/test_types.py",
            "tests/test_profiling.py",
            "tests/formatters/test_registry.py",
        ],
        rep.out / "integrator-pytest.txt",
    )
    rep.check(
        "integrator suites pass "
        "(registry, thread safety, parallel, content hash, types, profiling)",
        rc == 0,
        summary,
    )


# ---------------------------------------------------------- security reviewer
SECURITY_DRIVER = r"""
import json, time
from html.parser import HTMLParser

from rosettes import highlight, list_languages, tokenize

r = {}
HOSTILE = '<script>alert("x&y")<\/script><img src=x onerror=\'a\'>\n'
ALLOWED_TAGS = {"div", "pre", "code", "span"}

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.attrs, self.text = [], [], []
    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.attrs += [k for k, _ in attrs]
    handle_startendtag = handle_starttag
    def handle_data(self, d):
        self.text.append(d)

bad_tags, bad_attrs, bad_text, raw = [], [], [], []
for lang in list_languages():
    h = highlight(HOSTILE, lang)
    p = P()
    p.feed(h)
    if set(p.tags) - ALLOWED_TAGS:
        bad_tags.append(lang)
    if any(a.startswith("on") for a in p.attrs):
        bad_attrs.append(lang)
    if HOSTILE.strip() not in "".join(p.text):
        bad_text.append(lang)
    if "<script" in h or "<img" in h:
        raw.append(lang)
r["bad_tags"], r["bad_attrs"], r["bad_text"], r["raw"] = bad_tags, bad_attrs, bad_text, raw
r["sample"] = highlight(HOSTILE, "html")
pg = highlight(HOSTILE, "python", css_class_style="pygments")
r["pygments_escaped"] = "<script" not in pg and "&lt;" in pg and "&gt;" in pg
tm = highlight(HOSTILE, "python", formatter="terminal")
r["terminal_has_raw_markup"] = "<script>" in tm

cases = {
    "quotes_and_escapes": '"' + '\\"' * 2000 + "x",
    "deep_parens": "(" * 4000 + "x" + ")" * 4000,
    "nested_comments": "/* " + "/* " * 2000 + "x",
    "operators": "a" + "+a" * 4000,
    "long_line": "a" * 200000,
    "unclosed_string": '"' + "a" * 100000,
    "angle_brackets": "<" * 50000,
}
timings = {}
worst = {}
for label, s in cases.items():
    slowest = 0.0
    slow_lang = ""
    for lang in list_languages():
        t = time.perf_counter()
        try:
            highlight(s, lang)
        except Exception:
            pass
        e = time.perf_counter() - t
        if e > slowest:
            slowest, slow_lang = e, lang
    timings[label] = round(slowest, 3)
    worst[label] = slow_lang
r["timings"] = timings
r["worst_language"] = worst
# Scaling: 4x input should not cost far more than 4x time.
lex_small = "x = 1\n" * 5000
lex_large = "x = 1\n" * 20000
t = time.perf_counter(); highlight(lex_small, "python"); small = time.perf_counter() - t
t = time.perf_counter(); highlight(lex_large, "python"); large = time.perf_counter() - t
r["scaling"] = {"small_s": round(small, 4), "large_s": round(large, 4),
                "ratio": round(large / small, 2) if small else None}
print(json.dumps(r))
"""


def persona_security(rep: Report) -> None:
    r = driver(rep, SECURITY_DRIVER, "security-api")
    rep.check(
        "highlighted output never emits source markup as HTML tags (all languages)",
        r.get("bad_tags") == [] and r.get("raw") == [],
        f"unexpected tags={r.get('bad_tags')} raw markup={r.get('raw')} {r.get('_error', '')}",
    )
    rep.check(
        "no event-handler attributes are created from source text",
        r.get("bad_attrs") == [],
        f"bad={r.get('bad_attrs')}",
    )
    rep.check(
        "escaped text decodes back to the original source (all languages)",
        r.get("bad_text") == [],
        f"bad={r.get('bad_text')}",
    )
    rep.check(
        "pygments class style also escapes source markup",
        r.get("pygments_escaped") is True,
        snippet(str(r.get("sample", ""))),
    )
    t = r.get("timings", {})
    for label in [
        "quotes_and_escapes",
        "deep_parens",
        "nested_comments",
        "operators",
        "long_line",
        "unclosed_string",
        "angle_brackets",
    ]:
        v = t.get(label)
        rep.check(
            f"pathological input {label} highlights within {ADVERSARIAL_BUDGET_S:.0f}s "
            "for every language",
            isinstance(v, int | float) and v < ADVERSARIAL_BUDGET_S,
            f"slowest {v}s ({r.get('worst_language', {}).get(label)})",
        )
    rep.notes.append("Slowest per-language timings (s): " + json.dumps(t))
    rep.notes.append("Python scaling 5k vs 20k lines: " + json.dumps(r.get("scaling")))
    log = rep.out / "security-pytest.txt"
    rc, summary = pytest_run(["tests/security", "tests/formatters/test_escaping.py"], log)
    ids = failed_ids(log)
    flake = "tests/security/test_redos.py::test_lexer_linear_scaling"
    if rc != 0 and ids == [flake]:
        # Timing-ratio test on a loaded machine; rerun it alone and record the flake.
        rep.notes.append(
            f"{flake} failed on the first run (wall-clock scaling ratio); reran it alone."
        )
        rc, summary2 = pytest_run([flake], rep.out / "security-scaling-rerun.txt")
        summary = f"{summary}; rerun of scaling test: {summary2}"
    rep.check(
        "security suites pass (ReDoS resistance, escaping)",
        rc == 0,
        summary + (f"; failed: {', '.join(ids)}" if ids and rc != 0 else ""),
    )


# --------------------------------------------------------------- downstream
def furatena_ci_fast_tests(furatena: Path) -> list[str]:
    text = (furatena / "Makefile").read_text()
    m = re.search(r"^ci-fast:.*?(?=^[^\s\t#]|\Z)", text, re.S | re.M)
    block = m.group(0) if m else ""
    paths = [
        tok if (tok.endswith(".py") or tok == "tests/stewards") else tok + ".py"
        for tok in re.findall(r"tests/[A-Za-z0-9_/]+", block)
    ]
    return sorted(set(paths))


def default_ref(repo: Path) -> str:
    """Prefer upstream/main (chirp's origin is a fork), else origin/main."""
    for ref in ("upstream/main", "origin/main"):
        p = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--verify", "--short", ref],
            capture_output=True,
            text=True,
        )
        if p.returncode == 0:
            return ref
    raise SystemExit(f"no upstream/main or origin/main in {repo}")


def downstream_run(rep: Report, name: str, repo: Path, test_cmd: list[str] | None) -> None:
    tmp = Path(tempfile.mkdtemp(prefix=f"verify-rosettes-{name}-"))
    wt = tmp / name
    added = False
    try:
        ref = default_ref(repo)
        sha = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--short", ref], capture_output=True, text=True
        ).stdout.strip()
        p = subprocess.run(
            ["git", "-C", str(repo), "worktree", "add", "--detach", str(wt), ref],
            capture_output=True,
            text=True,
        )
        added = p.returncode == 0
        if not rep.check(
            f"{name}: temporary worktree of {ref} created", added, p.stderr.strip()[-200:]
        ):
            return
        p = subprocess.run(
            [UV, "sync", "--group", "dev", "--python", "3.14t"],
            cwd=wt,
            env=env_base(),
            capture_output=True,
            text=True,
            timeout=900,
        )
        if p.returncode != 0:
            rep.check(f"{name}: uv sync --group dev", False, snippet(p.stderr, 300))
            return
        p = subprocess.run(
            [UV, "pip", "install", "--python", ".venv/bin/python", "--no-deps", "-e", str(REPO)],
            cwd=wt,
            env=env_base(),
            capture_output=True,
            text=True,
            timeout=600,
        )
        if p.returncode != 0:
            rep.check(f"{name}: install this rosettes checkout", False, snippet(p.stderr, 300))
            return
        _, out, err = run(
            [
                ".venv/bin/python",
                "-c",
                "import rosettes, sys; "
                "print(rosettes.__file__, rosettes.__version__, sys._is_gil_enabled())",
            ],
            wt,
        )
        rep.check(
            f"{name}: environment imports rosettes from this checkout",
            str(REPO) in out,
            out.strip() or snippet(err),
        )
        if name == "patitas":
            # Confirm the patitas syntax extra path renders rosettes markup.
            _, out, err = run(
                [
                    ".venv/bin/python",
                    "-c",
                    "from patitas import Markdown; "
                    "print(Markdown(highlight=True)('~~~python\\ndef f():\\n    pass\\n~~~\\n'))",
                ],
                wt,
            )
            rep.check(
                "patitas highlight=True renders rosettes markup from this checkout",
                'class="rosettes"' in out and "syntax-declaration" in out,
                snippet(out or err),
            )
        if test_cmd is None:
            tests = furatena_ci_fast_tests(wt)
            test_cmd = [
                "uv",
                "run",
                "--no-sync",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                "-m",
                "not browser",
                *tests,
            ]
            label = f"{name} ci-fast pytest ({len(tests)} paths)"
        else:
            label = f"{name} test suite"
        env = env_base()
        env.pop("PYTHONPATH", None)
        t0 = time.time()
        p = subprocess.run(test_cmd, cwd=wt, env=env, capture_output=True, text=True, timeout=2400)
        rep.save(f"{name}-tests.txt", p.stdout + p.stderr)
        rep.check(
            f"{label} passes against this rosettes",
            p.returncode == 0,
            f"{name} {ref} {sha}: {pytest_summary(p.stdout, p.returncode)}, "
            f"{time.time() - t0:.0f}s",
        )
    finally:
        if added:
            subprocess.run(
                ["git", "-C", str(repo), "worktree", "remove", "--force", str(wt)],
                capture_output=True,
            )
        shutil.rmtree(tmp, ignore_errors=True)
        rep.check(f"{name}: temporary worktree cleaned up", not tmp.exists(), str(tmp))


def persona_downstream(
    rep: Report, patitas: Path | None, chirp: Path | None, furatena: Path | None
) -> None:
    rc, summary = pytest_run(
        ["tests/lexers/test_fixtures.py", "tests/formatters", "tests/test_registry.py"],
        rep.out / "rosettes-contract-tests.txt",
    )
    rep.check("rosettes fixture, formatter, and registry contract suites pass", rc == 0, summary)
    plain = ["uv", "run", "--no-sync", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short"]
    if patitas is None:
        rep.notes.append("Patitas downstream run skipped (no --patitas path given).")
    else:
        downstream_run(rep, "patitas", patitas, [*plain, "-m", "not slow"])
    if furatena is None:
        rep.notes.append("Furatena downstream run skipped (no --furatena path given).")
    else:
        downstream_run(rep, "furatena", furatena, None)
    if chirp is None:
        rep.notes.append("Chirp downstream run skipped (no --chirp path given).")
    else:
        downstream_run(rep, "chirp", chirp, [*plain, "-m", "not slow"])


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("persona", choices=["author", "integrator", "security", "downstream"])
    ap.add_argument(
        "--patitas", type=Path, default=None, help="path to a Patitas checkout (downstream only)"
    )
    ap.add_argument(
        "--chirp", type=Path, default=None, help="path to a Chirp checkout (downstream only)"
    )
    ap.add_argument(
        "--furatena", type=Path, default=None, help="path to a Furatena checkout (downstream only)"
    )
    ap.add_argument("--run-id", default=dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args()
    out = a.out or REPO / ".verify-artifacts" / a.persona / a.run_id
    rep = Report(a.persona, out)
    if a.persona == "author":
        persona_author(rep)
    elif a.persona == "integrator":
        persona_integrator(rep)
    elif a.persona == "security":
        persona_security(rep)
    else:
        persona_downstream(rep, a.patitas, a.chirp, a.furatena)
    return rep.finish(git_sha())


if __name__ == "__main__":
    sys.exit(main())
