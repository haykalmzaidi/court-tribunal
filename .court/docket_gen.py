#!/usr/bin/env python
"""Regenerate the read-only docket.html mirror for one court simulation folder.

Usage: python docket_gen.py <case-master-folder>

All input cases are strictly real, non-fictional cases governed by actual
existing law, while all derived tribunal proceedings and verdicts are strictly
theoretical simulation outputs for educational and analytical study (no fictional
elements and no real-world enforcement or execution). The plain files remain the
source of truth. This script only reads them and writes docket.html inside the
same folder, rendering records into an accessible, bar/court-formatted offline
mirror with no fetch calls or external dependencies.
"""
import datetime
import html
import json
import os
import re
import sys

PHASE_ORDER = [
    ("case.md", "Case record", 0),
    ("state.json", "Trial state", 0),
    ("briefs", "Briefs", 1),
    ("discovery", "Discovery", 2),
    ("blueprint.json", "Domain blueprint", 2),
    ("panel.json", "Jury panel", 2),
    ("opening", "Opening", 3),
    ("rebuttal", "Rebuttal", 4),
    ("jury", "Jury", 5),
    ("judge", "Judge ruling", 6),
    ("tally.json", "Calibrated tally", 7),
    ("VERDICT.md", "Final verdict", 8),
]

PHASE_TITLES = {
    0: "Case Record & Trial State",
    1: "Briefs of Counsel",
    2: "Discovery & Jury Panel",
    3: "Opening Statements of Counsel",
    4: "Rebuttal Arguments",
    5: "Jury Deliberations & Opinions",
    6: "Judicial Ruling",
    7: "Calibrated Tally",
    8: "Final Verdict",
    9: "Supplemental Record",
}

UNIVERSAL_PHASE_TITLES = {
    0: "Question Record & Review State",
    1: "Review Memos",
    2: "Discovery & Reviewer Panel",
    3: "Opening Analyses",
    4: "Counter-Analyses",
    5: "Independent Reviews & Opinions",
    6: "Synthesis Ruling",
    7: "Calibrated Tally",
    8: "Final Synthesis",
    9: "Supplemental Record",
}

UNIVERSAL_RECORD_LABELS = {
    "Case record": "Question record",
    "Trial state": "Review state",
    "Jury panel": "Reviewer panel",
    "Briefs": "Review memos",
    "Opening": "Opening analyses",
    "Rebuttal": "Counter-analyses",
    "Jury": "Independent reviews",
    "Judge ruling": "Synthesis ruling",
    "Final verdict": "Final synthesis",
}

_UNIVERSAL_SEGMENTS = {
    "prosecution": "critical",
    "defense": "supporting",
    "jury": "panel",
    "judge": "synthesis",
}


def display_label(label, universal):
    return UNIVERSAL_RECORD_LABELS.get(label, label) if universal else label


def display_rel(rel, universal):
    """Human-facing record name. Internal file paths stay untouched on disk."""
    if not universal:
        return rel
    parts = []
    for part in rel.replace("\\", "/").split("/"):
        stem, dot, ext = part.partition(".")
        stem = re.sub(r"^juror-(\d+)$", r"review-\1", _UNIVERSAL_SEGMENTS.get(stem, stem))
        parts.append(stem + dot + ext)
    return "/".join(parts)

SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules", ".idea", ".vscode"}
SKIP_FILES = {"docket.html", ".DS_Store", "Thumbs.db", "desktop.ini"}

LATEX_SYMBOLS = {
    "Pr": "Pr",
    "log": "log",
    "ln": "ln",
    "exp": "exp",
    "max": "max",
    "min": "min",
    "sup": "sup",
    "inf": "inf",
    "lim": "lim",
    "arg": "arg",
    "det": "det",
    "dim": "dim",
    "times": "×",
    "cdot": "·",
    "ast": "*",
    "div": "÷",
    "pm": "±",
    "mp": "∓",
    "approx": "≈",
    "cong": "≅",
    "equiv": "≡",
    "neq": "≠",
    "ne": "≠",
    "le": "≤",
    "leq": "≤",
    "ge": "≥",
    "geq": "≥",
    "ll": "≪",
    "gg": "≫",
    "sim": "~",
    "simeq": "≃",
    "propto": "∝",
    "to": "→",
    "rightarrow": "→",
    "longrightarrow": "→",
    "leftarrow": "←",
    "leftrightarrow": "↔",
    "Rightarrow": "⇒",
    "Longrightarrow": "⇒",
    "Leftarrow": "⇐",
    "Leftrightarrow": "⇔",
    "iff": "⟺",
    "mapsto": "↦",
    "in": "∈",
    "notin": "∉",
    "ni": "∋",
    "subset": "⊂",
    "subseteq": "⊆",
    "supset": "⊃",
    "supseteq": "⊇",
    "cup": "∪",
    "cap": "∩",
    "emptyset": "∅",
    "varnothing": "∅",
    "forall": "∀",
    "exists": "∃",
    "nexists": "∄",
    "neg": "¬",
    "lnot": "¬",
    "land": "∧",
    "wedge": "∧",
    "lor": "∨",
    "vee": "∨",
    "sum": "∑",
    "prod": "∏",
    "int": "∫",
    "oint": "∮",
    "partial": "∂",
    "nabla": "∇",
    "infty": "∞",
    "mid": "|",
    "parallel": "‖",
    "perp": "⊥",
    "angle": "∠",
    "degree": "°",
    "dots": "…",
    "ldots": "…",
    "cdots": "⋯",
    "vdots": "⋮",
    "ddots": "⋱",
    "because": "∵",
    "therefore": "∴",
    "alpha": "α",
    "beta": "β",
    "gamma": "γ",
    "delta": "δ",
    "epsilon": "ε",
    "varepsilon": "ε",
    "zeta": "ζ",
    "eta": "η",
    "theta": "θ",
    "vartheta": "ϑ",
    "iota": "ι",
    "kappa": "κ",
    "lambda": "λ",
    "mu": "μ",
    "nu": "ν",
    "xi": "ξ",
    "pi": "π",
    "varpi": "ϖ",
    "rho": "ρ",
    "varrho": "ϱ",
    "sigma": "σ",
    "varsigma": "ς",
    "tau": "τ",
    "upsilon": "υ",
    "phi": "φ",
    "varphi": "ϕ",
    "chi": "χ",
    "psi": "ψ",
    "omega": "ω",
    "Gamma": "Γ",
    "Delta": "Δ",
    "Theta": "Θ",
    "Lambda": "Λ",
    "Xi": "Ξ",
    "Pi": "Π",
    "Sigma": "Σ",
    "Upsilon": "Υ",
    "Phi": "Φ",
    "Psi": "Ψ",
    "Omega": "Ω",
}

LATEX_TEXT_WRAPPERS = (
    "text",
    "textrm",
    "textup",
    "textit",
    "textbf",
    "mathrm",
    "mathbf",
    "mathit",
    "mathsf",
    "mathtt",
    "mathcal",
    "mathbb",
    "operatorname",
    "emph",
    "mbox",
)

SUB_OPEN = "\x01SUBO\x01"
SUB_CLOSE = "\x01SUBC\x01"
SUP_OPEN = "\x01SUPO\x01"
SUP_CLOSE = "\x01SUPC\x01"
ESC_STAR = "\x01STAR\x01"


def to_roman(num):
    vals = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ]
    out = []
    n = max(1, int(num))
    for v, sym in vals:
        while n >= v:
            out.append(sym)
            n -= v
    return "".join(out)


def classify(rel):
    rel = rel.replace("\\", "/")
    if rel == "case.md":
        return "Case record", 0
    if rel == "state.json":
        return "Trial state", 0
    if rel == "blueprint.json":
        return "Domain blueprint", 2
    if rel == "panel.json":
        return "Jury panel", 2
    if rel == "tally.json":
        return "Calibrated tally", 7
    if rel == "VERDICT.md":
        return "Final verdict", 8
    top = rel.split("/")[0]
    for key, label, order in PHASE_ORDER:
        if top == key:
            return label, order
    return "Record", 9


def gather(case_dir):
    rows = []
    for root, dirs, files in os.walk(case_dir):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if name in SKIP_FILES:
                continue
            path = os.path.join(root, name)
            rel = os.path.relpath(path, case_dir).replace("\\", "/")
            label, order = classify(rel)
            try:
                mtime = os.path.getmtime(path)
            except OSError:
                mtime = 0.0
            rows.append((order, rel, label, path, mtime))
    rows.sort(key=lambda r: (r[0], r[1]))
    return rows


def load_json_safe(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def phase_status(case_dir, rows, state_data=None):
    counts = {}
    for _, rel, _, path, _ in rows:
        base = os.path.basename(rel)
        if base.startswith(".") and os.path.getsize(path) == 0:
            continue
        top = rel.split("/")[0]
        counts[top] = counts.get(top, 0) + 1

    jury_n = 12
    if isinstance(state_data, dict):
        jury_val = state_data.get("jury")
        if isinstance(jury_val, list) and len(jury_val) > 0:
            jury_n = len(jury_val)
        elif isinstance(jury_val, int) and jury_val > 0:
            jury_n = jury_val
        elif isinstance(state_data.get("jury_size"), int) and state_data.get("jury_size") > 0:
            jury_n = state_data["jury_size"]

    universal = isinstance(state_data, dict) and state_data.get("domain_mode") == "universal"
    phases = [
        ("Question record" if universal else "Case record", counts.get("case.md", 0), 1, 0),
        ("Review memos" if universal else "Briefs", counts.get("briefs", 0), 0, 1),
        ("Discovery gatekeeper", counts.get("discovery", 0), 1, 2),
        ("Opening analyses" if universal else "Opening counsel", counts.get("opening", 0), 2, 3),
        ("Counter-analyses" if universal else "Rebuttal counsel", counts.get("rebuttal", 0), 2, 4),
        ("Reviewers" if universal else "Jurors", counts.get("jury", 0), jury_n, 5),
        ("Synthesis chair" if universal else "Judge", counts.get("judge", 0), 1, 6),
        ("Final synthesis" if universal else "Verdict", counts.get("VERDICT.md", 0), 1, 8),
    ]
    out = []
    for label, have, need, order in phases:
        if need == 0:
            status = "RECORDED" if have else "NOT STARTED"
        elif have >= need:
            status = "COMPLETE"
        elif have:
            status = "IN PROGRESS"
        else:
            status = "PENDING"
        out.append((label, have, need, status, order))
    return out


def read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    if b"\x00" in raw:
        return None
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        try:
            text = raw.decode("cp1252")
        except UnicodeDecodeError:
            text = raw.decode("utf-8", errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


# ---------------------------------------------------------------------------
# AI / Codex / LaTeX Artifact Sanitization
# ---------------------------------------------------------------------------

def _extract_braced(s, idx):
    n = len(s)
    while idx < n and s[idx] == " ":
        idx += 1
    if idx >= n:
        return "", idx
    if s[idx] == "{":
        depth = 0
        start = idx + 1
        i = idx
        while i < n:
            ch = s[i]
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return s[start:i], i + 1
            i += 1
        return s[start:], n
    if s[idx] == "\\" and idx + 1 < n:
        m = re.match(r"\\[A-Za-z]+|\\.", s[idx:])
        if m:
            tok = m.group(0)
            return tok, idx + len(tok)
    return s[idx], idx + 1


def _replace_fracs(expr):
    for _ in range(50):
        idx = expr.find("\\frac")
        if idx == -1:
            idx = expr.find("\\dfrac")
            cmd_len = 6
        else:
            cmd_len = 5
        if idx == -1:
            idx = expr.find("\\tfrac")
            cmd_len = 6
        if idx == -1:
            break
        if idx + cmd_len < len(expr) and expr[idx + cmd_len].isalpha():
            break
        num, pos = _extract_braced(expr, idx + cmd_len)
        den, pos = _extract_braced(expr, pos)
        num_c = num.strip()
        den_c = den.strip()
        if any(c in num_c for c in " +-*/="):
            num_c = "(%s)" % num_c
        if any(c in den_c for c in " +-*/="):
            den_c = "(%s)" % den_c
        expr = expr[:idx] + ("%s/%s" % (num_c, den_c)) + expr[pos:]
    return expr


def _replace_sqrt(expr):
    for _ in range(50):
        m = re.search(r"\\sqrt(?:\[([^\]]+)\])?", expr)
        if not m:
            break
        root_n = m.group(1)
        inner, pos = _extract_braced(expr, m.end())
        inner = inner.strip()
        rep = ("(%s)√(%s)" % (root_n, inner)) if root_n else ("√(%s)" % inner)
        if not root_n and len(inner) == 1:
            rep = "√" + inner
        expr = expr[:m.start()] + rep + expr[pos:]
    return expr


def _replace_bars(expr):
    for _ in range(20):
        m = re.search(r"\\bar(?![A-Za-z])", expr)
        if not m:
            break
        inner, pos = _extract_braced(expr, m.end())
        inner = inner.strip()
        sym = re.sub(r"\\([A-Za-z]+)", lambda sm: LATEX_SYMBOLS.get(sm.group(1), sm.group(0)), inner)
        expr = expr[:m.start()] + (sym + "\u0304") + expr[pos:]
    return expr


def _unwrap_latex_wrappers(expr):
    pattern = re.compile(r"\\(" + "|".join(LATEX_TEXT_WRAPPERS) + r")(?![A-Za-z])")
    for _ in range(50):
        m = pattern.search(expr)
        if not m:
            break
        inner, pos = _extract_braced(expr, m.end())
        expr = expr[:m.start()] + inner + expr[pos:]
    return expr


def _replace_sub_sup(expr, allow_sub_sup=True):
    out = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch in ("_", "^") and i + 1 < n and (i == 0 or expr[i - 1] != "\\"):
            arg, next_i = _extract_braced(expr, i + 1)
            arg_clean = arg.strip()
            if allow_sub_sup and arg_clean:
                if ch == "_":
                    out.append(SUB_OPEN + arg_clean + SUB_CLOSE)
                else:
                    out.append(SUP_OPEN + arg_clean + SUP_CLOSE)
            else:
                if len(arg_clean) > 1:
                    out.append(ch + "(" + arg_clean + ")")
                else:
                    out.append(ch + arg_clean)
            i = next_i
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def latex_to_text(expr, allow_sub_sup=True, protect_star=True):
    s = expr.strip()
    if not s:
        return ""
    s = re.sub(r"\\(?:left|right|big|Big|bigg|Bigg|bigl|bigr|Bigl|Bigr)\b", "", s)
    s = _replace_fracs(s)
    s = _replace_sqrt(s)
    s = _replace_bars(s)
    s = _unwrap_latex_wrappers(s)
    s = re.sub(r"\\(?:quad|qquad|,|;|!|:)\b", " ", s)
    s = s.replace("\\,", " ").replace("\\;", " ").replace("\\!", "").replace("\\ ", " ")
    s = s.replace("\\%", "%").replace("\\$", "$").replace("\\&", "&")
    s = s.replace("\\_", "_").replace("\\{", "{").replace("\\}", "}")
    s = s.replace("\\|", "‖")

    def _sym_sub(m):
        cmd = m.group(1)
        return LATEX_SYMBOLS.get(cmd, m.group(0))

    s = re.sub(r"\\([A-Za-z]+)(?![A-Za-z])", _sym_sub, s)
    s = _replace_sub_sup(s, allow_sub_sup=allow_sub_sup)
    if protect_star:
        s = re.sub(r"\s\*\s", " × ", s)
        s = s.replace("*", ESC_STAR)
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def unwrap_whole_markdown_fence(text):
    lines = text.split("\n")
    first_idx = None
    last_idx = None
    for i, ln in enumerate(lines):
        if ln.strip():
            if first_idx is None:
                first_idx = i
            last_idx = i
    if first_idx is None or first_idx == last_idx:
        return text
    first = lines[first_idx].strip()
    last = lines[last_idx].strip()
    m = re.match(r"^(`{3,}|~{3,})\s*(?:markdown|md|txt|text)?\s*$", first, re.IGNORECASE)
    if not m:
        return text
    fence_char = m.group(1)[0]
    fence_len = len(m.group(1))
    if not re.match(r"^" + re.escape(fence_char) + r"{" + str(fence_len) + r",}\s*$", last):
        return text
    for i in range(first_idx + 1, last_idx):
        if re.match(r"^\s*" + re.escape(fence_char) + r"{" + str(fence_len) + r",}\s*$", lines[i]):
            return text
    return "\n".join(lines[first_idx + 1:last_idx])


def strip_control_and_citations(text):
    if not text:
        return ""
    text = text.replace("\ufeff", "")
    text = re.sub(r"[\u200b-\u200d\u2060\ufffc]", "", text)
    text = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", text)
    text = re.sub(r"\x1b\[[0-9;?]*[ -/]*[@-~]", "", text)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    text = re.sub(r"\ue200.*?\ue201", "", text, flags=re.DOTALL)
    text = re.sub(r"[\ue200-\ue2ff]", "", text)
    text = re.sub(r"【\d+(?::\d+)?†[^】]*】", "", text)
    return text


def _is_probable_inline_math(inner):
    if not inner or "\n" in inner:
        return False
    stripped = inner.strip()
    if not stripped:
        return False
    if re.match(r"^\d", stripped):
        without_cmds = re.sub(r"\\[A-Za-z]+", "", stripped)
        has_math_ops = any(c in stripped for c in ("\\", "=", "<", ">", "^", "_", "{", "}"))
        if re.search(r"[A-Za-z]{2,}", without_cmds) and not has_math_ops:
            return False
    return True


def clean_ai_artifacts(text, mode="markdown", allow_sub_sup=True):
    """Sanitize AI/Codex formatting, ANSI, citation, stray punctuation, and LaTeX artifacts."""
    text = strip_control_and_citations(text)
    if mode == "markdown":
        text = unwrap_whole_markdown_fence(text)

    protected = []

    def _protect(pattern, src, flags=0):
        def _repl(m):
            tok = "\x00PROT%d\x00" % len(protected)
            protected.append(m.group(0))
            return tok
        return re.sub(pattern, _repl, src, flags=flags)

    if mode == "markdown":
        # Protect fenced code blocks first, then inline code, then URLs.
        text = _protect(r"(?m)^[ \t]{0,3}(`{3,}|~{3,})[^\n]*\n.*?\n[ \t]{0,3}\1[ \t]*$", text, flags=re.DOTALL)
        text = _protect(r"`+[^`\n]+`+", text)

    text = _protect(r"(?:https?|file|ftp)://[^\s<>)\]]+|mailto:[^\s<>)\]]+", text)

    # Remove HTML comments left by agents in prose.
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)

    # Protect escaped dollar signs (\$500) before math delimiter scanning.
    esc_dollar_tok = "\x00ESCDOL\x00"
    text = text.replace("\\$", esc_dollar_tok)

    # Convert display math $$...$$ and \[...\] and inline \(...\)
    text = re.sub(
        r"\$\$(.+?)\$\$",
        lambda m: latex_to_text(m.group(1), allow_sub_sup=allow_sub_sup, protect_star=(mode == "markdown")),
        text,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"\\\[(.+?)\\\]",
        lambda m: latex_to_text(m.group(1), allow_sub_sup=allow_sub_sup, protect_star=(mode == "markdown")),
        text,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"\\\((.+?)\\\)",
        lambda m: latex_to_text(m.group(1), allow_sub_sup=allow_sub_sup, protect_star=(mode == "markdown")),
        text,
        flags=re.DOTALL,
    )

    # Convert inline $...$ only when it is math, preserving currency ($50,000, $100 and $200).
    def _inline_math_sub(m):
        inner = m.group(1)
        if _is_probable_inline_math(inner):
            return latex_to_text(inner, allow_sub_sup=allow_sub_sup, protect_star=(mode == "markdown"))
        return m.group(0)

    text = re.sub(r"(?<!\$)\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\d)", _inline_math_sub, text)

    # Clean stray LaTeX symbols that LLMs occasionally emit bare in prose.
    text = _replace_bars(text)
    text = text.replace("\\%", "%").replace("\\/", "/")
    bare_cmds = "|".join(re.escape(k) for k in LATEX_SYMBOLS)
    text = re.sub(
        r"(?<=[\s(\[])\\(" + bare_cmds + r")(?![A-Za-z])",
        lambda m: LATEX_SYMBOLS[m.group(1)],
        text,
    )

    # Clean stray Codex/AI punctuation artifacts such as "/:" or ":/" outside URLs & code.
    text = re.sub(r"(?m)^[ \t]*(?:/:|:/)[ \t]*$\n?", "", text)
    text = re.sub(r"([A-Za-z0-9)\]])[ \t]*/:(?=[\s.,;]|$)", r"\1:", text)
    text = re.sub(r"[ \t]+/:(?=[\s.,;]|$)", ":", text)
    text = re.sub(r"([A-Za-z0-9)\]])[ \t]*:/(?=[\s.,;]|$)", r"\1:", text)

    # Clean Pandoc/MkDocs ::: admonition fences if emitted in prose.
    if mode == "markdown":
        text = re.sub(r"(?m)^:::[ \t]*([A-Za-z][A-Za-z0-9 _-]*)[ \t]*$", r"**\1:**", text)
        text = re.sub(r"(?m)^:::[ \t]*$\n?", "", text)

    text = text.replace(esc_dollar_tok, "$")

    for i, orig in enumerate(protected):
        text = text.replace("\x00PROT%d\x00" % i, orig)

    return text


# ---------------------------------------------------------------------------
# YAML Frontmatter & Markdown -> Legal HTML Renderer
# ---------------------------------------------------------------------------

def extract_frontmatter(text):
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, text
    end_idx = None
    for i in range(1, min(len(lines), 45)):
        if lines[i].strip() in ("---", "..."):
            end_idx = i
            break
    if end_idx is None:
        return None, text
    meta = []
    for ln in lines[1:end_idx]:
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if ":" not in s:
            return None, text
        k, v = s.split(":", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k:
            meta.append((k, v))
    if not meta:
        return None, text
    body = "\n".join(lines[end_idx + 1:]).lstrip("\n")
    return meta, body


def _safe_href(url):
    u = url.strip()
    if re.match(r"^(?:https?://|mailto:|#|/|\./|\.\./)", u, re.IGNORECASE):
        return u
    if ":" not in u:
        return u
    return None


def _finalize_sub_sup(s):
    s = s.replace(SUB_OPEN, "<sub>").replace(SUB_CLOSE, "</sub>")
    s = s.replace(SUP_OPEN, "<sup>").replace(SUP_CLOSE, "</sup>")
    s = s.replace(ESC_STAR, "*")
    return s


def render_inline_md(text):
    """Render inline Markdown safely with full HTML escaping."""
    tokens = []

    def _tok(html_chunk):
        key = "\x02TOK%d\x02" % len(tokens)
        tokens.append(html_chunk)
        return key

    # 1. Code spans (``...``)
    def _code_repl(m):
        code = m.group(2)
        if len(code) >= 2 and code.startswith(" ") and code.endswith(" ") and code.strip():
            code = code[1:-1]
        code = _finalize_sub_sup(html.escape(code, quote=False))
        return _tok("<code>%s</code>" % code)

    s = re.sub(r"(`+)(.+?)\1", _code_repl, text)

    # 2. Inline <br> tags sometimes placed by LLMs inside table cells/lists
    s = re.sub(r"<br\s*/?>", lambda _: _tok("<br>"), s, flags=re.IGNORECASE)

    # 3. Backslash escapes (\*, \_, \[, \], \\, etc.)
    def _esc_repl(m):
        return _tok(html.escape(m.group(1), quote=False))

    s = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|>~])", _esc_repl, s)

    # 4. Markdown links [label](url "title")
    def _link_repl(m):
        label = m.group(1)
        url = m.group(2).strip()
        if url.startswith("<") and url.endswith(">"):
            url = url[1:-1]
        url = re.sub(r'\s+"[^"]*"\s*$', "", url)
        safe = _safe_href(url)
        rendered_label = render_inline_md(label)
        if not safe:
            return rendered_label
        attrs = 'href="%s"' % html.escape(safe, quote=True)
        if safe.lower().startswith(("http://", "https://")):
            attrs += ' rel="noopener noreferrer"'
        return _tok("<a %s>%s</a>" % (attrs, rendered_label))

    s = re.sub(r"\[([^\[\]]+?)\]\(([^)\n]+)\)", _link_repl, s)

    # 5. Autolinks <https://...> or bare https://...
    def _autolink_repl(m):
        url = m.group(1)
        safe = _safe_href(url)
        if not safe:
            return html.escape(url, quote=False)
        return _tok(
            '<a href="%s" rel="noopener noreferrer">%s</a>'
            % (html.escape(safe, quote=True), html.escape(url, quote=False))
        )

    s = re.sub(r"<((?:https?|mailto:)[^>\s]+)>", _autolink_repl, s)
    s = re.sub(r"(?<![\"'=])(https?://[^\s<>\)\]]+)", _autolink_repl, s)

    # Escape remaining HTML
    s = html.escape(s, quote=False)

    # 6. Bold / Italic / Strikethrough (underscore respects word boundaries so state_json stays intact)
    s = re.sub(r"\*\*\*(?=\S)(.+?)(?<=\S)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"(?<!\w)___(?=\S)(.+?)(?<=\S)___(?!\w)", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\w)__(?=\S)(.+?)(?<=\S)__(?!\w)", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(?=\S)(.+?)(?<=\S)\*", r"<em>\1</em>", s)
    s = re.sub(r"(?<!\w)_(?=\S)(.+?)(?<=\S)_(?!\w)", r"<em>\1</em>", s)
    s = re.sub(r"~~(?=\S)(.+?)(?<=\S)~~", r"<del>\1</del>", s)

    # Restore tokens (nested if needed)
    for _ in range(3):
        if "\x02TOK" not in s:
            break
        s = re.sub(r"\x02TOK(\d+)\x02", lambda m: tokens[int(m.group(1))], s)

    return _finalize_sub_sup(s)


def _split_table_row(line):
    row = line.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|") and not row.endswith("\\|"):
        row = row[:-1]
    cells = []
    cur = []
    in_code = False
    i = 0
    while i < len(row):
        ch = row[i]
        if ch == "\\" and i + 1 < len(row) and row[i + 1] == "|":
            cur.append("\\|")
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
            cur.append(ch)
        elif ch == "|" and not in_code:
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    cells.append("".join(cur).strip())
    return cells


def _parse_table_alignments(sep_line):
    cells = _split_table_row(sep_line)
    if not cells:
        return None
    aligns = []
    for c in cells:
        c = c.strip()
        if not re.match(r"^:?-{2,}:?$", c):
            return None
        if c.startswith(":") and c.endswith(":"):
            aligns.append("center")
        elif c.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def _is_block_boundary(lines, idx):
    if idx >= len(lines):
        return True
    s = lines[idx].strip()
    if not s:
        return True
    if re.match(r"^[ \t]{0,3}(`{3,}|~{3,})", lines[idx]):
        return True
    if re.match(r"^#{1,6}\s+", s):
        return True
    if re.match(r"^(?:[-*_]\s*){3,}$", s):
        return True
    if s.startswith(">"):
        return True
    if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", lines[idx]):
        return True
    if "|" in s and idx + 1 < len(lines) and _parse_table_alignments(lines[idx + 1]) is not None:
        return True
    return False


def _render_md_blocks(lines, entry_id, heading_list, depth=0):
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # 1. Fenced code block
        fm = re.match(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$", line)
        if fm:
            fence = fm.group(1)
            fchar, flen = fence[0], len(fence)
            lang = fm.group(2).strip().split()[0] if fm.group(2).strip() else ""
            code_lines = []
            i += 1
            while i < n:
                if re.match(r"^[ \t]{0,3}" + re.escape(fchar) + r"{" + str(flen) + r",}[ \t]*$", lines[i]):
                    i += 1
                    break
                code_lines.append(lines[i])
                i += 1
            lang_attr = (' class="language-%s"' % html.escape(lang, quote=True)) if lang else ""
            code_html = _finalize_sub_sup(html.escape("\n".join(code_lines), quote=False))
            out.append('<pre class="code-block"><code%s>%s</code></pre>' % (lang_attr, code_html))
            continue

        # 2. ATX Heading (# ... ######)
        hm = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if hm:
            level = len(hm.group(1))
            htext = re.sub(r"\s+#+\s*$", "", hm.group(2)).strip()
            hid = "%s-h%d" % (entry_id, len(heading_list) + 1)
            plain_title = re.sub(r"[*_`~]", "", _finalize_sub_sup(htext))
            plain_title = re.sub(r"<[^>]+>", "", plain_title)
            heading_list.append((level, hid, plain_title))
            rendered = render_inline_md(htext)
            if level == 1:
                out.append('<h5 id="%s" class="md-h1">%s</h5>' % (hid, rendered))
            elif level == 2:
                out.append('<h6 id="%s" class="md-h2">%s</h6>' % (hid, rendered))
            else:
                out.append(
                    '<p id="%s" class="md-subheading md-h%d" role="heading" aria-level="6">%s</p>'
                    % (hid, level, rendered)
                )
            i += 1
            continue

        # 3. Thematic break (---, ***, ___)
        if re.match(r"^(?:[-*_][ \t]*){3,}$", stripped):
            out.append('<hr class="legal-rule">')
            i += 1
            continue

        # 4. GFM Table
        if "|" in stripped and i + 1 < n:
            aligns = _parse_table_alignments(lines[i + 1])
            if aligns is not None:
                headers = _split_table_row(lines[i])
                i += 2
                rows = []
                while i < n and lines[i].strip() and "|" in lines[i]:
                    rows.append(_split_table_row(lines[i]))
                    i += 1
                col_n = max(len(aligns), len(headers))
                tbl = ['<div class="table-wrap"><table class="md-table"><thead><tr>']
                for c_idx in range(col_n):
                    cell = headers[c_idx] if c_idx < len(headers) else ""
                    al = aligns[c_idx] if c_idx < len(aligns) else "left"
                    tbl.append('<th scope="col" style="text-align:%s">%s</th>' % (al, render_inline_md(cell)))
                tbl.append("</tr></thead><tbody>")
                for r in rows:
                    tbl.append("<tr>")
                    for c_idx in range(col_n):
                        cell = r[c_idx] if c_idx < len(r) else ""
                        al = aligns[c_idx] if c_idx < len(aligns) else "left"
                        tbl.append('<td style="text-align:%s">%s</td>' % (al, render_inline_md(cell)))
                    tbl.append("</tr>")
                tbl.append("</tbody></table></div>")
                out.append("".join(tbl))
                continue

        # 5. Blockquote (>)
        if stripped.startswith(">"):
            q_lines = []
            while i < n and lines[i].strip().startswith(">"):
                q_line = re.sub(r"^[ \t]*>[ ]?", "", lines[i])
                q_lines.append(q_line)
                i += 1
            inner_html = _render_md_blocks(q_lines, entry_id, heading_list, depth=depth + 1)
            out.append('<blockquote class="legal-quote">%s</blockquote>' % inner_html)
            continue

        # 6. Ordered or Unordered List
        lm = re.match(r"^([ \t]*)(?:([-*+])|(\d+)[.)])\s+(.*)$", line)
        if lm:
            base_indent = len(lm.group(1).expandtabs(4))
            is_ordered = lm.group(3) is not None
            start_num = int(lm.group(3)) if is_ordered else 1
            tag = "ol" if is_ordered else "ul"
            items = []

            while i < n:
                cur = lines[i]
                if not cur.strip():
                    # Look ahead: continue list only if next non-empty line is another item at same indent
                    j = i + 1
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n:
                        nm = re.match(r"^([ \t]*)(?:([-*+])|(\d+)[.)])\s+(.*)$", lines[j])
                        if nm and len(nm.group(1).expandtabs(4)) == base_indent and (nm.group(3) is not None) == is_ordered:
                            i = j
                            continue
                    break

                cur_indent = len(re.match(r"^([ \t]*)", cur).group(1).expandtabs(4))
                cm = re.match(r"^([ \t]*)(?:([-*+])|(\d+)[.)])\s+(.*)$", cur)
                if cm and cur_indent == base_indent and (cm.group(3) is not None) == is_ordered:
                    item_lines = [cm.group(4)]
                    i += 1
                    while i < n:
                        nxt = lines[i]
                        if not nxt.strip():
                            break
                        nxt_indent = len(re.match(r"^([ \t]*)", nxt).group(1).expandtabs(4))
                        nxt_item = re.match(r"^([ \t]*)(?:([-*+])|(\d+)[.)])\s+(.*)$", nxt)
                        if nxt_item and nxt_indent <= base_indent:
                            break
                        if nxt_indent > base_indent:
                            item_lines.append(nxt.expandtabs(4)[base_indent + 2:] if len(nxt.expandtabs(4)) > base_indent + 2 else nxt.strip())
                        elif not _is_block_boundary(lines, i):
                            item_lines.append(nxt.strip())
                        else:
                            break
                        i += 1
                    items.append(item_lines)
                else:
                    break

            start_attr = (' start="%d"' % start_num) if (is_ordered and start_num != 1) else ""
            list_html = ["<%s%s>" % (tag, start_attr)]
            for item_lines in items:
                # Check for nested list lines inside item
                has_nested = any(re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", il) for il in item_lines[1:])
                first_ln = item_lines[0]
                task_m = re.match(r"^\[([ xX])\]\s+(.*)$", first_ln)
                if task_m:
                    checked = task_m.group(1).lower() == "x"
                    box = '<span class="task-box" aria-label="%s">%s</span> ' % (
                        "Completed" if checked else "Pending",
                        "☑" if checked else "☐",
                    )
                    first_ln = task_m.group(2)
                else:
                    box = ""
                if has_nested:
                    nested_html = _render_md_blocks([first_ln] + item_lines[1:], entry_id, heading_list, depth=depth + 1)
                    if box and nested_html.startswith("<p>"):
                        nested_html = "<p>" + box + nested_html[3:]
                    list_html.append("<li>%s</li>" % nested_html)
                else:
                    body_txt = " ".join([first_ln] + [x.strip() for x in item_lines[1:]])
                    list_html.append("<li>%s%s</li>" % (box, render_inline_md(body_txt)))
            list_html.append("</%s>" % tag)
            out.append("".join(list_html))
            continue

        # 7. Setext Heading (Title \n === or ---)
        if i + 1 < n and re.match(r"^[ \t]*(=+|-+)[ \t]*$", lines[i + 1]) and not _is_block_boundary([lines[i]], 0):
            is_h1 = lines[i + 1].strip().startswith("=")
            htext = stripped
            hid = "%s-h%d" % (entry_id, len(heading_list) + 1)
            plain_title = re.sub(r"[*_`~]", "", _finalize_sub_sup(htext))
            heading_list.append((1 if is_h1 else 2, hid, plain_title))
            if is_h1:
                out.append('<h5 id="%s" class="md-h1">%s</h5>' % (hid, render_inline_md(htext)))
            else:
                out.append('<h6 id="%s" class="md-h2">%s</h6>' % (hid, render_inline_md(htext)))
            i += 2
            continue

        # 8. Paragraph
        p_lines = [stripped]
        i += 1
        while i < n and not _is_block_boundary(lines, i):
            # Also check if next line turns current line into a setext heading
            if i + 1 < n and re.match(r"^[ \t]*(=+|-+)[ \t]*$", lines[i + 1]):
                break
            p_lines.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % render_inline_md(" ".join(p_lines)))

    return "\n".join(out)


def render_markdown(raw_text, entry_id):
    cleaned = clean_ai_artifacts(raw_text, mode="markdown", allow_sub_sup=True)
    meta, body = extract_frontmatter(cleaned)
    headings = []
    parts = []
    if meta:
        parts.append('<table class="frontmatter-table" aria-label="Document metadata"><tbody>')
        for k, v in meta:
            parts.append(
                '<tr><th scope="row">%s</th><td>%s</td></tr>'
                % (html.escape(k, quote=False), render_inline_md(v))
            )
        parts.append("</tbody></table>")
    parts.append(_render_md_blocks(body.split("\n"), entry_id, headings))
    doc_title = ""
    if meta:
        for k, v in meta:
            if k.lower() in ("title", "subject", "heading", "name") and v:
                doc_title = v
                break
    if not doc_title and headings:
        doc_title = headings[0][2]
    return "\n".join(parts), doc_title, headings


# ---------------------------------------------------------------------------
# Structured JSON Renderer
# ---------------------------------------------------------------------------

def _clean_json_obj(obj):
    if isinstance(obj, str):
        return clean_ai_artifacts(obj, mode="text", allow_sub_sup=False)
    if isinstance(obj, list):
        return [_clean_json_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {str(_clean_json_obj(k)): _clean_json_obj(v) for k, v in obj.items()}
    return obj


def _format_json_scalar(val):
    if val is None:
        return '<span class="muted">null</span>'
    if isinstance(val, bool):
        return "<strong>%s</strong>" % ("true" if val else "false")
    if isinstance(val, (int, float)):
        return html.escape(str(val), quote=False)
    s = str(val)
    if "\n" in s:
        return '<div class="json-multiline">%s</div>' % "<br>".join(
            html.escape(line, quote=False) for line in s.split("\n")
        )
    return html.escape(s, quote=False)


def _render_json_value(val, depth=0):
    if isinstance(val, dict):
        if not val:
            return '<span class="muted">{ }</span>'
        rows = ['<table class="json-table"><tbody>']
        for k, v in val.items():
            rows.append(
                '<tr><th scope="row">%s</th><td>%s</td></tr>'
                % (html.escape(str(k), quote=False), _render_json_value(v, depth + 1))
            )
        rows.append("</tbody></table>")
        return "".join(rows)

    if isinstance(val, list):
        if not val:
            return '<span class="muted">[ ]</span>'
        # If list of uniform dicts with compact columns, render as a clean legal schedule table
        if (
            len(val) >= 2
            and all(isinstance(item, dict) for item in val)
        ):
            cols = []
            seen = set()
            for item in val:
                for k in item.keys():
                    if k not in seen:
                        seen.add(k)
                        cols.append(k)
            if 1 <= len(cols) <= 8:
                tbl = ['<div class="table-wrap"><table class="json-schedule"><thead><tr>']
                for c in cols:
                    tbl.append('<th scope="col">%s</th>' % html.escape(str(c), quote=False))
                tbl.append("</tr></thead><tbody>")
                for item in val:
                    tbl.append("<tr>")
                    for c in cols:
                        cell_val = item.get(c, "")
                        tbl.append("<td>%s</td>" % _render_json_value(cell_val, depth + 1))
                    tbl.append("</tr>")
                tbl.append("</tbody></table></div>")
                return "".join(tbl)

        if all(not isinstance(item, (dict, list)) for item in val):
            return '<ul class="json-list">%s</ul>' % "".join(
                "<li>%s</li>" % _format_json_scalar(x) for x in val
            )

        items = ['<ol class="json-list">']
        for item in val:
            items.append("<li>%s</li>" % _render_json_value(item, depth + 1))
        items.append("</ol>")
        return "".join(items)

    return _format_json_scalar(val)


def render_json_record(raw_text):
    try:
        parsed = json.loads(raw_text)
    except Exception:
        cleaned = clean_ai_artifacts(raw_text, mode="text", allow_sub_sup=False)
        notice = '<p class="record-notice">Notice: JSON could not be parsed strictly; showing sanitized plain record.</p>'
        return notice + '<pre class="record-text">%s</pre>' % html.escape(cleaned, quote=False), ""

    cleaned = _clean_json_obj(parsed)
    subtitle = ""
    if isinstance(cleaned, dict):
        for k in ("title", "name", "case_title", "verdict", "outcome", "status", "phase"):
            v = cleaned.get(k)
            if isinstance(v, str) and v.strip():
                subtitle = "%s: %s" % (k, v.strip()[:90])
                break
        if not subtitle:
            subtitle = "%d top-level fields" % len(cleaned)
    elif isinstance(cleaned, list):
        subtitle = "%d entries" % len(cleaned)

    pretty_raw = json.dumps(cleaned, indent=2, ensure_ascii=False)
    body = [
        _render_json_value(cleaned),
        '<details class="json-source no-print"><summary>Inspect Formatted JSON Source</summary>'
        '<pre class="code-block"><code>%s</code></pre></details>'
        % html.escape(pretty_raw, quote=False),
    ]
    return "\n".join(body), subtitle


# ---------------------------------------------------------------------------
# Case Caption Metadata & Record Preparation
# ---------------------------------------------------------------------------

def extract_case_caption(case_dir, rows, state_data):
    abs_dir = os.path.abspath(case_dir)
    folder_name = os.path.basename(abs_dir) or abs_dir
    title = ""
    parties = ""
    stage = ""
    posture = ""
    domain_mode = ""
    inquiry_type = ""
    discipline = ""

    if isinstance(state_data, dict):
        for k in ("case_title", "title", "case_name", "caption", "matter", "name", "topic", "question", "claim"):
            val = state_data.get(k)
            if isinstance(val, str) and val.strip():
                title = clean_ai_artifacts(val, mode="text", allow_sub_sup=False).strip()
                break
        if not title and state_data.get("case_id"):
            title = "Case %s" % str(state_data.get("case_id"))

        p_a = ""
        p_b = ""
        for k in ("plaintiff", "claimant", "prosecution", "appellant", "petitioner"):
            if isinstance(state_data.get(k), str) and state_data.get(k).strip():
                p_a = state_data[k].strip()
                break
        for k in ("defendant", "respondent", "defense", "appellee"):
            if isinstance(state_data.get(k), str) and state_data.get(k).strip():
                p_b = state_data[k].strip()
                break
        if p_a and p_b:
            parties = "%s v. %s" % (p_a, p_b)
        elif isinstance(state_data.get("parties"), dict):
            parties = " / ".join("%s: %s" % (k, v) for k, v in state_data["parties"].items())
        elif isinstance(state_data.get("parties"), list):
            parties = " v. ".join(str(x) for x in state_data["parties"])

        for k in ("phase", "stage", "status", "current_phase"):
            val = state_data.get(k)
            if isinstance(val, str) and val.strip():
                stage = val.strip()
                break

        raw_posture = state_data.get("posture")
        if isinstance(raw_posture, str) and raw_posture.strip():
            posture = raw_posture.strip()
        raw_dm = state_data.get("domain_mode")
        if isinstance(raw_dm, str) and raw_dm.strip():
            domain_mode = raw_dm.strip()
        raw_it = state_data.get("inquiry_type")
        if isinstance(raw_it, str) and raw_it.strip():
            inquiry_type = raw_it.strip()
        raw_disc = state_data.get("discipline")
        if isinstance(raw_disc, str) and raw_disc.strip():
            discipline = raw_disc.strip()

    return {
        "folder_name": folder_name,
        "abs_dir": abs_dir,
        "title": title,
        "parties": parties,
        "stage": stage,
        "posture": posture,
        "domain_mode": domain_mode,
        "inquiry_type": inquiry_type,
        "discipline": discipline,
    }


def prepare_records(rows):
    prepared = []
    for idx, (order, rel, label, path, mtime) in enumerate(rows, start=1):
        stamp = datetime.datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S") if mtime else "unknown"
        ext = os.path.splitext(rel)[1].lower()
        text = read_text(path)
        entry_id = "record-%d" % idx
        headings = []
        subtitle = ""

        if text is None:
            fmt = "Binary"
            try:
                size_b = os.path.getsize(path)
                size_str = "%d bytes" % size_b
            except OSError:
                size_str = "unknown size"
            body_html = (
                '<p class="record-notice">Binary record (%s). Contents are not displayed in this read-only HTML mirror.</p>'
                % html.escape(size_str, quote=False)
            )
        elif ext == ".json":
            fmt = "JSON Schedule"
            body_html, subtitle = render_json_record(text)
        elif ext in (".md", ".markdown"):
            fmt = "Markdown"
            body_html, subtitle, headings = render_markdown(text, entry_id)
        else:
            fmt = "Text"
            cleaned = clean_ai_artifacts(text, mode="text", allow_sub_sup=False)
            body_html = '<pre class="record-text">%s</pre>' % html.escape(cleaned, quote=False)
            for ln in cleaned.split("\n"):
                s = ln.strip()
                if s:
                    subtitle = s[:90]
                    break

        prepared.append({
            "idx": idx,
            "entry_id": entry_id,
            "order": order,
            "rel": rel,
            "label": label,
            "stamp": stamp,
            "fmt": fmt,
            "subtitle": subtitle,
            "headings": headings,
            "body_html": body_html,
        })
    return prepared


# ---------------------------------------------------------------------------
# Court / Bar CSS & HTML Assembly
# ---------------------------------------------------------------------------

CSS = """
:root {
  --ink: #000000;
  --ink-muted: #333333;
  --paper: #FFFFFF;
  --tint: #F6F6F6;
  --tint-strong: #EAEAEA;
  --rule: #000000;
  --rule-soft: #999999;
}

*, *::before, *::after {
  box-sizing: border-box;
  border-radius: 0;
  box-shadow: none;
  text-shadow: none;
}

html {
  scroll-behavior: smooth;
}

body {
  margin: 0;
  padding: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: "Times New Roman", "Liberation Serif", "Nimbus Roman", Georgia, Times, serif;
  font-size: 16px;
  line-height: 1.55;
}

/* Accessibility skip link & focus ring */
.skip-link {
  position: absolute;
  left: -9999px;
  top: 0;
  background: var(--ink);
  color: var(--paper);
  padding: 0.6em 1em;
  font-weight: bold;
  z-index: 1000;
  text-decoration: none;
}
.skip-link:focus {
  left: 0.5rem;
  top: 0.5rem;
}

a {
  color: var(--ink);
  text-decoration: underline;
  text-underline-offset: 2px;
}
a:hover {
  background: var(--tint-strong);
}
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible {
  outline: 2px solid var(--ink);
  outline-offset: 2px;
}

/* Page Shell: Sticky Docket Rail + Main Court Document */
.page-shell {
  display: grid;
  grid-template-columns: 290px minmax(0, 1fr);
  min-height: 100vh;
}

.docket-rail {
  position: sticky;
  top: 0;
  height: 100vh;
  overflow-y: auto;
  border-right: 1px solid var(--rule);
  background: var(--tint);
  padding: 1.1rem 1rem 2rem 1rem;
  font-size: 0.9rem;
  line-height: 1.35;
}

.rail-title {
  font-size: 0.85rem;
  font-weight: bold;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  border-bottom: 2px solid var(--rule);
  padding-bottom: 0.4rem;
  margin: 0 0 0.75rem 0;
}

.rail-control {
  margin-bottom: 0.75rem;
}
.rail-control label {
  display: block;
  font-size: 0.78rem;
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-bottom: 0.25rem;
}
.rail-control select,
.rail-control input {
  width: 100%;
  font-family: inherit;
  font-size: 0.85rem;
  padding: 0.32rem 0.4rem;
  border: 1px solid var(--rule);
  background: var(--paper);
  color: var(--ink);
}

.rail-list {
  list-style: none;
  margin: 0 0 0.75rem 0;
  padding: 0;
}
.rail-list li {
  margin: 0.2rem 0;
}
.rail-list a {
  display: block;
  padding: 0.18rem 0.3rem;
  text-decoration: none;
  border-left: 2px solid transparent;
}
.rail-list a:hover,
.rail-list a[aria-current="location"] {
  background: var(--paper);
  border-left-color: var(--ink);
  font-weight: bold;
  text-decoration: underline;
}

.rail-phase {
  margin-top: 0.5rem;
  border-top: 1px solid var(--rule-soft);
  padding-top: 0.4rem;
}
.rail-phase summary {
  cursor: pointer;
  font-weight: bold;
  font-size: 0.84rem;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  padding: 0.15rem 0;
}
.rail-phase ul {
  list-style: none;
  margin: 0.25rem 0 0.3rem 0;
  padding-left: 0.5rem;
}
.rail-phase li a {
  display: block;
  padding: 0.18rem 0.3rem;
  font-size: 0.83rem;
  text-decoration: none;
  border-left: 2px solid transparent;
  overflow-wrap: anywhere;
}
.rail-phase li a:hover,
.rail-phase li a[aria-current="location"] {
  background: var(--paper);
  border-left-color: var(--ink);
  text-decoration: underline;
}
.rail-tab {
  font-weight: bold;
  margin-right: 0.25rem;
}

/* Main Legal Document Column */
.docket-main {
  max-width: 960px;
  width: 100%;
  margin: 0 auto;
  padding: 2rem 2.5rem 4rem 2.5rem;
  background: var(--paper);
}

/* Formal Court Caption */
.court-caption {
  border-top: 3px double var(--rule);
  border-bottom: 3px double var(--rule);
  padding: 1.2rem 0 1rem 0;
  margin-bottom: 2rem;
}
.court-super {
  text-align: center;
  font-size: 0.88rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  margin: 0 0 0.25rem 0;
}
.court-caption h1 {
  text-align: center;
  font-size: 1.85rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin: 0 0 0.85rem 0;
}
.caption-parties {
  text-align: center;
  font-size: 1.15rem;
  font-weight: bold;
  margin: 0.35rem 0 0.85rem 0;
}

.caption-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 0.5rem;
  font-size: 0.94rem;
}
.caption-table th,
.caption-table td {
  border: 1px solid var(--rule);
  padding: 0.38rem 0.6rem;
  text-align: left;
  vertical-align: top;
}
.caption-table th {
  width: 24%;
  background: var(--tint);
  font-weight: bold;
  text-transform: uppercase;
  font-size: 0.82rem;
  letter-spacing: 0.04em;
}

.quick-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  align-items: center;
  margin-top: 0.9rem;
  padding-top: 0.75rem;
  border-top: 1px solid var(--rule-soft);
  font-size: 0.88rem;
}
.quick-bar-label {
  font-weight: bold;
  text-transform: uppercase;
  font-size: 0.8rem;
  letter-spacing: 0.04em;
  margin-right: 0.25rem;
}
.jump-btn {
  display: inline-block;
  border: 1px solid var(--rule);
  background: var(--tint);
  padding: 0.18rem 0.55rem;
  text-decoration: none;
  font-size: 0.84rem;
}
.jump-btn:hover {
  background: var(--ink);
  color: var(--paper);
}

/* Major Sections (I, II, III) */
h2.section-heading {
  font-size: 1.25rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-bottom: 2px solid var(--rule);
  padding-bottom: 0.25rem;
  margin: 2rem 0 1rem 0;
}

/* Standard Formal Tables */
table.docket-table,
table.md-table,
table.json-table,
table.json-schedule,
table.frontmatter-table {
  width: 100%;
  border-collapse: collapse;
  margin: 0.75rem 0 1.25rem 0;
  font-size: 0.94rem;
}
table.docket-table th,
table.docket-table td,
table.md-table th,
table.md-table td,
table.json-table th,
table.json-table td,
table.json-schedule th,
table.json-schedule td,
table.frontmatter-table th,
table.frontmatter-table td {
  border: 1px solid var(--rule);
  padding: 0.42rem 0.6rem;
  text-align: left;
  vertical-align: top;
}
table.docket-table thead th,
table.md-table thead th,
table.json-schedule thead th {
  background: var(--tint);
  font-weight: bold;
  text-transform: uppercase;
  font-size: 0.82rem;
  letter-spacing: 0.04em;
}
table.json-table th,
table.frontmatter-table th {
  width: 28%;
  background: var(--tint);
  font-weight: bold;
}
.table-wrap {
  overflow-x: auto;
}

.status-badge {
  display: inline-block;
  border: 1px solid var(--rule);
  padding: 0.08rem 0.42rem;
  font-size: 0.8rem;
  font-weight: bold;
  letter-spacing: 0.04em;
  white-space: nowrap;
}
.status-complete { background: var(--ink); color: var(--paper); }
.status-recorded { background: var(--tint-strong); color: var(--ink); }
.status-progress { background: var(--tint); color: var(--ink); border-style: dashed; }
.status-pending  { background: var(--paper); color: var(--ink-muted); border-color: var(--rule-soft); }

.index-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: center;
  margin-bottom: 0.75rem;
  padding: 0.55rem 0.75rem;
  border: 1px solid var(--rule);
  background: var(--tint);
}
.index-controls label {
  font-weight: bold;
  font-size: 0.85rem;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}
.index-controls input {
  flex: 1 1 240px;
  font-family: inherit;
  font-size: 0.92rem;
  padding: 0.3rem 0.5rem;
  border: 1px solid var(--rule);
  background: var(--paper);
  color: var(--ink);
}
.index-count {
  font-size: 0.85rem;
  color: var(--ink-muted);
}
.doc-subtitle {
  display: block;
  font-size: 0.86rem;
  color: var(--ink-muted);
  margin-top: 0.12rem;
}

/* Phase Banners & Filing Containers */
.phase-section {
  margin-top: 2.25rem;
}
h3.phase-banner {
  background: var(--tint);
  border-top: 2px solid var(--rule);
  border-bottom: 1px solid var(--rule);
  padding: 0.5rem 0.75rem;
  margin: 0 0 1.25rem 0;
  font-size: 1.08rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.docket-entry {
  border: 1px solid var(--rule);
  margin-bottom: 2rem;
  background: var(--paper);
}
.entry-header {
  background: var(--tint);
  border-bottom: 1px solid var(--rule);
  padding: 0.75rem 1rem;
}
.entry-meta-top {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.5rem;
  font-size: 0.82rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--ink-muted);
  margin-bottom: 0.25rem;
}
.entry-tab {
  font-weight: bold;
  color: var(--ink);
}
.entry-title {
  margin: 0;
  font-size: 1.15rem;
  font-weight: bold;
  overflow-wrap: anywhere;
}
.entry-doc-subtitle {
  margin: 0.2rem 0 0 0;
  font-style: italic;
  font-size: 0.95rem;
}
.entry-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin-top: 0.65rem;
  font-size: 0.82rem;
}
.entry-nav a {
  border: 1px solid var(--rule);
  background: var(--paper);
  padding: 0.14rem 0.48rem;
  text-decoration: none;
}
.entry-nav a:hover {
  background: var(--ink);
  color: var(--paper);
}
.entry-outline {
  margin-top: 0.65rem;
  padding-top: 0.5rem;
  border-top: 1px solid var(--rule-soft);
  font-size: 0.85rem;
}
.entry-outline-label {
  font-weight: bold;
  margin-right: 0.35rem;
}
.entry-outline a {
  margin-right: 0.65rem;
  white-space: nowrap;
}

.entry-body {
  padding: 1.15rem 1.35rem;
}
.entry-body > :first-child {
  margin-top: 0;
}
.entry-body > :last-child {
  margin-bottom: 0;
}

/* Legal Prose & Markdown Styling inside Filings */
.entry-body p {
  margin: 0 0 0.85rem 0;
}
.entry-body h5.md-h1 {
  font-size: 1.12rem;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  border-bottom: 1px solid var(--rule);
  padding-bottom: 0.18rem;
  margin: 1.35rem 0 0.65rem 0;
}
.entry-body h6.md-h2 {
  font-size: 1.03rem;
  font-weight: bold;
  margin: 1.15rem 0 0.5rem 0;
}
.entry-body p.md-subheading {
  font-weight: bold;
  font-style: italic;
  margin: 0.95rem 0 0.4rem 0;
}
.entry-body ul,
.entry-body ol {
  margin: 0.4rem 0 0.9rem 0;
  padding-left: 1.75rem;
}
.entry-body li {
  margin: 0.25rem 0;
}
.entry-body blockquote.legal-quote {
  margin: 0.9rem 2rem;
  padding: 0.2rem 0 0.2rem 0.95rem;
  border-left: 2px solid var(--rule);
  font-size: 0.96rem;
  line-height: 1.42;
}
.entry-body hr.legal-rule {
  border: none;
  border-top: 1px solid var(--rule);
  margin: 1.1rem 0;
}
.entry-body code {
  font-family: "Courier New", Courier, monospace;
  font-size: 0.88em;
  background: var(--tint);
  border: 1px solid #CCCCCC;
  padding: 0.05em 0.28em;
}
.entry-body pre.code-block,
.entry-body pre.record-text {
  font-family: "Courier New", Courier, monospace;
  font-size: 0.88rem;
  line-height: 1.45;
  background: var(--tint);
  border: 1px solid var(--rule);
  padding: 0.85rem;
  white-space: pre-wrap;
  word-wrap: break-word;
  overflow-x: auto;
  margin: 0.75rem 0;
}
.entry-body pre.code-block code {
  border: none;
  background: transparent;
  padding: 0;
}
.entry-body pre.record-text {
  font-family: "Times New Roman", "Liberation Serif", Georgia, Times, serif;
  font-size: 0.97rem;
  background: var(--paper);
}

.json-list {
  margin: 0.2rem 0;
  padding-left: 1.3rem;
}
.json-source {
  margin-top: 0.85rem;
  border-top: 1px solid var(--rule-soft);
  padding-top: 0.5rem;
  font-size: 0.88rem;
}
.json-source summary {
  cursor: pointer;
  font-weight: bold;
}

.record-notice {
  border-left: 3px solid var(--rule);
  background: var(--tint);
  padding: 0.5rem 0.75rem;
  font-style: italic;
}
.muted {
  color: var(--ink-muted);
  font-style: italic;
}

.entry-footer {
  border-top: 1px solid var(--rule-soft);
  background: var(--tint);
  padding: 0.45rem 1rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.5rem;
  font-size: 0.82rem;
}

.docket-footer {
  margin-top: 2.5rem;
  padding-top: 1rem;
  border-top: 3px double var(--rule);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.75rem;
  font-size: 0.88rem;
}

/* Responsive Narrow Screens */
@media (max-width: 1024px) {
  .page-shell {
    display: block;
  }
  .docket-rail {
    position: static;
    height: auto;
    border-right: none;
    border-bottom: 2px solid var(--rule);
  }
  .docket-main {
    padding: 1.25rem 1rem 3rem 1rem;
  }
}

/* Print / Bar Submission Binder Layout */
@media print {
  @page {
    size: letter;
    margin: 0.85in;
  }
  body {
    font-size: 11pt;
    line-height: 1.45;
  }
  .no-print,
  .skip-link,
  .docket-rail {
    display: none !important;
  }
  .page-shell {
    display: block;
  }
  .docket-main {
    max-width: none;
    padding: 0;
  }
  a {
    text-decoration: none;
  }
  h2.section-heading,
  h3.phase-banner,
  h5.md-h1,
  h6.md-h2,
  .entry-header {
    break-after: avoid;
    page-break-after: avoid;
  }
  .docket-entry {
    border-color: #000000;
  }
  tr, blockquote.legal-quote {
    break-inside: avoid;
    page-break-inside: avoid;
  }
}
"""

INLINE_JS = """
(function () {
  var jumpSel = document.getElementById("docket-jump");
  if (jumpSel) {
    jumpSel.addEventListener("change", function () {
      if (jumpSel.value) {
        window.location.hash = jumpSel.value;
        var target = document.getElementById(jumpSel.value.replace(/^#/, ""));
        if (target) {
          target.setAttribute("tabindex", "-1");
          target.focus({ preventScroll: true });
        }
      }
    });
  }

  var filterInput = document.getElementById("index-filter");
  var indexTable = document.getElementById("docket-index-table");
  var countEl = document.getElementById("index-match-count");
  if (filterInput && indexTable) {
    var rows = Array.prototype.slice.call(indexTable.querySelectorAll("tbody tr"));
    var total = rows.length;
    filterInput.addEventListener("input", function () {
      var q = filterInput.value.trim().toLowerCase();
      var shown = 0;
      rows.forEach(function (tr) {
        var txt = (tr.textContent || "").toLowerCase();
        var match = !q || txt.indexOf(q) !== -1;
        tr.style.display = match ? "" : "none";
        if (match) shown++;
      });
      if (countEl) {
        countEl.textContent = q ? (shown + " of " + total + " entries shown") : (total + " entries on record");
      }
    });
  }

  function syncActiveRail() {
    var hash = window.location.hash;
    var links = document.querySelectorAll(".docket-rail a[href^='#']");
    links.forEach(function (a) {
      if (hash && a.getAttribute("href") === hash) {
        a.setAttribute("aria-current", "location");
      } else {
        a.removeAttribute("aria-current");
      }
    });
  }
  window.addEventListener("hashchange", syncActiveRail);
  syncActiveRail();
})();
"""


def _status_class(status):
    if status == "COMPLETE":
        return "status-badge status-complete"
    if status == "RECORDED":
        return "status-badge status-recorded"
    if status == "IN PROGRESS":
        return "status-badge status-progress"
    return "status-badge status-pending"


def render(case_dir, rows, statuses, caption, prepared):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    is_univ = (caption.get("domain_mode") == "universal")
    titles = UNIVERSAL_PHASE_TITLES if is_univ else PHASE_TITLES
    page_title = ("Theoretical Real-World Review Record — %s" if is_univ else "Theoretical Real-Case Simulation Court Docket — %s") % (
        caption["title"] or caption["folder_name"]
    )
    L = {
        "skip": "Skip to Review Record" if is_univ else "Skip to Court Record",
        "nav_aria": "Review Quick Navigation" if is_univ else "Docket Quick Navigation",
        "nav_title": "Review Navigation" if is_univ else "Docket Navigation",
        "jump": "Jump to Record" if is_univ else "Jump to Filing",
        "select": "Select section or entry…" if is_univ else "Select section or tab…",
        "caption": "Record Caption" if is_univ else "Case Caption",
        "status": "I. Review Status" if is_univ else "I. Procedural Status",
        "proceedings": "III. Analytical Record" if is_univ else "III. Record of Proceedings",
        "h_status": "I. Review Posture &amp; Phase Status" if is_univ else "I. Procedural Posture &amp; Phase Status",
        "phase_col": "Review Phase" if is_univ else "Trial Phase",
        "doc_col": "Document / Source" if is_univ else "Filing / Exhibit",
        "h_proc": "III. Analytical Record &amp; Source Materials" if is_univ else "III. Record of Proceedings &amp; Exhibits",
        "matter": "Matter / Inquiry" if is_univ else "Matter / Case",
        "folder": "Record Folder" if is_univ else "Case Master Folder",
        "entries": "Entries on Record" if is_univ else "Filings on Record",
        "entry_no": "Record Entry No." if is_univ else "Docket Entry No.",
        "quick_aria": "Key record shortcuts" if is_univ else "Key docket shortcuts",
        "judge": "Synthesis Ruling" if is_univ else "Judge Ruling",
        "verdict": "Final Synthesis" if is_univ else "Final Verdict",
        "top": "Return to Top of Record" if is_univ else "Return to Top of Court Docket",
        "footer": (
            "Read-Only Theoretical Real-World Review Mirror &middot; Generated %s &middot; Non-fictional real-world input; theoretical educational output only. Source files in folder govern." % now
            if is_univ else
            "Read-Only Theoretical Real-Case Simulation Docket Mirror &middot; Generated %s &middot; Non-fictional real-case input; theoretical educational output only. Source files in folder govern." % now
        ),
    }

    # Group prepared records by chronological trial phase
    phase_groups = []
    for rec in prepared:
        if not phase_groups or phase_groups[-1]["order"] != rec["order"]:
            phase_groups.append({
                "order": rec["order"],
                "title": titles.get(rec["order"], "Record"),
                "records": [rec],
            })
        else:
            phase_groups[-1]["records"].append(rec)

    phase_has_records = {g["order"] for g in phase_groups}

    # Quick-jump shortcuts to key late-stage filings if present
    verdict_rec = next((r for r in prepared if r["rel"] == "VERDICT.md"), None)
    tally_rec = next((r for r in prepared if r["rel"] == "tally.json"), None)
    judge_rec = next((r for r in prepared if r["order"] == 6), None)

    parts = [
        "<!DOCTYPE html>",
        '<html lang="en"><head>',
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>%s</title>" % html.escape(page_title, quote=False),
        "<style>%s</style>" % CSS,
        "</head><body id=\"top\">",
        '<a class="skip-link" href="#main-docket">%s</a>' % L["skip"],
        '<div class="page-shell">',
    ]

    # ------------------------------------------------------------------
    # Sticky Sidebar Navigation Rail
    # ------------------------------------------------------------------
    parts.append('<aside class="docket-rail no-print" aria-label="%s">' % L["nav_aria"])
    parts.append('<p class="rail-title">%s</p>' % L["nav_title"])
    parts.append('<div class="rail-control">')
    parts.append('<label for="docket-jump">%s</label>' % L["jump"])
    parts.append('<select id="docket-jump">')
    parts.append('<option value="">%s</option>' % L["select"])
    parts.append('<option value="#caption">%s</option>' % L["caption"])
    parts.append('<option value="#phase-status">%s</option>' % L["status"])
    parts.append('<option value="#docket-index">II. Index of Record</option>')
    for g in phase_groups:
        parts.append('<optgroup label="%s">' % html.escape(g["title"], quote=True))
        parts.append('<option value="#phase-%d">All: %s</option>' % (g["order"], html.escape(g["title"], quote=False)))
        for r in g["records"]:
            opt_txt = "Tab %02d — %s" % (r["idx"], display_rel(r["rel"], is_univ))
            parts.append('<option value="#%s">%s</option>' % (r["entry_id"], html.escape(opt_txt, quote=False)))
        parts.append("</optgroup>")
    parts.append("</select></div>")

    parts.append('<ul class="rail-list">')
    parts.append('<li><a href="#caption">%s</a></li>' % L["caption"])
    parts.append('<li><a href="#phase-status">%s</a></li>' % L["status"])
    parts.append('<li><a href="#docket-index">II. Index of Record (%d)</a></li>' % len(prepared))
    parts.append('<li><a href="#record-proceedings">%s</a></li>' % L["proceedings"])
    parts.append("</ul>")

    for g in phase_groups:
        parts.append('<details class="rail-phase" open>')
        parts.append(
            "<summary>%s (%d)</summary>"
            % (html.escape(g["title"], quote=False), len(g["records"]))
        )
        parts.append("<ul>")
        parts.append('<li><a href="#phase-%d"><strong>Section Top</strong></a></li>' % g["order"])
        for r in g["records"]:
            label_txt = display_rel(r["rel"], is_univ)
            parts.append(
                '<li><a href="#%s"><span class="rail-tab">Tab %02d</span>%s</a></li>'
                % (r["entry_id"], r["idx"], html.escape(label_txt, quote=False))
            )
        parts.append("</ul></details>")
    parts.append("</aside>")

    # ------------------------------------------------------------------
    # Main Document Body
    # ------------------------------------------------------------------
    parts.append('<main id="main-docket" class="docket-main">')

    # Formal Caption
    parts.append('<header id="caption" class="court-caption">')
    if is_univ:
        parts.append('<p class="court-super">Universal Real-World Research &amp; Epistemic Simulator | Evidence Synthesis &amp; Review Binder (Zero Fiction / Educational Study Only)</p>')
        parts.append("<h1>UNIVERSAL RESEARCH &amp; EPISTEMIC REVIEW RECORD</h1>")
    else:
        parts.append('<p class="court-super">Real-Case Legal &amp; Epistemic Simulator | Theoretical Proceedings &amp; Exhibit Binder (Zero Fiction / Educational Study Only)</p>')
        parts.append("<h1>THEORETICAL SIMULATION COURT DOCKET</h1>")
    if caption["parties"]:
        parts.append('<p class="caption-parties">%s</p>' % html.escape(caption["parties"], quote=False))
    elif caption["title"]:
        parts.append('<p class="caption-parties">%s</p>' % html.escape(caption["title"], quote=False))

    parts.append('<table class="caption-table" aria-label="%s"><tbody>' % L["caption"])
    parts.append('<tr><th scope="row">%s</th><td>%s</td></tr>' % (L["matter"], html.escape(caption["title"] or caption["folder_name"], quote=False)))
    parts.append('<tr><th scope="row">%s</th><td>%s</td></tr>' % (L["folder"], html.escape(caption["abs_dir"], quote=False)))
    if caption["stage"]:
        parts.append('<tr><th scope="row">Reported Stage</th><td>%s</td></tr>' % html.escape(caption["stage"], quote=False))
    if caption.get("domain_mode") or caption.get("discipline"):
        dm_lbl = caption.get("domain_mode") or "universal"
        if caption.get("discipline"):
            dm_lbl += " — " + caption["discipline"]
        parts.append('<tr><th scope="row">Domain Mode</th><td>%s</td></tr>' % html.escape(dm_lbl, quote=False))
    if caption.get("posture"):
        if is_univ:
            posture_lbl = (
                "informal (Open Research Synthesis — Live Web Research & Bilateral Review)"
                if caption["posture"] == "informal"
                else "formal (Structured Empirical / Formal Record)"
            )
        else:
            posture_lbl = (
                "informal (Adaptive Uncompiled Intake — Simulated Registrar & Bilateral Counsel)"
                if caption["posture"] == "informal"
                else "formal (Compiled Legal Record)"
            )
        parts.append('<tr><th scope="row">Reported Posture</th><td>%s</td></tr>' % html.escape(posture_lbl, quote=False))
    parts.append('<tr><th scope="row">Compiled On</th><td>%s</td></tr>' % html.escape(now, quote=False))
    parts.append('<tr><th scope="row">%s</th><td>%d records</td></tr>' % (L["entries"], len(prepared)))
    parts.append('<tr><th scope="row">Simulation &amp; Record Scope</th><td>%s</td></tr>' % (
            "Universal real-world empirical/scientific/formal inquiry grounded in live web-researched sources (blueprint.json); fictional studies prohibited; strictly educational analytical output. Read-only viewing mirror; plain source files govern."
            if is_univ else
            "Real case input governed by actual law (fictional facts and fabricated law strictly prohibited); strictly theoretical, non-binding educational simulation results (no real-world enforcement or execution). Read-only viewing mirror; plain source files in this folder govern."
        ))
    parts.append("</tbody></table>")

    parts.append('<nav class="quick-bar no-print" aria-label="%s">' % L["quick_aria"])
    parts.append('<span class="quick-bar-label">Quick Jump:</span>')
    parts.append('<a class="jump-btn" href="#phase-status">Phase Status</a>')
    parts.append('<a class="jump-btn" href="#docket-index">Index of Record</a>')
    if judge_rec:
        parts.append('<a class="jump-btn" href="#%s">%s</a>' % (judge_rec["entry_id"], L["judge"]))
    if tally_rec:
        parts.append('<a class="jump-btn" href="#%s">Calibrated Tally</a>' % tally_rec["entry_id"])
    if verdict_rec:
        parts.append('<a class="jump-btn" href="#%s">%s</a>' % (verdict_rec["entry_id"], L["verdict"]))
    parts.append("</nav>")
    parts.append("</header>")

    # I. Review/Procedural Posture & Phase Status
    parts.append('<section id="phase-status" aria-labelledby="sec-status-h">')
    parts.append('<h2 id="sec-status-h" class="section-heading">%s</h2>' % L["h_status"])
    parts.append('<div class="table-wrap"><table class="docket-table"><thead><tr>')
    parts.append('<th scope="col">%s</th><th scope="col">Records on Disk</th><th scope="col">Required</th><th scope="col">Status</th>' % L["phase_col"])
    parts.append("</tr></thead><tbody>")
    for label, have, need, status, order in statuses:
        if order in phase_has_records:
            phase_cell = '<a href="#phase-%d">%s</a>' % (order, html.escape(label, quote=False))
        else:
            phase_cell = html.escape(label, quote=False)
        parts.append(
            '<tr><td>%s</td><td>%d</td><td>%d</td><td><span class="%s">%s</span></td></tr>'
            % (phase_cell, have, need, _status_class(status), html.escape(status, quote=False))
        )
    parts.append("</tbody></table></div>")
    parts.append("</section>")

    # II. Chronological Index of the Record
    parts.append('<section id="docket-index" aria-labelledby="sec-index-h">')
    parts.append('<h2 id="sec-index-h" class="section-heading">II. Chronological Index of the Record</h2>')
    if not prepared:
        parts.append("<p>No records on disk yet.</p>")
    else:
        parts.append('<div class="index-controls no-print">')
        parts.append('<label for="index-filter">Filter Index:</label>')
        parts.append('<input id="index-filter" type="search" placeholder="%s">' % ("Search by document, phase, or title…" if is_univ else "Search by filing path, phase, or title…"))
        parts.append('<span id="index-match-count" class="index-count">%d entries on record</span>' % len(prepared))
        parts.append("</div>")
        parts.append('<div class="table-wrap"><table id="docket-index-table" class="docket-table"><thead><tr>')
        parts.append('<th scope="col">Tab</th><th scope="col">Phase</th><th scope="col">%s</th><th scope="col">Format</th><th scope="col">Last Modified</th>' % L["doc_col"])
        parts.append("</tr></thead><tbody>")
        for r in prepared:
            sub_html = (
                '<span class="doc-subtitle">%s</span>' % html.escape(r["subtitle"], quote=False)
                if r["subtitle"] else ""
            )
            parts.append(
                '<tr><td><a href="#%s">Tab %02d</a></td><td><a href="#phase-%d">%s</a></td>'
                '<td><a href="#%s"><strong>%s</strong></a>%s</td><td>%s</td><td>%s</td></tr>'
                % (
                    r["entry_id"], r["idx"],
                    r["order"], html.escape(display_label(r["label"], is_univ), quote=False),
                    r["entry_id"], html.escape(display_rel(r["rel"], is_univ), quote=False), sub_html,
                    html.escape(r["fmt"], quote=False),
                    html.escape(r["stamp"], quote=False),
                )
            )
        parts.append("</tbody></table></div>")
    parts.append("</section>")

    # III. Analytical Record & Source Materials
    parts.append('<section id="record-proceedings" aria-labelledby="sec-proc-h">')
    parts.append('<h2 id="sec-proc-h" class="section-heading">%s</h2>' % L["h_proc"])
    if not prepared:
        parts.append("<p>No records on disk yet.</p>")

    total_recs = len(prepared)
    for part_num, g in enumerate(phase_groups, start=1):
        roman = to_roman(part_num)
        parts.append('<section id="phase-%d" class="phase-section" aria-labelledby="phase-%d-h">' % (g["order"], g["order"]))
        parts.append(
            '<h3 id="phase-%d-h" class="phase-banner">Part %s — %s</h3>'
            % (g["order"], roman, html.escape(g["title"], quote=False))
        )

        for r in g["records"]:
            idx = r["idx"]
            eid = r["entry_id"]
            parts.append('<article id="%s" class="docket-entry" aria-labelledby="%s-title">' % (eid, eid))
            parts.append('<header class="entry-header">')
            parts.append('<div class="entry-meta-top">')
            parts.append('<span class="entry-tab">%s %02d (Tab %d) &middot; %s</span>' % (L["entry_no"], idx, idx, html.escape(display_label(r["label"], is_univ), quote=False)))
            parts.append('<span>Format: %s &middot; Modified: %s</span>' % (html.escape(r["fmt"], quote=False), html.escape(r["stamp"], quote=False)))
            parts.append("</div>")
            parts.append('<h4 id="%s-title" class="entry-title">%s</h4>' % (eid, html.escape(display_rel(r["rel"], is_univ), quote=False)))
            if r["subtitle"] and r["subtitle"].lower() != r["rel"].lower():
                parts.append('<p class="entry-doc-subtitle">%s</p>' % html.escape(r["subtitle"], quote=False))

            # Accessible per-filing Prev / Index / Phase / Next bar
            parts.append('<nav class="entry-nav no-print" aria-label="Entry navigation for record %d">' % idx)
            if idx > 1:
                prev_r = prepared[idx - 2]
                parts.append(
                    '<a href="#%s" aria-label="Previous record: %s">&larr; Prev (Tab %02d)</a>'
                    % (prev_r["entry_id"], html.escape(display_rel(prev_r["rel"], is_univ), quote=True), prev_r["idx"])
                )
            parts.append('<a href="#docket-index">&uarr; Record Index</a>')
            parts.append('<a href="#phase-%d">&uarr; Part %s</a>' % (g["order"], roman))
            if idx < total_recs:
                next_r = prepared[idx]
                parts.append(
                    '<a href="#%s" aria-label="Next record: %s">Next (Tab %02d) &rarr;</a>'
                    % (next_r["entry_id"], html.escape(display_rel(next_r["rel"], is_univ), quote=True), next_r["idx"])
                )
            parts.append('<a href="#top">&uarr; Top</a>')
            parts.append("</nav>")

            # Internal filing outline if the Markdown document has >= 3 headings
            if len(r["headings"]) >= 3:
                parts.append('<nav class="entry-outline no-print" aria-label="Sections in %s">' % html.escape(display_rel(r["rel"], is_univ), quote=True))
                parts.append('<span class="entry-outline-label">In this filing:</span>')
                for _, hid, htitle in r["headings"][:12]:
                    parts.append('<a href="#%s">%s</a>' % (hid, html.escape(htitle, quote=False)))
                parts.append("</nav>")

            parts.append("</header>")
            parts.append('<div class="entry-body">%s</div>' % r["body_html"])
            parts.append('<footer class="entry-footer">')
            parts.append("<span>&mdash; End of Tab %d (%s) &mdash;</span>" % (idx, html.escape(display_rel(r["rel"], is_univ), quote=False)))
            parts.append('<span class="no-print"><a href="#docket-index">&uarr; Return to Index</a> &middot; <a href="#top">&uarr; Top</a></span>')
            parts.append("</footer>")
            parts.append("</article>")

        parts.append("</section>")

    parts.append("</section>")
    parts.append('<footer class="docket-footer">')
    parts.append("<span>%s</span>" % L["footer"])
    parts.append('<a class="no-print" href="#top">&uarr; %s</a>' % L["top"])
    parts.append("</footer>")
    parts.append("</main></div>")
    parts.append("<script>%s</script>" % INLINE_JS)
    parts.append("</body></html>")
    return "\n".join(parts)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python docket_gen.py <case-master-folder>")
    case_dir = os.path.abspath(sys.argv[1])
    if not os.path.isdir(case_dir):
        sys.exit("docket_gen: folder not found: %s" % case_dir)

    rows = gather(case_dir)
    state_path = os.path.join(case_dir, "state.json")
    state_data = load_json_safe(state_path) if os.path.isfile(state_path) else None
    statuses = phase_status(case_dir, rows, state_data=state_data)
    caption = extract_case_caption(case_dir, rows, state_data)
    prepared = prepare_records(rows)

    out = render(case_dir, rows, statuses, caption, prepared)
    target = os.path.join(case_dir, "docket.html")
    with open(target, "w", encoding="utf-8") as f:
        f.write(out)
    print("docket written: %s (%d records)" % (target, len(rows)))


if __name__ == "__main__":
    main()