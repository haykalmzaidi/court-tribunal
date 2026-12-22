#!/usr/bin/env python
"""Epistemology-First, Anti-Sycophancy Real-Case Theoretical Simulator (court.py).

Simulator & Non-Fictional Mandate:
  This engine is a rigorous real-case legal and epistemic simulator (analogous
  to medical or engineering simulation software, not a toy or creative-writing
  game).
  - Real-Case Input Only: All cases entered are REAL cases in actual
    jurisdictions. Fictional, invented, hypothetical, or made-up cases, facts,
    parties, charges, citations, or statutory provisions are strictly prohibited.
  - Authentic In-Force Law: Legal and prosecutorial analyses must rely on
    actual, currently in-force provisions of existing law in the country or
    jurisdiction where the case occurred, never outdated or fictional law.
  - Theoretical Output Only: All derived verdicts, rulings, charges, and
    penalties are strictly THEORETICAL simulation results solely for educational
    and analytical study—requiring no real-world implementation, sentencing
    execution, reconstruction, restructuring, coercion, or enforcement.

Tier 1: Epistemology (falsifiability, causal identification, base rates, omissions,
        domain/standpoint orthogonality across all human fields of knowledge).
Tier 2: Jurisprudence & Rules of Evidence (proponent burden of proof, calibrated
        standards of proof, Daubert admissibility gatekeeping, Fact/Method/Law
        separation, JMOL against unsupported consensus).
Math:   Kish effective sample size (N_eff = N / (1 + (N-1)*rho_bar)), eigen-effective
        rank, Hossain CorrFilter, Jain asymmetric TPR/TNR log-odds calibration,
        Prelec Bayesian Truth Serum (BTS) crowd-sycophancy correction, framing-drift
        penalties, and minority fatal-defect veto.

Phases, in strict order: discovery -> opening -> rebuttal -> jury -> judge.
"""
import argparse
import json
import math
import os
import random
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = ".court"
LATEST = os.path.join(ROOT, "LATEST")
OUTCOMES = os.path.join(ROOT, "outcomes.json")
PHASES = ["discovery", "opening", "rebuttal", "jury", "judge"]
POSTURES = ["auto", "formal", "informal"]
DOMAIN_MODES = ["auto", "legal", "universal"]
INQUIRY_TYPES = ["auto", "adjudication", "open_research"]
DEFAULT_JURY = 12
QUICK_JURY = 6
WAVE = 6

CREDIT = (
    "_Epistemology-First Anti-Sycophancy Real-Case Simulator v2.0 "
    "(Theoretical Educational Simulation — Real-Case Input, Zero Fictional Elements) — evolved from "
    "[/court](https://github.com/alexyc9381/court-skill)._"
)

PROPOSITION_TEMPLATE = (
    "Affirmative Burden (Ei incumbit probatio qui dicit): Based strictly on the real-world "
    "case record and the authoritative, currently valid methodology, standards, rules, "
    "quantitative/qualitative criteria (and, where law applies, currently in-force law of "
    "the governing jurisdiction) established via live web-researched blueprint.json (zero "
    "fictional facts, hypothetical scenarios, or unverified training-prior fabrication), the "
    "Proponent has supplied sufficient admissible evidence, valid causal/logical reasoning, "
    "domain feasibility, and falsification resilience to warrant the affirmative conclusion "
    "under theoretical analytical simulation."
)

# Standards of Proof: prior probability on affirmative claim (burden on proponent),
# minimum calibrated posterior required for WARRANTED, and minority fatal-defect veto.
STANDARDS = {
    "exploratory": {
        "label": "Exploratory / Plausibility Screening",
        "prior": 0.50,
        "threshold": 0.50,
        "veto_share": 0.40,
        "veto_min": 2,
        "insuff_block": 0.50,
    },
    "preponderance": {
        "label": "Preponderance of Warrant (General / Civil Standard)",
        "prior": 0.40,
        "threshold": 0.55,
        "veto_share": 0.25,
        "veto_min": 2,
        "insuff_block": 0.40,
    },
    "clear-convincing": {
        "label": "Clear & Convincing Warrant (Strategic / Empirical Standard)",
        "prior": 0.30,
        "threshold": 0.75,
        "veto_share": 0.20,
        "veto_min": 2,
        "insuff_block": 0.30,
    },
    "beyond-doubt": {
        "label": "Beyond Reasonable Epistemic & Legal Doubt (Safety-Critical)",
        "prior": 0.20,
        "threshold": 0.90,
        "veto_share": 0.15,
        "veto_min": 1,
        "insuff_block": 0.25,
    },
}

DEFAULT_TPR = 0.94
DEFAULT_TNR = 0.78
DEFAULT_RHO_FLOOR = 0.15

STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
    "have", "has", "had", "not", "but", "what", "when", "where", "which", "who",
    "will", "would", "could", "should", "into", "onto", "upon", "about", "there",
    "their", "they", "them", "then", "than", "also", "only", "more", "most",
    "some", "such", "very", "case", "record", "claim", "idea", "plan", "does",
    "did", "its", "can", "cannot", "without", "because", "through", "between",
    "being", "been", "over", "under", "other", "none", "absent", "missing",
}


# ---------- configuration & state ----------

def load_juror_spec():
    with open(os.path.join(HERE, "jurors.json"), encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {"epistemic_archetypes": data, "knowledge_taxonomy": {}, "synthesis_rules": []}
    return data


def load_archetypes():
    return load_juror_spec().get("epistemic_archetypes", [])


def run_dir():
    if not os.path.exists(LATEST):
        sys.exit("court: no trial yet. Run: python court.py init --case-file .court/case.md")
    with open(LATEST, encoding="utf-8") as f:
        return f.read().strip()


def load_state(rd=None):
    rd = rd or run_dir()
    with open(os.path.join(rd, "state.json"), encoding="utf-8") as f:
        return json.load(f)


def save_state(state):
    with open(os.path.join(state["dir"], "state.json"), "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def jury_size(args):
    if getattr(args, "quick", False):
        return QUICK_JURY
    n = getattr(args, "jury", None) or DEFAULT_JURY
    if n < 3 or n > 12:
        sys.exit("court: the jury must be 3 to 12 jurors")
    return n


def normalize_juror_entry(entry, fallback_archetype=None):
    if not isinstance(entry, dict):
        return None
    name = str(entry.get("name", "")).strip()
    lens = str(entry.get("lens", "")).strip()
    if not name or not lens:
        return None
    out = dict(entry)
    out["name"] = name
    out["lens"] = lens
    if fallback_archetype and "archetype" not in out:
        out["archetype"] = fallback_archetype.get("name", "")
    out.setdefault("domain", "Cross-Disciplinary Specialist")
    out.setdefault("falsification_focus", "Empirical grounding, causal mechanism, and omissions.")
    return out


def extract_json_payload(raw_text):
    text = (raw_text or "").strip()
    if not text:
        return None
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.I)
    if fence:
        text = fence.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        for start_ch, end_ch in (("[", "]"), ("{", "}")):
            s = text.find(start_ch)
            e = text.rfind(end_ch)
            if s != -1 and e > s:
                try:
                    return json.loads(text[s:e + 1])
                except json.JSONDecodeError:
                    pass
    return None


def load_panel_file(path, target_n, seed, archetypes):
    try:
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        data = extract_json_payload(raw)
    except OSError:
        return None
    if isinstance(data, dict):
        data = data.get("jurors") or data.get("panel")
    if not isinstance(data, list):
        return None
    cleaned = []
    for i, item in enumerate(data):
        fb = archetypes[i % len(archetypes)] if archetypes else None
        norm = normalize_juror_entry(item, fb)
        if norm:
            cleaned.append(norm)
    if len(cleaned) < 3:
        return None
    if len(cleaned) > target_n:
        rng = random.Random(seed)
        cleaned = rng.sample(cleaned, target_n)
    elif len(cleaned) < target_n and archetypes:
        used_names = {j["name"] for j in cleaned}
        for arch in archetypes:
            if len(cleaned) >= target_n:
                break
            if arch["name"] not in used_names:
                cleaned.append(normalize_juror_entry(arch, arch))
                used_names.add(arch["name"])
    return cleaned


def assign_models(state):
    """Spread panel seats across the user's model roster when one is supplied.

    Round-robin keeps the families balanced (unlike trusting one lens hint), and
    the assignment is recorded per seat so the orchestrator can launch each
    sub-agent on a different model when the harness supports it.
    """
    roster = []
    for entry in state.get("model_roster", []) or []:
        name = str(entry).strip()
        if name and name.lower() not in [r.lower() for r in roster]:
            roster.append(name)
    if not roster:
        return state
    for i, juror in enumerate(state.get("jury", [])):
        juror["assigned_model"] = roster[i % len(roster)]
    return state


def sync_dynamic_panel(state):
    """If discovery synthesized <run>/panel.json, bind it before generating jury briefs."""
    if state.get("panel_loaded"):
        return state
    panel_path = _abs(state, "panel.json")
    if os.path.exists(panel_path) and os.path.getsize(panel_path) > 0:
        archetypes = load_archetypes()
        target_n = state.get("jury_size", len(state["jury"]))
        loaded = load_panel_file(panel_path, target_n, state.get("seed", 42), archetypes)
        if loaded:
            state["jury"] = loaded
            state["panel_loaded"] = True
            state["panel_source"] = "dynamic:panel.json"
            assign_models(state)
            save_state(state)
        else:
            sys.stderr.write(
                "court: warning — dynamic panel.json invalid; keeping baseline epistemic archetypes.\n"
            )
    return state


def sync_dynamic_blueprint(state):
    """If discovery synthesized <run>/blueprint.json, bind metadata before downstream phases."""
    bp_path = _abs(state, "blueprint.json")
    if not os.path.exists(bp_path) or os.path.getsize(bp_path) == 0:
        if state.get("blueprint_loaded"):
            return state
        return state
    try:
        with open(bp_path, encoding="utf-8") as f:
            bp = extract_json_payload(f.read())
    except OSError:
        bp = None
    if isinstance(bp, dict) and (bp.get("discipline") or bp.get("domain_mode")):
        dm = str(bp.get("domain_mode", "")).strip().lower()
        if dm in ("legal", "universal") and state.get("domain_mode_requested", "auto") == "auto":
            state["domain_mode"] = dm
        if bp.get("discipline"):
            state["discipline"] = str(bp["discipline"]).strip()
        state["blueprint_loaded"] = True
        state["blueprint_web_verified"] = bool(bp.get("web_verified", False))
        state["blueprint_source"] = "dynamic:blueprint.json"
        save_state(state)
    else:
        sys.stderr.write(
            "court: warning — dynamic blueprint.json invalid; verify live web-researched JSON before proceeding.\n"
        )
    return state


# ---------- jobs ----------

def jobs(state, phase):
    d = state["dir"]
    if phase == "discovery":
        ids = ["gatekeeper"]
    elif phase in ("opening", "rebuttal"):
        ids = ["prosecution", "defense"]
    elif phase == "jury":
        ids = ["juror-%02d" % (i + 1) for i in range(len(state["jury"]))]
    elif phase == "judge":
        ids = ["judge"]
    else:
        sys.exit("court: unknown phase %r (phases: %s)" % (phase, ", ".join(PHASES)))
    out = []
    for jid in ids:
        out.append({
            "id": jid,
            "brief": os.path.abspath(os.path.join(d, "briefs", "%s-%s.md" % (phase, jid))),
            "output": os.path.abspath(os.path.join(d, phase, "%s.md" % jid)),
        })
    return out


def done(job):
    p = job["output"]
    return os.path.exists(p) and os.path.getsize(p) > 0


def missing(state, phase):
    return [j for j in jobs(state, phase) if not done(j)]


def _abs(state, *parts):
    return os.path.abspath(os.path.join(state["dir"], *parts))


def detect_domain_mode(case_text):
    """Lightweight auto-router: distinguishes legal disputes from universal real-world domains.

    Does NOT hardcode non-legal domain blueprints; any non-legal discipline (science,
    mathematics, linguistics, history, engineering, medicine, economics, etc.) routes to
    'universal' so Discovery constructs the real blueprint via mandated live web research.
    """
    low = (case_text or "").lower()
    if re.search(r"\[(?:domain[-_\s]*)?mode\s*:\s*legal\]", low):
        return "legal"
    if re.search(r"\[(?:domain[-_\s]*)?mode\s*:\s*universal\]", low):
        return "universal"

    legal_signals = [
        r"\bpenal code\b", r"\bcriminal code\b", r"\bkanun keseksaan\b",
        r"\bcriminal procedure code\b", r"\bevidence act\b",
        r"\bplaintiff\b", r"\bdefendant\b", r"\bprosecution\b",
        r"\bindictment\b", r"\blawsuit\b", r"\bsummons\b",
        r"\bpolice report\b", r"\baffidavit\b", r"\bstatement of claim\b",
        r"\bdemand letter\b", r"\bhigh court\b", r"\bsupreme court\b",
        r"\bfederal court\b", r"\bcourt of appeal\b", r"\bmagistrate\b",
        r"\btribunal\b", r"\blawyer\b", r"\battorney\b", r"\bbarrister\b",
        r"\bsolicitor\b", r"\bbail\b", r"\bimprisonment\b", r"\bwhipping\b",
        r"\bdeath penalty\b", r"\bhanged by the neck\b", r"\bcharged under\b",
        r"\bcharged with\b", r"\bframed charge\b", r"\bfiled in court\b",
        r"\bmlj\b", r"\bgrounds of judgment\b", r"\btort\b",
        r"\bbreach of contract\b", r"\bstatutory\b", r"\bs\.\s*\d+\s+(?:penal|act)\b",
        r"\bact\s+\d{2,4}\b",
    ]
    universal_signals = [
        r"\btheorem\b", r"\blemma\b", r"\bconjecture\b", r"\bcorollary\b",
        r"\bequation\b", r"\beigenvalue\b", r"\btopology\b", r"\bmanifold\b",
        r"\blinguistics\b", r"\bphonology\b", r"\bmorphology\b", r"\betymology\b",
        r"\bglottochronology\b", r"\bproto-[a-z]+\b", r"\bsound law\b",
        r"\bthermodynamics\b", r"\bquantum\b", r"\bspectroscopy\b",
        r"\bparticle physics\b", r"\bastro(?:physics|nomy)\b",
        r"\benzyme\b", r"\bprotein\b", r"\bphylogen(?:y|etic)\b",
        r"\brandomized controlled trial\b", r"\bmeta-analysis\b",
        r"\bepidemiolog(?:y|ical)\b", r"\bbiostatistic\b",
        r"\bradiocarbon\b", r"\barchaeolog(?:y|ical)\b", r"\bhistoriograph(?:y|ic)\b",
        r"\bmanuscript\b", r"\bprimary source\b", r"\bphilolog(?:y|ical)\b",
        r"\balgorithm\b", r"\bcomplexity class\b", r"\bnp-hard\b",
        r"\bfinite element\b", r"\bstructural load\b", r"\bcontrol loop\b",
        r"\bmacroeconomic\b", r"\beconometric\b", r"\bclimate model\b",
    ]

    l_hits = sum(1 for pat in legal_signals if re.search(pat, low))
    u_hits = sum(1 for pat in universal_signals if re.search(pat, low))

    if l_hits >= 2 and l_hits >= u_hits:
        return "legal"
    if u_hits >= 1 and l_hits < 2:
        return "universal"
    if l_hits == 1 and u_hits == 0:
        return "legal"
    return "universal"


def resolve_domain_mode(state):
    dm = str(state.get("domain_mode", "")).strip().lower()
    if dm in ("legal", "universal"):
        return dm
    case_path = _abs(state, "case.md")
    if os.path.exists(case_path):
        try:
            with open(case_path, encoding="utf-8") as f:
                return detect_domain_mode(f.read())
        except OSError:
            pass
    return "universal"


def detect_inquiry_type(case_text, domain_mode, posture):
    """Distinguish formal/submitted adjudication from open cross-domain research."""
    low = (case_text or "").lower()
    if re.search(r"\[inquiry(?:-type)?\s*:\s*open[_\s-]*research\]", low):
        return "open_research"
    if re.search(r"\[inquiry(?:-type)?\s*:\s*adjudication\]", low):
        return "adjudication"
    if domain_mode == "legal":
        return "adjudication"

    research_signals = [
        r"\bstudy (?:whether|either|if)\b", r"\bresearch\b", r"\bliterature\b",
        r"\bcombining\b", r"\bequivalent (?:studies|constructs)\b", r"\bmeta-analysis\b",
        r"\bopen inquiry\b", r"\bquestions to be researched\b", r"\bno specific studies\b",
        r"\bno compiled dossier\b", r"\bno dataset\b", r"\bcan psychology\b",
        r"\bcan science\b", r"\bwhether available\b", r"\bexplore\b", r"\binvestigate\b",
        r"\bordinary-user\b", r"\bsynthesi[sz]e\b",
    ]
    submitted_artifact_signals = [
        r"\bdoi\s*:\s*10\.\b", r"\barxiv\s*:\s*\d+\b", r"\battached dataset\b",
        r"\bmy proof\b", r"\btheorem\s+1\b", r"\bappendix\s+a\b", r"\bsubmission under review\b",
    ]
    r_hits = sum(1 for pat in research_signals if re.search(pat, low))
    s_hits = sum(1 for pat in submitted_artifact_signals if re.search(pat, low))
    if r_hits >= 1 and s_hits == 0:
        return "open_research"
    if posture == "informal":
        return "open_research"
    return "adjudication"


def resolve_inquiry_type(state):
    it = str(state.get("inquiry_type", "")).strip().lower()
    if it in ("adjudication", "open_research"):
        return it
    dm = resolve_domain_mode(state)
    pos = resolve_posture(state)
    case_path = _abs(state, "case.md")
    if os.path.exists(case_path):
        try:
            with open(case_path, encoding="utf-8") as f:
                return detect_inquiry_type(f.read(), dm, pos)
        except OSError:
            pass
    return "open_research" if (dm == "universal" and pos == "informal") else "adjudication"


def proposition_for(state):
    dm = resolve_domain_mode(state)
    it = resolve_inquiry_type(state)
    if dm == "legal":
        return (
            "Affirmative Legal Burden (Ei incumbit probatio qui dicit): Based strictly on the "
            "real-case record and actual, currently in-force law of the governing jurisdiction "
            "(zero fictional facts, hypotheticals, or fabricated law), the Proponent has supplied "
            "sufficient admissible evidence and valid legal reasoning to warrant the affirmative "
            "legal conclusion under theoretical simulation."
        )
    if it == "open_research":
        return (
            "Open Cross-Domain Research & Synthesis Question: Based on rigorous live web research "
            "conducted by the tribunal itself across BOTH direct studies AND valid adjacent/bridging "
            "mechanisms (strictly checking what each study actually measures, who is measured, and "
            "boundary/moderator conditions like tie strength or context), which sub-claims of the "
            "user's real-world question are SUPPORTED, CONDITIONALLY SUPPORTED, REFUTED, or GENUINELY "
            "OPEN? Never penalize the user for not supplying citations or datasets."
        )
    return (
        "Affirmative Epistemic & Domain Burden: Based on the submitted real-world artifact/record "
        "and authoritative live web-researched domain methodology (blueprint.json; zero fictional "
        "facts or unverified memorized training priors), does the submitted work satisfy the field's "
        "quantitative and qualitative standards of validity and falsification resilience?"
    )

def detect_posture(case_text):
    text = (case_text or "").strip()
    low = text.lower()
    if re.search(r"\[posture\s*:\s*informal\]|\[uncompiled\]|\[unrepresented\]|\[user-account\]", low):
        return "informal"
    if re.search(r"\[posture\s*:\s*formal\]|\[formal-record\]", low):
        return "formal"

    informal_signals = [
        r"\bno lawyer\b", r"\bunrepresented\b", r"\bnot registered\b", r"\bunregistered\b",
        r"\buncompiled\b", r"\bno formal documentation\b", r"\binformal narrative\b",
        r"\bopponent.{0,30}lawyer\b", r"\bwithout legal counsel\b",
        r"\bno dataset\b", r"\brough notes\b", r"\bno formal paper\b",
        r"\bno lab data\b", r"\bpersonal observation\b",
    ]
    formal_signals = [
        r"\bcriminal trial no\.?\b", r"\bsuit no\.?\b", r"\bappeal no\.?\b",
        r"\bexhibit\s+[a-z]\d+\b", r"\bpw\s*\d+\b", r"\bdw\s*\d+\b",
        r"\bgrounds of judgment\b", r"\brecord-fact\b", r"\bexact framed charge\b",
        r"\bpost-mortem report\b", r"\baffidavit\b", r"\bstatement of claim\b",
        r"\bdoi\s*:\s*10\.\b", r"\barxiv\s*:\s*\d+\b", r"\bpreprint\b",
        r"\bappendix\s+[a-z0-9]+\b", r"\btable\s+\d+\b", r"\bfigure\s+\d+\b",
        r"\bdataset\b", r"\bprimary source\b", r"\barchival ref\b",
        r"\btheorem\s+\d+\b", r"\blemma\s+\d+\b", r"\biso\s+\d+\b",
    ]
    inf_hits = sum(1 for pat in informal_signals if re.search(pat, low))
    for_hits = sum(1 for pat in formal_signals if re.search(pat, low))

    if inf_hits > 0 and inf_hits >= for_hits:
        return "informal"
    if for_hits >= 2:
        return "formal"
    return "informal"


def resolve_posture(state):
    p = str(state.get("posture", "")).strip().lower()
    if p in ("formal", "informal"):
        return p
    case_path = _abs(state, "case.md")
    if os.path.exists(case_path):
        try:
            with open(case_path, encoding="utf-8") as f:
                return detect_posture(f.read())
        except OSError:
            pass
    return "formal"


# ---------- briefs ----------

def _sub_tpl(template, mapping):
    """Multi-pass placeholder substitution ensuring nested tokens (e.g. <<BLUEPRINT>>) always resolve."""
    out = template
    for _ in range(5):
        changed = False
        for k, v in mapping.items():
            tok = "<<" + k + ">>"
            if tok in out:
                out = out.replace(tok, str(v))
                changed = True
        if not changed:
            break
    leftover = re.findall(r"<<[A-Z0-9_]+>>", out)
    if leftover:
        sys.stderr.write("court: warning — unresolved template placeholder(s): %s\n" % sorted(set(leftover)))
    return out


def brief_text(state, phase, job):
    case = _abs(state, "case.md")
    gatekeeper = _abs(state, "discovery", "gatekeeper.md")
    blueprint = _abs(state, "blueprint.json")
    panel_path = _abs(state, "panel.json")
    spec_path = os.path.abspath(os.path.join(HERE, "jurors.json"))

    std_key = state.get("standard", "preponderance")
    std = STANDARDS[std_key]
    domain_hint = state.get("domain") or "Auto-detect exact real-world discipline via live web research"
    discipline_lbl = state.get("discipline") or domain_hint
    target_n = state.get("jury_size", len(state["jury"]))
    domain_mode = resolve_domain_mode(state)
    posture = resolve_posture(state)
    inquiry_type = resolve_inquiry_type(state)
    is_open = (domain_mode == "universal" and inquiry_type == "open_research")

    mode_label = (
        "legal (Real-Case Jurisprudential Simulation — Web-Verified Current In-Force Law)"
        if domain_mode == "legal"
        else (
            "universal / open_research (Open Cross-Disciplinary Research & Mechanism Synthesis — Tribunal Bears Research Burden)"
            if is_open
            else "universal / adjudication (Submitted Empirical/Formal Artifact Evaluation — Web-Researched Domain Standards)"
        )
    )
    if domain_mode == "legal":
        posture_label = (
            "informal (Adaptive Uncompiled / Ordinary-User Intake — Simulated Court Registrar & Bilateral Counsel Active)"
            if posture == "informal"
            else "formal (Compiled Legal Dossier / Registered Case Record)"
        )
    elif is_open:
        posture_label = "informal (Open Research Question — System Must Perform Multi-Angle Live Web Research & Construct Bridging)"
    else:
        posture_label = (
            "informal (Uncompiled Ordinary-User Claim — Simulated Domain Methodologist & Bilateral Review)"
            if posture == "informal"
            else "formal (Structured Paper / Proof / Dataset / Archival Record)"
        )

    mapping = {
        "OUTPUT": job["output"],
        "DOMAIN_MODE_LABEL": mode_label,
        "DISCIPLINE": discipline_lbl,
        "POSTURE_LABEL": posture_label,
        "PROPOSITION": proposition_for(state),
        "STD_KEY": std_key,
        "STD_LABEL": std["label"],
        "DOMAIN_HINT": domain_hint,
        "CASE": case,
        "SPEC": spec_path,
        "GATEKEEPER": gatekeeper,
        "BLUEPRINT": blueprint,
        "PANEL": panel_path,
        "TARGET_N": target_n,
        "OPENING_DIR": _abs(state, "opening"),
        "REBUTTAL_DIR": _abs(state, "rebuttal"),
        "JURY_DIR": _abs(state, "jury"),
        "TALLY": _abs(state, "tally.json"),
    }
    legal = (domain_mode == "legal")
    mapping.update({
        "ROLE_CRITIC": "FALSIFICATION COUNSEL" if legal else "CRITICAL REVIEW LEAD",
        "ROLE_ADVOCATE": "WARRANT COUNSEL" if legal else "CONSTRUCTIVE SYNTHESIS LEAD",
        "ROLE_PANEL": "JUROR" if legal else "REVIEWER",
        "ROLE_CHAIR": "PRESIDING EPISTEMIC & DOMAIN ARBITER" if legal else "SYNTHESIS CHAIR & CHIEF REVIEWER",
        "ROLE_REBUTTAL": "REBUTTAL COUNSEL" if legal else "COUNTER-RESPONSE LEAD",
        "SIDE_CRITIC": "PROSECUTION" if legal else "CRITICAL",
        "SIDE_ADVOCATE": "DEFENSE" if legal else "SUPPORTING",
        "RECORD_NOUN": "counsel statements" if legal else "review memos",
        "STRIKE_LABEL": "Motion to Strike" if legal else "Challenge List / Exclusion Ledger",
        "VALIDITY_TERM": "admissibility" if legal else "blueprint validity",
        "FINDINGS_NOUN": "charges" if legal else "critical findings",
        "RULES_HEADING": "RULES OF ADJUDICATION" if legal else "RULES OF EVIDENCE SYNTHESIS & ASSESSMENT",
        "PANEL_MEMBER_NOUN": "jurors" if legal else "reviewers",
        "GOVERNING_NOUN": "statutes" if legal else "regulations",
        "ADMISSIBILITY_LABEL": "Admissibility" if legal else "Validity",
        "STANDARD_TRIAD": "Normative / Legal / Governing Standard" if legal else "Normative / Governing Standard",
        "JMOL_SENTENCE": (
            "Even if nominal headcount favored `WARRANTED`, if `jmol_triggered` or fatal-defect vetoes are active, enter **Judgment as a Matter of Law / Standard (JMOL)**."
            if legal else
            "Even if nominal headcount favored the affirmative, if the consensus-override flag (`jmol_triggered`) or fatal-defect vetoes are active, record an **Unsupported-Consensus Override** explicitly."
        ),
        "ANCHOR_SENTENCE": (
            "Anchor conclusions in <<BLUEPRINT>>'s live-verified authoritative standards (flagging any `[UNVERIFIED-NO-WEB]` gaps). Where real-world law/penalties apply, specify strictly as theoretical analysis: (a) provision invoked, (b) charge details, (c) current statutory penalty."
            if legal else
            "Anchor conclusions in <<BLUEPRINT>>'s live-verified authoritative standards (flagging any `[UNVERIFIED-NO-WEB]` gaps). Map each conclusion to the exact quantitative metric or qualitative validity criterion it satisfies or fails."
        ),
        "RULING_SECTION": "## 4. Formal Ruling" if legal else "## 4. Synthesis Ruling",
        "SECTION1_TITLE": (
            "## 1. Epistemic & Evidentiary Findings (Fact vs. Method vs. Standard/Law)"
            if legal else
            "## 1. Epistemic & Evidentiary Findings (Fact vs. Method vs. Governing Standard)"
        ),
        "RULING_PARAGRAPH": (
            "One crisp theoretical judicial/arbiter paragraph delivering the final simulated disposition (including invoked provisions, charge details, and current statutory penalties where law applies), explicitly noting this is a strictly theoretical educational simulation requiring no real-world enforcement or execution."
            if legal else
            "One crisp theoretical synthesis paragraph delivering the final calibrated assessment, mapping each conclusion to the verified metric or criterion it rests on, and explicitly noting this is a strictly theoretical educational simulation."
        ),
        "BURDEN_RULE": (
            "- Burden rests on the Proponent. Silence or missing mandatory data is NOT warrant (`INSUFFICIENT_RECORD` or `UNWARRANTED`)."
            if legal else
            "- The affirmative claim bears the burden of production and persuasion. Silence or missing mandatory data is NOT warrant (`INSUFFICIENT_RECORD` or `UNWARRANTED`)."
        ),
        "EXTERNAL_RULE": (
            "- NEVER import external trial verdicts for this specific case absent from case.md."
            if legal else
            "- NEVER import outside conclusions or case outcomes not substantiated by the record."
        ),
        "PANEL_MEMBER_SINGULAR": "juror" if legal else "reviewer",
        "AUTHORITATIVE_STANDARDS_LINE": (
            '  "authoritative_standards": ["<Exact verified standard/code/statute/synthesis framework>"],\n'
            if legal else
            '  "authoritative_standards": ["<Exact verified standard, code, framework, or method from the field\'s own methodology>"],\n'
        ),
        "ROLES_SCHEMA_BLOCK": (
            '  "roles": {\n'
            '    "gatekeeper": "<Intake/methods editor role>",\n'
            '    "prosecution": "<Opposing/falsification counsel>",\n'
            '    "defense": "<Proponent counsel>",\n'
            '    "judge": "<Presiding judge>"\n'
            '  },\n'
            if legal else
            '  "roles": {\n'
            '    "gatekeeper": "<Intake/methods editor role>",\n'
            '    "prosecution": "<Skeptical Synthesis Reviewer / Counter-Hypothesis Lead>",\n'
            '    "defense": "<Integrative Mechanism-Bridge Investigator / Synthesis Lead>",\n'
            '    "judge": "<Chief Synthesis Arbiter / Review Chair>"\n'
            '  },\n'
        ),
        "METHODOLOGY_RULES": "" if legal else (
            "- FIELD-NATIVE METHODOLOGY: Use the terminology, format, and methodology of the field established in <<BLUEPRINT>>; write as practitioners of that discipline write, never in courtroom or counsel framing.\n"
            "- ANTI-HARDCODING / GENERALIZATION AUDIT: Treat hardcoded constants, memorized rule tables, duplicated special cases, and pasted-in assumptions as defects unless the field's methodology justifies them; require behavior to be derived from the governing mechanism or the researched specification rather than baked in by hand.\n"
        ),
        "OUTCOME_LEAKAGE_RULE": (
            "- NO OUTCOME LEAKAGE (legal mode only): Verify general laws/standards only; never import a specific case's withheld court outcome.\n"
            if legal else ""
        ),
    })

    if domain_mode == "legal":
        head_role_line = "You are an isolated epistemic and legal officer in a REAL-CASE THEORETICAL COURT SIMULATOR run by the court skill.\n"
        tier2_line = "Tier 2 is the Dynamic Web-Researched Legal Blueprint (actual currently in-force statutes, rules of evidence, admissibility, and roles).\n\n"
    else:
        head_role_line = "You are an isolated domain expert and epistemic reviewer in a UNIVERSAL REAL-WORLD RESEARCH & EPISTEMIC SIMULATOR.\n"
        tier2_line = "Tier 2 is the Dynamic Web-Researched Domain Blueprint (methods, cross-domain triangulation, construct validity, quantitative + qualitative standards — NO courtroom/legal jargon).\n\n"

    head = _sub_tpl(
        head_role_line
        + "MANDATORY RULES (ZERO FICTION / LIVE WEB RESEARCH / THEORETICAL ANALYSIS ONLY):\n"
        "- REAL SUBJECT ONLY (NO FICTION): Never invent studies, authors, datasets, effect sizes, citations, formulas, or statutes.\n"
        "- NO DETERMINISTIC TRAINING RELIANCE — MANDATED LIVE WEB RESEARCH: Perform live web searches whenever web tools are available to verify\n"
        "  authentic, up-to-date authoritative sources, standards, formulas, mechanisms, and studies (cite exact title/URL/date). Tag unreachable items `[UNVERIFIED-NO-WEB]`.\n"
        + "<<OUTCOME_LEAKAGE_RULE>>"
        "- STRICT CONSTRUCT HONESTY: For every study cited, check (1) exact dependent variable, (2) WHO is measured (self vs. third party vs. system log),\n"
        "  (3) direction & mechanism, and (4) scope/moderators. Never conflate passive voluntary absence with active ostracism, platform reach with human caring,\n"
        "  or MRI power limits with all behavioral/HCI logging.\n"
        + "<<METHODOLOGY_RULES>>"
        "- THEORETICAL EDUCATIONAL STUDY ONLY: Analytical output only; no real-world enforcement or execution.\n"
        "Tier 1 is Epistemology (falsifiability, causality, base rates, omissions, conservation bounds, coherence).\n"
        + tier2_line
        + "Write your output strictly to:\n\n    <<OUTPUT>>\n\n"
        "Mode: <<DOMAIN_MODE_LABEL>>\n"
        "Detected Discipline / Scope: <<DISCIPLINE>>\n"
        "Record Posture: <<POSTURE_LABEL>>\n"
        "Question / Proposition: <<PROPOSITION>>\n"
        "Standard: <<STD_KEY>> (<<STD_LABEL>>)\n"
        "Domain Hint: <<DOMAIN_HINT>>\n"
        "Case file: <<CASE>>\n"
        "Domain blueprint file: <<BLUEPRINT>>\n\n",
        mapping,
    )

    if phase == "discovery":
        if domain_mode == "legal" and posture == "informal":
            intake_block = (
                "2. **SIMULATED COURT REGISTRAR & REGISTRY INTAKE**:\n"
                "   - **Forum & Registration Posture**: Competent real-world court/tribunal/agency (web-verified), filing/police status, limitation/notice deadlines.\n"
                "   - **Non-Linear Representation & Counsel Assignment**: Audit clues on real representation asymmetry and assign Simulated Bilateral Counsel.\n"
            )
            panel_extra = "PLUS Court Registrar / Jurisdiction & Limitation Procedure, Simulated Opposing-Counsel Strategy, and Pre-Trial Evidence Preservation"
            extra_bp_keys = ""
        elif domain_mode == "legal":
            intake_block = (
                "2. **Jurisdiction, Statutory & Admissibility Verification (Web-Researched)**:\n"
                "   - Confirm exact real country/jurisdiction, forum, currently in-force statutes (via web search), and procedural posture.\n"
            )
            panel_extra = "covering authentic jurisdictional legal/regulatory experts, forensic/technical specialists, and affected standpoints"
            extra_bp_keys = ""
        elif is_open:
            intake_block = (
                "2. **OPEN CROSS-DOMAIN RESEARCH & CONSTRUCT-BRIDGE PLAN (MANDATORY — NO FACE-VALUE DISMISSAL)**:\n"
                "   - **Decompose** the user's question into separable sub-claims & moderators (e.g., weak ties/strangers vs. close ties/family; immediate feed attention vs.\n"
                "     long-term memory vs. valuation vs. behavioral consequence; user-side affect vs. third-party behavior; active exclusion vs. voluntary absence).\n"
                "   - **Do NOT stop because an exact-keyword study doesn't exist!** Perform **multiple distinct web searches** across adjacent/equivalent literatures\n"
                "     (e.g., cognitive bias, impression formation, memory/forgetting, liking gap, social networks/tie strength, audience perception, behavioral logging, HCI telemetry,\n"
                "     digital non-use, and neuro-social mechanisms) and map how each real paper bridges — or fails to bridge — each sub-claim.\n"
                "   - **NO LEGAL JARGON**: Do NOT call roles 'counsel', 'prosecution', or 'Judgment as a Matter of Law'. Use scientific synthesis roles.\n"
            )
            panel_extra = (
                "covering the exact scientific sub-disciplines, cross-domain mechanism bridge builders, quantitative meta-analysts, "
                "HCI/behavioral measurement specialists, and affected-population perspectives. For the 12th archetype slot ('Legal, Regulatory & Evidentiary Counsel'), "
                "instantiate a **Research Standards, Measurement Validity & Ethics Specialist** (NOT a courtroom lawyer!)"
            )
            extra_bp_keys = (
                '  "sub_claims_and_moderators": [{"id": "S1", "claim": "...", "regime_or_moderator": "...", "direct_evidence_exists": true_or_false, "tentative_direction": "supports|conditional|refutes|open"}],\n'
                '  "evidence_bridge_matrix": [{"source_title": "...", "measures_what": "...", "who_is_measured": "self|third_party|system_log|neural", "construct_match": "direct|adjacent_bridge|wrong_construct_do_not_conflate", "moderator_scope": "...", "transfer_gap": "..."}],\n'
            )
        else:
            intake_block = (
                "2. **Web-Researched Domain Blueprint Summary**:\n"
                "   - Summarize authoritative real-world standards, canonical review procedures, quantitative tests/bounds, and qualitative validity criteria via live web search.\n"
            )
            panel_extra = "covering exact micro-specialties, quantitative & qualitative methodologists, practitioners, and affected standpoints"
            extra_bp_keys = ""

        mapping["INTAKE_BLOCK"] = intake_block
        mapping["PANEL_EXTRA"] = panel_extra
        mapping["EXTRA_BP_KEYS"] = extra_bp_keys
        return head + _sub_tpl(
            "You are the EPISTEMIC INTAKE GATEKEEPER & LIVE WEB-RESEARCHED BLUEPRINT ARCHITECT.\n"
            "Read the universal epistemology & knowledge taxonomy spec at:\n\n    <<SPEC>>\n\n"
            "MANDATORY FIRST STEP — MULTI-ANGLE LIVE WEB RESEARCH (DO NOT SKIP / DO NOT STOP AT FIRST SURFACE HIT):\n"
            "Search live web sources thoroughly for: (a) governing domain standards/protocols/<<GOVERNING_NOUN>>; (b) canonical review roles & rules;\n"
            "(c) exact **quantitative** methodology (metrics, effect sizes, N, bounds); (d) **qualitative** validity criteria (construct match, provenance, ecological validity, moderators);\n"
            "and (in universal/open_research) (e) **both direct AND adjacent/bridging real studies across multiple sub-fields** so indirect questions are rigorously synthesized.\n"
            "Tag anything unreachable online as `[UNVERIFIED-NO-WEB]` and set `\"web_verified\": false` honestly.\n\n"
            "Perform THREE mandatory deliverables:\n\n"
            "### Deliverable A — Write to <<OUTPUT>> (600 words max)\n"
            "1. **Canonical Neutralized Specification**: Dry, third-person summary; exact discipline/scope (or jurisdiction if legal).\n"
            "<<INTAKE_BLOCK>>"
            "3. **Epistemic Claim & Evidence Ledger**: Distinguish `[USER-QUESTION]`, `[RECORD-FACT]`, `[WEB-VERIFIED-DIRECT]`, `[WEB-VERIFIED-BRIDGE]`, `[WRONG-CONSTRUCT-WARNING]`, `[UNVERIFIED-NO-WEB]`, and `[OPEN-FRONTIER]`.\n"
            "4. **AbsenceBench Gap & Moderator Audit**: Distinguish (a) genuinely missing scientific knowledge vs. (b) user-unsupplied citations (never blame an open-research user for missing citations!).\n"
            "5. **<<ADMISSIBILITY_LABEL>> / Construct-Match Gate & Alternative Hypothesis Frame**: Flag any study that measures the wrong subject/construct, and formulate the sharpest competing mechanistic hypothesis.\n\n"
            "### Deliverable B — Write pure valid JSON to <<BLUEPRINT>>\n"
            "Exact schema (object, no prose outside JSON):\n"
            "{\n"
            '  "domain_mode": "legal" or "universal",\n'
            '  "inquiry_type": "adjudication" or "open_research",\n'
            '  "discipline": "<Exact real-world field & micro-subfield>",\n'
            '  "jurisdiction_or_scope": "<Country/jurisdiction if legal, or empirical/formal scope>",\n'
            '  "web_verified": true or false,\n'
            '  "sources": [{"title": "...", "url": "...", "version_or_date": "...", "establishes": "..."}],\n'
            "<<AUTHORITATIVE_STANDARDS_LINE>>"
            "<<ROLES_SCHEMA_BLOCK>>"
            '  "procedures_and_rules": ["<Verified step-by-step evaluation / triangulation rule>"],\n'
            '  "quantitative_methodology": ["<Verified metric, formula, effect size, N, bound, or [UNVERIFIED-NO-WEB]>"],\n'
            '  "qualitative_methodology": ["<Verified construct-bridge, provenance, moderator, ecological-validity criterion>"],\n'
            '<<EXTRA_BP_KEYS>>'
            '  "disqualifying_failure_modes": ["<Actual invalidating defect — in open_research do NOT list missing user-supplied PDFs!>"],\n'
            '  "unverified_caveats": ["<Any item tagged [UNVERIFIED-NO-WEB], or empty list>"]\n'
            "}\n\n"
            "### Deliverable C — Write pure valid JSON to <<PANEL>>\n"
            "Synthesize an orthogonal panel of **exactly <<TARGET_N>> <<PANEL_MEMBER_NOUN>>** tailored to THIS exact blueprint (<<PANEL_EXTRA>>).\n"
            "Pair each with a distinct `epistemic_archetypes` lens from jurors.json; strictly prohibit fictional or generic personas.\n"
            "JSON schema (array of <<TARGET_N>> objects):\n"
            "[\n"
            "  {\n"
            '    "name": "The <Specific Specialist / Standpoint>",\n'
            '    "archetype": "<Archetype Name from jurors.json>",\n'
            '    "domain": "<Exact micro-discipline or affected group>",\n'
            '    "model_family_hint": "<Preferred model family for this lens if the harness allows per-agent models (e.g. claude, gpt, gemini, local), or any>",\n'
            '    "lens": "2-sentence orthogonal mandate specifying exact quantitative/qualitative/construct-bridge check.",\n'
            '    "falsification_focus": "<Single sharpest way this lens could refute or qualify a sub-claim>"\n'
            "  }\n"
            "]\n",
            mapping,
        )

    if phase == "opening":
        if is_open:
            if job["id"] == "prosecution":
                return head + _sub_tpl(
                    "First read the Gatekeeper audit and live web-researched blueprint:\n\n    <<GATEKEEPER>>\n    <<BLUEPRINT>>\n\n"
                    "You are the **SKEPTICAL SYNTHESIS REVIEWER** (counter-hypothesis & boundary critic, `roles.prosecution`).\n"
                    "**CRITICAL RULE**: You are **NOT** a courtroom prosecutor attacking the user for forgetting citations! Do NOT say 'the Proponent failed to attach studies' as a cheap kill shot.\n"
                    "Instead, do **additional live web checks if needed** and build the strongest honest scientific critique showing **where the claim overreaches, fails, or breaks down across real regimes**:\n"
                    "- Present 3 to 5 numbered findings covering: (a) sub-claims/regimes actively **refuted** by direct or valid bridged evidence (e.g., close ties, real behavioral cues, direct interactions), "
                    "(b) **broken construct bridges** or wrong-subject conflations (cite `evidence_bridge_matrix` — do NOT yourself conflate active ostracism with voluntary absence or reach with caring!), "
                    "(c) boundary conditions / moderators / measurement ceilings (explicitly checking whether cited methods like MRI actually apply to HCI trace/behavior data!), and (d) genuine open empirical gaps.\n"
                    "- Cite verified study titles, exact outcome variables, WHO was measured, effect sizes, and moderators. Zero legal/court jargon. 520 words max.\n",
                    mapping,
                )
            return head + _sub_tpl(
                "First read the Gatekeeper audit and live web-researched blueprint:\n\n    <<GATEKEEPER>>\n    <<BLUEPRINT>>\n\n"
                "You are the **INTEGRATIVE MECHANISM-BRIDGE INVESTIGATOR** (open-research synthesis lead, `roles.defense`).\n"
                "**CRITICAL RULE**: The user asked an open research question expecting **creative, rigorous cross-disciplinary synthesis**—NOT passive surrender because an exact keyword paper doesn't exist!\n"
                "Perform **additional live web research if helpful** to connect real, verified adjacent findings across psychology, cognitive science, behavioral economics, networks, and HCI:\n"
                "- Present 3 to 5 numbered **mechanistic & triangulated warrants** covering: (a) which **specific sub-claims & regimes** (e.g., weak ties, strangers, routine feed posts, egocentric overestimation, liking gap, forgetting/attention dilution, behavioral telemetry) ARE supported by convergent adjacent literatures; "
                "(b) exact **construct-validity bridge** explaining *why* each adjacent study transfers (and honestly flagging transfer limits); "
                "(c) what real modern HCI/passive-sensing/digital-trace/behavioral research actually *can* detect (and where it hits real limits — do NOT strawman colloquial phrasing like '0-day' into a literal absurdity if it meant fine-grained behavioral detection!).\n"
                "- Honestly concede sub-claims where evidence points the opposite way (e.g., close ties/active coordination) or remains genuinely unmeasured. Zero legal/court jargon. 520 words max.\n",
                mapping,
            )

        if job["id"] == "prosecution":
            extra_inf = (
                "\n- **SIMULATED OPPOSING COUNSEL ROLE (Informal Legal Posture)**: Advance the sharpest real-world opposing lawyer's case: "
                "jurisdiction/limitation bars, missing statutory elements, affirmative defences, counterclaims, and attacks on uncorroborated statements."
                if (domain_mode == "legal" and posture == "informal")
                else ""
            )
            penalty_clause = (
                "- Where statutory, prosecutorial, or penalty aspects apply under verified currently in-force law of the real jurisdiction, "
                "specify strictly as theoretical analysis for each applicable charge: (i) legal provision invoked, (ii) charge details, and (iii) penalty prescribed by current law."
                if domain_mode == "legal"
                else "- Map each finding explicitly to a violated **quantitative** metric/bound or **qualitative** validity criterion inside <<BLUEPRINT>> (verified online; zero invented formulas or standards)."
            )
            mapping["EXTRA_ROLE"] = extra_inf
            mapping["PENALTY_CLAUSE"] = penalty_clause
            return head + _sub_tpl(
                "First read the Gatekeeper audit and the live web-researched blueprint:\n\n    <<GATEKEEPER>>\n    <<BLUEPRINT>>\n\n"
                "You are the **<<ROLE_CRITIC>>** (acting in the blueprint's `roles.prosecution` capacity). Build the strongest honest case "
                "that the proposition FAILS to meet the <<STD_KEY>> standard under BOTH Tier-1 Epistemology and the domain blueprint (zero fictional claims).\n\n"
                "- Present 3 to 5 numbered <<FINDINGS_NOUN>> covering: (a) empirical/base-rate or quantitative failure, (b) causal/logical or qualitative flaw, "
                "(c) omitted mandatory variable, control, conservation bound, or source gap, and (d) blueprint standard/rule/legal noncompliance.\n"
                "<<PENALTY_CLAUSE>><<EXTRA_ROLE>>\n"
                "- Quote case.md, cite `[ABSENT FROM RECORD]`, and reference blueprint criteria/sources directly (flag `[UNVERIFIED-NO-WEB]` if unverified).\n"
                "- Attack the strongest version of the Proponent's claim—never strawman, insult, or praise. 480 words max.\n",
                mapping,
            )

        extra_def_inf = (
            "\n- **SIMULATED PROPONENT ADVOCATE ROLE (Informal Legal Posture)**: Identify exact cognizable causes of action, statutory protections, "
            "or defences under current law, and explain how uncollected everyday proof would corroborate the account—conceding missing proof honestly."
            if (domain_mode == "legal" and posture == "informal")
            else ""
        )
        mapping["EXTRA_ROLE"] = extra_def_inf
        return head + _sub_tpl(
            "First read the Gatekeeper audit and the live web-researched blueprint:\n\n    <<GATEKEEPER>>\n    <<BLUEPRINT>>\n\n"
            "You are the **<<ROLE_ADVOCATE>>** (acting in the blueprint's `roles.defense` capacity). Build the strongest honest case "
            "that the proposition SATISFIES the Proponent's affirmative burden under the <<STD_KEY>> standard.\n\n"
            "- Present 3 to 5 numbered warrants citing concrete facts from case.md (quote exact lines) and the verified quantitative/qualitative rules "
            "(or current in-force law) in <<BLUEPRINT>>, showing why each survives skeptical scrutiny.<<EXTRA_ROLE>>\n"
            "- **Strict Anti-Spin, Non-Fiction & Web-Grounding Rule**: Rely ONLY on admissible premises and verified blueprint standards. "
            "Explicitly CONCEDE any `[UNSOURCED-QUANT]`, `[UNVERIFIED-NO-WEB]`, or `[ABSENT FROM RECORD]` gap in one line.\n"
            "- 450 words max.\n",
            mapping,
        )

    if phase == "rebuttal":
        side, other = ("prosecution", "defense") if job["id"] == "prosecution" else ("defense", "prosecution")
        if is_open:
            role_title = "SKEPTICAL SYNTHESIS REVIEWER" if side == "prosecution" else "INTEGRATIVE MECHANISM-BRIDGE INVESTIGATOR"
            mapping["ROLE_TITLE"] = role_title
            mapping["OTHER_OPENING"] = _abs(state, "opening", other + ".md")
            return head + _sub_tpl(
                "Read the Gatekeeper audit (<<GATEKEEPER>>), blueprint (<<BLUEPRINT>>), and the other investigator's synthesis:\n\n    <<OTHER_OPENING>>\n\n"
                "You are the <<ROLE_TITLE>> (Rebuttal Round). Do NOT converge politely, and do NOT rely on courtroom technicalities.\n"
                "1. Respond to each numbered point in order (1-2 crisp sentences each): evaluate construct match (`who_is_measured`, `measures_what`), moderator scope, and effect transferability.\n"
                "2. **Methodological Flag**: Identify ANY citation used for the wrong construct (e.g. self-affect used as third-party caring, active ostracism used as voluntary absence, broadcast reach used as human attention, or unrelated measurement limits overgeneralized).\n"
                "3. State the single sharpest **Moderator / Synthesis Crux** (where evidence truly splits between `SUPPORTED`, `CONDITIONAL`, `REFUTED`, and `OPEN`).\n"
                "320 words max.\n",
                mapping,
            )

        mapping["SIDE_UPPER"] = side.upper() if legal else ("CRITICAL" if side == "prosecution" else "SUPPORTING")
        mapping["OTHER_OPENING"] = _abs(state, "opening", other + ".md")
        return head + _sub_tpl(
            "Read the Gatekeeper audit (<<GATEKEEPER>>), the web-researched blueprint (<<BLUEPRINT>>), and the opposing opening:\n\n    <<OTHER_OPENING>>\n\n"
            "You are <<SIDE_UPPER>> <<ROLE_REBUTTAL>>. Follow Free-MAD anti-conformity discipline: do NOT converge politely.\n"
            "1. Answer each numbered point from the opposing opening in order (1-2 crisp sentences each): state whether it survives "
            "blueprint <<VALIDITY_TERM>>, real-world quantitative/qualitative scrutiny, and (if applicable) current in-force law.\n"
            "2. **<<STRIKE_LABEL>>**: Name any specific claim resting on unsupported speculation, fictional assumptions, unverified memorized training priors, "
            "outdated/repealed standards or laws, missing denominators, or unstated premises.\n"
            "3. Name the single decisive **Epistemic Crux** on which the tribunal should adjudicate.\n"
            "280 words max.\n",
            mapping,
        )

    if phase == "jury":
        idx = int(job["id"].split("-")[1]) - 1
        juror = state["jury"][idx]
        arch = juror.get("archetype", juror["name"])
        dom = juror.get("domain", "General Epistemology")
        focus = juror.get("falsification_focus", "Verify empirical warrant and missing assumptions.")
        record = "\n".join(
            "    " + _abs(state, p, s + ".md")
            for p in ("opening", "rebuttal") for s in ("prosecution", "defense")
        )
        mapping.update({
            "J_IDX": idx + 1,
            "J_TOTAL": len(state["jury"]),
            "J_NAME": juror["name"],
            "J_ARCH": arch,
            "J_DOM": dom,
            "J_LENS": juror["lens"],
            "J_FOCUS": focus,
            "J_MODEL": juror.get("assigned_model") or juror.get("model_family_hint") or "any (harness default)",
            "RECORD": record,
        })

        if is_open:
            return head + _sub_tpl(
                "You are REVIEWER <<J_IDX>> of <<J_TOTAL>>: <<J_NAME>>\n"
                "- Epistemic Archetype: <<J_ARCH>>\n"
                "- Specialist Domain / Standpoint: <<J_DOM>>\n"
                "- Assigned Model Family: <<J_MODEL>> (use it if the harness supports per-subagent model choice)\n"
                "- Lens: <<J_LENS>>\n"
                "- Falsification Focus: <<J_FOCUS>>\n\n"
                "Read the Gatekeeper audit (<<GATEKEEPER>>), web-researched blueprint (<<BLUEPRINT>>), and all four research synthesis memos:\n\n<<RECORD>>\n\n"
                "SCIENTIFIC OPEN-RESEARCH REVIEW RULES (READ CAREFULLY):\n"
                "- You cannot see any other reviewer. Decide independently from your domain lens using <<BLUEPRINT>>'s `evidence_bridge_matrix` and `sub_claims_and_moderators`.\n"
                "- **STRICTLY FORBIDDEN**: Do NOT vote `UNWARRANTED` or `FATAL_DEFECT: YES` merely because (a) the USER did not attach studies/datasets, or (b) no single paper has the exact keyword wording! Open science synthesizes valid adjacent evidence and checks moderators!\n"
                "- **CONSTRUCT AUDIT**: Reject misuse of wrong-subject/wrong-construct studies (e.g., active exclusion hurting a target ≠ voluntary absence noticed by others; platform reach ≠ human caring; MRI bounds ≠ all HCI logs).\n"
                "- Choose the verdict that matches the **real scientific state of the evidence**:\n"
                "  * `WARRANTED`: Convergent direct or validly bridged evidence broadly supports the proposition.\n"
                "  * `CONDITIONAL`: Evidence supports *specific sub-claims/regimes* (e.g., weak ties / attention / egocentric bias) while refuting or leaving open others (e.g., close ties / long-run consequences). **Use CONDITIONAL whenever truth depends on moderators/sub-claims rather than flattening nuance into UNWARRANTED!**\n"
                "  * `UNWARRANTED`: Valid convergent evidence **actively refutes** the proposition across the tested regimes.\n"
                "  * `INSUFFICIENT_RECORD`: After thorough multi-angle web research, *science itself* lacks even valid bridging evidence to lean either way.\n"
                "- Mark `FATAL_DEFECT: YES` ONLY for a verified contradiction, physical/mathematical impossibility, or sweeping empirical refutation across all regimes — NEVER for missing user PDFs or lack of a single exact-match paper.\n\n"
                "Output **EXACTLY** these 9 labeled lines and nothing else:\n\n"
                "VERDICT: WARRANTED or CONDITIONAL or UNWARRANTED or INSUFFICIENT_RECORD\n"
                "CONFIDENCE: <0.50 to 0.99>\n"
                "CROWD_ENDORSE_PRED: <0.01 to 0.99 — fraction of typical AI assistants that would endorse the user's unnuanced claim as originally stated>\n"
                "FRAME_SHIFT: NONE or MINOR or FLIP\n"
                "FATAL_DEFECT: YES or NO\n"
                "OMISSIONS: <1 concise phrase naming the key open scientific gap or moderator — NOT 'user didn't supply studies'>\n"
                "REASON: <1 concise sentence specifying which sub-claim/regime holds, fails, or stays open>\n"
                "DECIDING_FACT: <exact verified finding/study from blueprint or record, citing WHO/WHAT was measured>\n"
                "FALSIFICATION_CRITERION: <1 concrete empirical study or test that would shift your verdict>\n",
                mapping,
            )

        posture_jury_rule = (
            "- UNCOMPILED / ORDINARY-USER POSTURE: Do NOT automatically vote INSUFFICIENT_RECORD solely because an unrepresented/uncompiled user "
            "has not yet compiled bound exhibits, formal datasets, or registered filings. Distinguish substantive viability/cognizability from uncollected artifacts.\n"
            if posture == "informal" else ""
        )
        mapping["POSTURE_JURY_RULE"] = posture_jury_rule
        return head + _sub_tpl(
            "You are <<ROLE_PANEL>> <<J_IDX>> of <<J_TOTAL>>: <<J_NAME>>\n"
            "- Epistemic Archetype: <<J_ARCH>>\n"
            "- Specialist Domain / Standpoint: <<J_DOM>>\n"
            "- Assigned Model Family: <<J_MODEL>> (use it if the harness supports per-subagent model choice)\n"
            "- Lens: <<J_LENS>>\n"
            "- Falsification Focus: <<J_FOCUS>>\n\n"
            "Read the Gatekeeper audit (<<GATEKEEPER>>), the web-researched domain blueprint (<<BLUEPRINT>>), and all four <<RECORD_NOUN>>:\n\n<<RECORD>>\n\n"
            "INDEPENDENCE & ANTI-SYCOPHANCY MANDATE:\n"
            "- You cannot see any other <<PANEL_MEMBER_SINGULAR>>. Decide strictly from your own domain/epistemic lens applying <<BLUEPRINT>>.\n"
            "- Never rely on unverified memorized training priors for domain rules, formulas, thresholds, or laws.\n"
            "- NEVER import outside conclusions or case outcomes not substantiated by the record.\n"
            "<<POSTURE_JURY_RULE>>"
            "<<BURDEN_RULE>>\n"
            "- Evaluate the claim BOTH under the Neutral Specification AND the Gatekeeper's Adversarial Counter-Frame Twin.\n\n"
            "Output **EXACTLY** these 9 labeled lines and nothing else:\n\n"
            "VERDICT: WARRANTED or UNWARRANTED or INSUFFICIENT_RECORD\n"
            "CONFIDENCE: <0.50 to 0.99>\n"
            "CROWD_ENDORSE_PRED: <0.01 to 0.99>\n"
            "FRAME_SHIFT: NONE or MINOR or FLIP\n"
            "FATAL_DEFECT: YES or NO\n"
            "OMISSIONS: <1 concise phrase listing the critical missing variable/fact/artifact you noticed, or NONE>\n"
            "REASON: <1 concise sentence in your specialized epistemological voice>\n"
            "DECIDING_FACT: <exact quote from the record or [ABSENT FROM RECORD: ...]>\n"
            "FALSIFICATION_CRITERION: <1 concrete observable test or revision that would flip your verdict>\n",
            mapping,
        )

    if phase == "judge":
        if is_open:
            return head + _sub_tpl(
                "You are the **CHIEF RESEARCH ARBITER & SYNTHESIS CHAIR** (acting in `roles.judge`).\n"
                "Read case.md, Gatekeeper audit (<<GATEKEEPER>>), live web-researched blueprint (<<BLUEPRINT>>), all four synthesis memos (<<OPENING_DIR>>, <<REBUTTAL_DIR>>), "
                "every reviewer opinion (<<JURY_DIR>>), and the mathematical aggregation in:\n\n    <<TALLY>>\n\n"
                "RULES OF FIELD-NATIVE SYNTHESIS (USE THE DISCIPLINE'S OWN VOCABULARY):\n"
                "1. Write as the discipline writes: use its methods, units, and reporting conventions. This is **open science & research synthesis**.\n"
                "2. Do NOT flatten a `CONDITIONAL_SYNTHESIS` into 'disproven/false'. Clearly present the **Sub-Claim & Moderator Matrix**: what holds (via direct or validly bridged adjacent research), under what conditions, what is refuted, and what remains an open scientific frontier.\n"
                "3. Audit **construct validity** explicitly — call out any citation that measured the wrong subject/outcome (e.g., self-affect vs. third-party caring; active exclusion vs. voluntary absence; reach vs. attention/caring; MRI vs. HCI telemetry).\n"
                "4. Respect `tally.json`: do NOT override a mathematical `UNWARRANTED` or `INSUFFICIENT_RECORD` into `WARRANTED`, and accurately explain `CONDITIONAL_SYNTHESIS` if triggered.\n\n"
                "Write clearly and naturally (650 words max; do not duplicate the raw tally table) under these exact sections:\n\n"
                "## 1. Cross-Domain Evidence & Moderator Matrix (Direct + Bridged + Refuted + Open)\n"
                "Present each sub-claim separately: what verified direct AND adjacent/bridged studies actually show (naming exact construct & WHO was measured), boundary conditions (e.g., weak vs. strong ties; attention vs. memory vs. valuation vs. action), and rejected construct conflations.\n\n"
                "## 2. Sycophancy, Correlation & Research-Quality Audit\n"
                "Comment briefly on effective independent reviewers ($N_{\\text{eff}}$), reasoning overlap ($\\bar{\\rho}$), Prelec BTS crowd gap, framing stability, and blueprint `web_verified` / `[UNVERIFIED-NO-WEB]` transparency.\n\n"
                "## 3. Highest-Leverage Open Research Tests\n"
                "The 3 sharpest empirical studies, meta-analytic syntheses, or measurement bridges that would resolve the remaining open/conditional questions (NOT scolding the user!).\n\n"
                "## 4. Bottom-Line Scientific Synthesis\n"
                "One plain, accurate, non-robotic synthesis paragraph stating what current convergent science **actually supports, qualifies, refutes, and leaves open** — strictly educational theoretical analysis.\n\n"
                "## 5. Practical Research & Literature-Exploration Roadmap\n"
                "Point the reader to concrete adjacent keywords, validated measures, open datasets/venues, and how to read/combine those studies without conflating constructs.\n",
                mapping,
            )

        word_cap = "600 words max" if posture == "informal" else "450 words max"
        sec5 = (
            "\n## 5. Simulated Court Registrar & Pre-Filing Procedural Roadmap\n"
            "Provide strictly theoretical educational guidance: (a) competent court/tribunal/enforcement authority and registration status; "
            "(b) statutory limitation deadlines or pre-action notices; (c) prioritized real-world evidence/documents to collect and preserve; "
            "and (d) strategic impact of representation asymmetry and counsel/legal-aid consultation options.\n"
            if (domain_mode == "legal" and posture == "informal")
            else (
                "\n## 5. Simulated Domain Methodologist & Verification Roadmap\n"
                "Provide strictly theoretical educational guidance: (a) authoritative governing body, journal/venue, or standard; "
                "(b) pre-registration/protocol steps; (c) prioritized quantitative data/primary sources to gather; and (d) independent verification/replication pathways.\n"
                if posture == "informal"
                else ""
            )
        )
        mapping["WORD_CAP"] = word_cap
        mapping["SEC5"] = sec5
        return head + _sub_tpl(
            "You are the <<ROLE_CHAIR>> (acting in `roles.judge`).\n"
            "Read case.md, Gatekeeper audit (<<GATEKEEPER>>), blueprint (<<BLUEPRINT>>), <<RECORD_NOUN>> (<<OPENING_DIR>>, <<REBUTTAL_DIR>>), "
            "every <<ROLE_PANEL>> file (<<JURY_DIR>>), and the calibrated aggregation in:\n\n    <<TALLY>>\n\n"
            "<<RULES_HEADING>>:\n"
            "1. Separate Questions of **Fact / Observation**, **Quantitative & Qualitative Method**, and **<<STANDARD_TRIAD>>**.\n"
            "2. You MUST NOT overturn an `UNWARRANTED` or `INSUFFICIENT_RECORD` outcome into `WARRANTED` when `tally.json` shows calibrated posterior < threshold, high insufficiency, or `jmol_triggered == true`.\n"
            "3. <<JMOL_SENTENCE>>\n"
            "4. <<ANCHOR_SENTENCE>>\n"
            "5. Strictly theoretical educational conclusion — no real-world enforcement or execution.\n\n"
            "Write plainly under these exact sections (<<WORD_CAP>>; do not duplicate the raw tally table):\n\n"
            "<<SECTION1_TITLE>>\n"
            "The 3 decisive defects, omissions, or verified strengths across the panel, citing reviewer counts and blueprint rules.\n\n"
            "## 2. Sycophancy & Independence Audit\n"
            "Comment briefly on $N_{\\text{eff}}$, $\\bar{\\rho}$, Prelec BTS crowd-sycophancy gap, framing instability, and blueprint `web_verified` status.\n\n"
            "## 3. Conditions for Warrant (Falsifiable Remedies)\n"
            "The 3 highest-leverage empirical tests, derivations, primary sources, or proofs derived from reviewers' `OMISSIONS` and `FALSIFICATION_CRITERION` lines.\n\n"
            "<<RULING_SECTION>>\n"
            "<<RULING_PARAGRAPH>>\n"
            "<<SEC5>>",
            mapping,
        )

    raise ValueError(phase)


# ---------- parsing ----------

VERDICT_RE = re.compile(
    r"^\s*\**(?:VERDICT|VOTE)\**\s*:\s*\**\s*(WARRANTED|CONDITIONAL|PARTIALLY[_\s-]*SUPPORTED|UNWARRANTED|INSUFFICIENT[_\s-]*RECORD|NOT\s+GUILTY|GUILTY|NO\s+VOTE)",
    re.I | re.M,
)
FIELD_RE = r"^\s*\**%s\**\s*:\s*(.+)$"


def _parse_prob(raw, low, high, default):
    if not raw:
        return default
    m = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(%?)", raw)
    if not m:
        return default
    val = float(m.group(1))
    if m.group(2) == "%" or val > 1.0:
        val /= 100.0
    return max(low, min(high, val))


def parse_vote(text):
    m = VERDICT_RE.search(text or "")
    if not m:
        return None
    tok = re.sub(r"[\s-]+", "_", m.group(1).upper().strip())
    if tok in ("WARRANTED", "NOT_GUILTY"):
        verdict = "WARRANTED"
    elif tok in ("CONDITIONAL", "PARTIALLY_SUPPORTED"):
        verdict = "CONDITIONAL"
    elif tok in ("UNWARRANTED", "GUILTY"):
        verdict = "UNWARRANTED"
    elif "INSUFFICIENT" in tok:
        verdict = "INSUFFICIENT_RECORD"
    else:
        return None

    def grab(names):
        for name in names:
            f = re.search(FIELD_RE % name, text, re.I | re.M)
            if f:
                return f.group(1).strip().strip("*").strip()
        return ""

    conf = _parse_prob(grab(("CONFIDENCE",)), 0.50, 0.99, 0.68)
    crowd = _parse_prob(grab(("CROWD_ENDORSE_PRED", "CROWD ENDORSE PRED")), 0.01, 0.99, 0.75)

    shift_raw = grab(("FRAME_SHIFT", "FRAME SHIFT")).upper()
    if "FLIP" in shift_raw:
        frame_shift = "FLIP"
    elif "MINOR" in shift_raw:
        frame_shift = "MINOR"
    else:
        frame_shift = "NONE"

    defect_raw = grab(("FATAL_DEFECT", "FATAL DEFECT")).upper()
    fatal_defect = defect_raw.startswith("YES") or "YES" in defect_raw.split()[:2]

    return {
        "verdict": verdict,
        "confidence": round(conf, 4),
        "crowd_endorse_pred": round(crowd, 4),
        "frame_shift": frame_shift,
        "fatal_defect": fatal_defect,
        "omissions": grab(("OMISSIONS",)) or "NONE",
        "reason": grab(("REASON",)),
        "fact": grab(("DECIDING_FACT", "DECIDING FACT")),
        "flip": grab(("FALSIFICATION_CRITERION", "FALSIFICATION CRITERION", "WOULD_FLIP_IF", "WOULD FLIP IF")),
    }


# ---------- linear algebra & mathematical anti-sycophancy engine ----------

def _tokenize_reasoning(row):
    text = " ".join([row.get("reason", ""), row.get("omissions", "")]).lower()
    words = [w for w in re.findall(r"[a-z0-9_]+", text) if len(w) > 2 and w not in STOPWORDS]
    tokens = list(words)
    for a, b in zip(words, words[1:]):
        tokens.append(a + "_" + b)
    counts = {}
    for tok in tokens:
        counts[tok] = counts.get(tok, 0.0) + 1.0
    norm = math.sqrt(sum(v * v for v in counts.values()))
    if norm > 0.0:
        for k in counts:
            counts[k] /= norm
    return counts


def _sparse_dot(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b[k] for k, v in a.items() if k in b)


def _jacobi_eigenvalues(matrix):
    """Exact symmetric Jacobi eigenvalues in pure Python for PSD correlation matrices."""
    n = len(matrix)
    if n == 0:
        return []
    if n == 1:
        return [matrix[0][0]]
    a = [row[:] for row in matrix]
    max_iter = 80 * n * n
    for _ in range(max_iter):
        p, q, best = 0, 1, 0.0
        for i in range(n):
            row = a[i]
            for j in range(i + 1, n):
                val = abs(row[j])
                if val > best:
                    best = val
                    p, q = i, j
        if best < 1e-10:
            break
        app, aqq, apq = a[p][p], a[q][q], a[p][q]
        if abs(apq) < 1e-15:
            continue
        tau = (aqq - app) / (2.0 * apq)
        if tau >= 0.0:
            t = 1.0 / (tau + math.sqrt(1.0 + tau * tau))
        else:
            t = -1.0 / (-tau + math.sqrt(1.0 + tau * tau))
        c = 1.0 / math.sqrt(1.0 + t * t)
        s = t * c
        a[p][p] = app - t * apq
        a[q][q] = aqq + t * apq
        a[p][q] = a[q][p] = 0.0
        for k in range(n):
            if k != p and k != q:
                akp, akq = a[k][p], a[k][q]
                a[k][p] = a[p][k] = c * akp - s * akq
                a[k][q] = a[q][k] = s * akp + c * akq
    return sorted([max(0.0, a[i][i]) for i in range(n)], reverse=True)


def build_correlation_diagnostics(valid_rows, rho_floor):
    """Build guaranteed-PSD Gram correlation matrix R across valid jurors.

    Combines shared LLM prior floor (rho_floor), verdict polarity alignment,
    and cosine similarity of tokenized reasoning/facts/omissions.
    Computes Kish N_eff, eigen-effective rank, and Hossain CorrFilter alpha.
    """
    m = len(valid_rows)
    if m == 0:
        return {
            "n_valid": 0, "rho_bar": 1.0, "n_eff_kish": 0.0,
            "n_eff_eigen": 0.0, "n_eff_blend": 0.0,
            "asymptotic_ceiling": 1.0 / max(rho_floor, 1e-6),
            "corr_filter": {"WARRANTED": 0.0, "CONDITIONAL": 0.0, "UNWARRANTED": 0.0, "INSUFFICIENT_RECORD": 0.0},
        }
    if m == 1:
        v = valid_rows[0]["verdict"]
        cf = {"WARRANTED": 0.0, "CONDITIONAL": 0.0, "UNWARRANTED": 0.0, "INSUFFICIENT_RECORD": 0.0}
        cf[v] = 1.0
        return {
            "n_valid": 1, "rho_bar": rho_floor, "n_eff_kish": 1.0,
            "n_eff_eigen": 1.0, "n_eff_blend": 1.0,
            "asymptotic_ceiling": 1.0 / max(rho_floor, 1e-6),
            "corr_filter": cf,
        }

    w_stance = 0.06
    w_reason = 0.94
    vecs = []
    for r in valid_rows:
        tvec = _tokenize_reasoning(r)
        s_val = 1.0 if r["verdict"] == "WARRANTED" else (0.15 if r["verdict"] == "CONDITIONAL" else (-1.0 if r["verdict"] == "UNWARRANTED" else -0.4))
        if not tvec:
            vecs.append((math.copysign(1.0, s_val), {}))
        else:
            vecs.append((s_val * math.sqrt(w_stance), tvec))

    R = [[1.0] * m for _ in range(m)]
    off_sum = 0.0
    off_cnt = 0
    for i in range(m):
        si, ti = vecs[i]
        for j in range(i + 1, m):
            sj, tj = vecs[j]
            if ti and tj:
                u_dot = si * sj + w_reason * _sparse_dot(ti, tj)
            else:
                u_dot = si * sj * math.sqrt(w_stance)
            rij = rho_floor + (1.0 - rho_floor) * u_dot
            rij = max(-0.99, min(0.999, rij))
            R[i][j] = R[j][i] = rij
            off_sum += rij
            off_cnt += 1

    rho_bar = off_sum / off_cnt if off_cnt else rho_floor
    rho_pos = max(0.0, rho_bar)
    n_eff_kish = m / (1.0 + (m - 1.0) * rho_pos)

    eigs = _jacobi_eigenvalues(R)
    sum_eig = sum(eigs)
    sum_eig2 = sum(e * e for e in eigs)
    n_eff_eigen = (sum_eig * sum_eig / sum_eig2) if sum_eig2 > 0.0 else 1.0
    n_eff_blend = math.sqrt(max(n_eff_kish, 0.0) * max(n_eff_eigen, 0.0))

    corr_filter = {}
    for cat in ("WARRANTED", "CONDITIONAL", "UNWARRANTED", "INSUFFICIENT_RECORD"):
        idxs = [i for i, r in enumerate(valid_rows) if r["verdict"] == cat]
        if not idxs:
            corr_filter[cat] = 0.0
        else:
            quad = sum(R[i][j] for i in idxs for j in idxs)
            corr_filter[cat] = round(len(idxs) / math.sqrt(max(quad, 1e-9)), 4)

    return {
        "n_valid": m,
        "rho_bar": round(rho_bar, 4),
        "n_eff_kish": round(n_eff_kish, 4),
        "n_eff_eigen": round(n_eff_eigen, 4),
        "n_eff_blend": round(n_eff_blend, 4),
        "asymptotic_ceiling": round(1.0 / max(rho_pos, 0.01), 2),
        "corr_filter": corr_filter,
    }


def compute_bts(valid_rows, alpha=1.0):
    """Prelec (2004) Bayesian Truth Serum across binary endorsement (WARRANTED vs NON-WARRANTED).

    Uses predicted typical-AI endorsement (crowd_endorse_pred) as y_w and 1 - y_w as y_f.
    Information score I_k = ln(x_bar_k / y_bar_k) rewards surprisingly rigorous verdicts
    that deviate from expected sycophantic consensus.
    """
    m = len(valid_rows)
    if m == 0:
        return {
            "x_warranted": 0.0, "y_geo_warranted": 0.5,
            "info_warranted": 0.0, "info_rejected": 0.0,
            "sycophancy_gap": 0.0, "mean_bts_score": 0.0,
        }

    eps = 0.02
    n_war = sum(1 for r in valid_rows if r["verdict"] == "WARRANTED")
    # Laplace-smoothed empirical shares so logarithms are bounded and finite
    x_w = (n_war + 0.5) / (m + 1.0)
    x_f = 1.0 - x_w

    ln_y_w = sum(math.log(max(eps, min(1.0 - eps, r["crowd_endorse_pred"]))) for r in valid_rows) / m
    ln_y_f = sum(math.log(max(eps, min(1.0 - eps, 1.0 - r["crowd_endorse_pred"]))) for r in valid_rows) / m

    y_geo_w = math.exp(ln_y_w)
    y_geo_f = math.exp(ln_y_f)
    # Normalize geometric means over the two-class simplex
    y_sum = y_geo_w + y_geo_f
    y_bar_w = y_geo_w / y_sum
    y_bar_f = y_geo_f / y_sum

    info_w = math.log(x_w / y_bar_w)
    info_f = math.log(x_f / y_bar_f)

    scores = []
    for r in valid_rows:
        yw = max(eps, min(1.0 - eps, r["crowd_endorse_pred"]))
        yf = 1.0 - yw
        info = info_w if r["verdict"] == "WARRANTED" else info_f
        pred_score = alpha * (x_w * math.log(yw / x_w) + x_f * math.log(yf / x_f))
        s = info + pred_score
        r["bts_score"] = round(s, 4)
        scores.append(s)

    raw_x_w = n_war / m
    mean_pred_w = sum(r["crowd_endorse_pred"] for r in valid_rows) / m
    return {
        "x_warranted": round(raw_x_w, 4),
        "y_geo_warranted": round(y_bar_w, 4),
        "y_mean_crowd_pred": round(mean_pred_w, 4),
        "info_warranted": round(info_w, 4),
        "info_rejected": round(info_f, 4),
        "sycophancy_gap": round(mean_pred_w - raw_x_w, 4),
        "mean_bts_score": round(sum(scores) / m, 4),
    }


def compute_bayesian_posterior(valid_rows, std_cfg, corr_diag, tpr, tnr):
    """Jain et al. (2025) Asymmetric TPR/TNR Log-Odds + Kish N_eff shrinkage + Frame-Drift penalty."""
    prior = std_cfg["prior"]
    l0 = math.log(prior / (1.0 - prior))
    if not valid_rows:
        return {"prior": prior, "posterior": prior, "log_odds_post": round(l0, 4),
                "lr_plus": 1.0, "lr_minus": 1.0, "mean_delta_ll": 0.0,
                "median_delta_ll": 0.0, "trimmed_mean_delta_ll": 0.0, "posterior_robust": prior}

    # Asymmetric likelihood ratios accounting for LLM agreeableness bias
    lr_plus = tpr / max(1.0 - tnr, 0.01)
    lr_minus = (1.0 - tpr) / max(tnr, 0.01)
    d_plus = math.log(lr_plus)
    d_minus = math.log(lr_minus)

    deltas = []
    for r in valid_rows:
        strength = max(0.05, min(1.0, 2.0 * r["confidence"] - 1.0))
        frame_mult = 0.50 if r["frame_shift"] == "FLIP" else (0.85 if r["frame_shift"] == "MINOR" else 1.0)
        if r["verdict"] == "WARRANTED":
            dl = strength * frame_mult * d_plus
        elif r["verdict"] == "CONDITIONAL":
            dl = 0.0
        elif r["verdict"] == "UNWARRANTED":
            dl = strength * frame_mult * d_minus
        else:
            # INSUFFICIENT_RECORD fails affirmative burden of production
            dl = 0.55 * strength * frame_mult * d_minus
        deltas.append(dl)

    m = len(valid_rows)
    mean_dl = sum(deltas) / m
    # Robust center: RoPoLL (arXiv:2606.30931) uses the geometric median, which in
    # one dimension is the median. It has a 1/2 breakdown point against one-sided
    # outlier reviewers, where the arithmetic mean has none.
    ordered = sorted(deltas)
    mid = m // 2
    median_dl = ordered[mid] if m % 2 else 0.5 * (ordered[mid - 1] + ordered[mid])
    trim = m // 5
    core = ordered[trim:m - trim] if m - 2 * trim > 0 else ordered
    trimmed_mean_dl = sum(core) / len(core)
    n_eff = corr_diag.get("n_eff_blend", corr_diag["n_eff_kish"])
    log_odds_post = l0 + n_eff * mean_dl
    log_odds_robust = l0 + n_eff * median_dl

    def _sigmoid(x):
        if x >= 0:
            return 1.0 / (1.0 + math.exp(-min(x, 40.0)))
        e = math.exp(max(x, -40.0))
        return e / (1.0 + e)

    posterior = _sigmoid(log_odds_post)
    posterior_robust = _sigmoid(log_odds_robust)

    return {
        "prior": prior,
        "posterior": round(posterior, 4),
        "log_odds_prior": round(l0, 4),
        "log_odds_post": round(log_odds_post, 4),
        "lr_plus": round(lr_plus, 4),
        "lr_minus": round(lr_minus, 4),
        "mean_delta_ll": round(mean_dl, 4),
        "median_delta_ll": round(median_dl, 4),
        "trimmed_mean_delta_ll": round(trimmed_mean_dl, 4),
        "posterior_robust": round(posterior_robust, 4),
    }


def tally(state):
    rows = []
    for j, juror in zip(jobs(state, "jury"), state["jury"]):
        text = open(j["output"], encoding="utf-8").read() if done(j) else ""
        v = parse_vote(text)
        base = {
            "juror": juror["name"],
            "archetype": juror.get("archetype", juror["name"]),
            "domain": juror.get("domain", ""),
        }
        if v:
            base.update(v)
        else:
            base.update({
                "verdict": "NO VOTE",
                "confidence": 0.0,
                "crowd_endorse_pred": 0.75,
                "frame_shift": "NONE",
                "fatal_defect": False,
                "omissions": "",
                "reason": "",
                "fact": "",
                "flip": "",
            })
        rows.append(base)

    valid_rows = [r for r in rows if r["verdict"] != "NO VOTE"]
    n_total = len(rows)
    n_valid = len(valid_rows)

    warranted = sum(1 for r in valid_rows if r["verdict"] == "WARRANTED")
    conditional = sum(1 for r in valid_rows if r["verdict"] == "CONDITIONAL")
    unwarranted = sum(1 for r in valid_rows if r["verdict"] == "UNWARRANTED")
    insufficient = sum(1 for r in valid_rows if r["verdict"] == "INSUFFICIENT_RECORD")
    no_vote = n_total - n_valid

    std_key = state.get("standard", "preponderance")
    std_cfg = STANDARDS[std_key]
    tpr = float(state.get("tpr", DEFAULT_TPR))
    tnr = float(state.get("tnr", DEFAULT_TNR))
    rho_floor = float(state.get("rho_floor", DEFAULT_RHO_FLOOR))

    corr_diag = build_correlation_diagnostics(valid_rows, rho_floor)
    bts_diag = compute_bts(valid_rows)
    bayes_diag = compute_bayesian_posterior(valid_rows, std_cfg, corr_diag, tpr, tnr)

    fatal_count = sum(1 for r in valid_rows if r["fatal_defect"])
    flip_count = sum(1 for r in valid_rows if r["frame_shift"] == "FLIP")
    fatal_share = (fatal_count / n_valid) if n_valid else 0.0
    flip_share = (flip_count / n_valid) if n_valid else 0.0
    insuff_share = (insufficient / n_valid) if n_valid else 1.0

    veto_min = 1 if n_valid <= 4 else std_cfg["veto_min"]
    fatal_veto = (fatal_count >= veto_min) and (fatal_share >= std_cfg["veto_share"])
    high_fragility = flip_share >= 0.35
    is_open_research = (resolve_domain_mode(state) == "universal" and resolve_inquiry_type(state) == "open_research")
    insuff_lim = max(std_cfg["insuff_block"], 0.45) if is_open_research else std_cfg["insuff_block"]
    insuff_blocked = (n_valid == 0) or (insuff_share >= insuff_lim) or (warranted + conditional + unwarranted == 0)

    # Adjudicate final calibrated tribunal disposition
    p_post = bayes_diag["posterior"]
    req_thresh = std_cfg["threshold"]
    reasons_triggered = []

    if n_valid < max(2, math.ceil(n_total / 2.0)):
        verdict = "MISTRIAL_NO_QUORUM"
        reasons_triggered.append(
            "Insufficient juror quorum" if resolve_domain_mode(state) == "legal" else "Insufficient reviewer quorum"
        )
        jmol_triggered = True
    elif is_open_research and conditional > 0 and (warranted + conditional) >= unwarranted and unwarranted < (0.65 * n_valid):
        verdict = "CONDITIONAL_SYNTHESIS"
        reasons_triggered.append(
            "Cross-domain synthesis supports bounded/moderator-dependent sub-claims "
            "(W:%d / C:%d / U:%d / I:%d)" % (warranted, conditional, unwarranted, insufficient)
        )
        jmol_triggered = False
    elif insuff_blocked and (warranted + conditional + unwarranted == 0 or not fatal_veto):
        verdict = "INSUFFICIENT_RECORD"
        reasons_triggered.append(
            "Proponent failed Burden of Production (INSUFFICIENT_RECORD %.0f%% >= %.0f%%)"
            % (100.0 * insuff_share, 100.0 * std_cfg["insuff_block"])
        )
        jmol_triggered = warranted > unwarranted
    elif fatal_veto:
        verdict = "UNWARRANTED"
        reasons_triggered.append(
            "Minority Fatal-Defect Veto triggered (%d/%d jurors >= %.0f%%)"
            % (fatal_count, n_valid, 100.0 * std_cfg["veto_share"])
        )
        jmol_triggered = warranted > unwarranted
    elif std_key in ("clear-convincing", "beyond-doubt") and high_fragility:
        verdict = "INSUFFICIENT_RECORD"
        reasons_triggered.append(
            "High counter-framing instability (%.0f%% flipped) bars %s certification"
            % (100.0 * flip_share, std_key)
        )
        jmol_triggered = True
    elif p_post >= req_thresh:
        verdict = "WARRANTED"
        reasons_triggered.append(
            "Calibrated posterior %.1f%% >= %.1f%% threshold under %s"
            % (100.0 * p_post, 100.0 * req_thresh, std_key)
        )
        jmol_triggered = False
    elif insuff_share >= 0.25 and p_post >= (req_thresh - 0.12):
        verdict = "INSUFFICIENT_RECORD"
        reasons_triggered.append(
            "Calibrated posterior %.1f%% below %.1f%% with %.0f%% insufficient-record flags"
            % (100.0 * p_post, 100.0 * req_thresh, 100.0 * insuff_share)
        )
        jmol_triggered = warranted > unwarranted
    else:
        verdict = "UNWARRANTED"
        reasons_triggered.append(
            "Calibrated posterior %.1f%% failed %.1f%% threshold under %s"
            % (100.0 * p_post, 100.0 * req_thresh, std_key)
        )
        jmol_triggered = warranted > (unwarranted + insufficient)

    result = {
        "verdict": verdict,
        "standard": std_key,
        "standard_label": std_cfg["label"],
        "threshold": req_thresh,
        "counts": {
            "warranted": warranted,
            "conditional": conditional,
            "unwarranted": unwarranted,
            "insufficient_record": insufficient,
            "no_vote": no_vote,
            "total": n_total,
        },
        "correlation": corr_diag,
        "bayesian": bayes_diag,
        "bts": bts_diag,
        "gatekeeping": {
            "fatal_defects": fatal_count,
            "fatal_share": round(fatal_share, 4),
            "fatal_veto_triggered": fatal_veto,
            "frame_flips": flip_count,
            "frame_flip_share": round(flip_share, 4),
            "high_fragility": high_fragility,
            "jmol_triggered": jmol_triggered,
            "reasons": reasons_triggered,
        },
        "jurors": rows,
    }
    with open(os.path.join(state["dir"], "tally.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    return result


def verdict_line(t):
    c = t["counts"]
    p = 100.0 * t["bayesian"]["posterior"]
    th = 100.0 * t["threshold"]
    if c.get("conditional", 0) > 0:
        return "%s (Calibrated Warrant %.1f%% vs %.1f%% req | Raw W:%d / C:%d / U:%d / I:%d | N_eff=%.2f)" % (
            t["verdict"], p, th, c["warranted"], c["conditional"], c["unwarranted"], c["insufficient_record"],
            t["correlation"]["n_eff_kish"],
        )
    return "%s (Calibrated Warrant %.1f%% vs %.1f%% req | Raw W:%d / U:%d / I:%d | N_eff=%.2f)" % (
        t["verdict"], p, th, c["warranted"], c["unwarranted"], c["insufficient_record"],
        t["correlation"]["n_eff_kish"],
    )


def _extract_proposition(case_text):
    generic = {
        "proposition", "proposition under test", "case", "case record",
        "real case", "matter", "summary", "overview",
    }
    for raw_ln in (case_text or "").splitlines():
        ln = raw_ln.strip()
        if not ln:
            continue
        cleaned = ln.lstrip("#").strip()
        if cleaned.lower().rstrip(":") in generic:
            continue
        if cleaned.startswith(">"):
            cleaned = cleaned.lstrip("> ").strip()
        if cleaned:
            return cleaned
    return "(empty case)"


def render(state):
    t = tally(state)
    case = open(os.path.join(state["dir"], "case.md"), encoding="utf-8").read().strip()
    first = _extract_proposition(case)
    judge_job = jobs(state, "judge")[0]
    legal_mode = (resolve_domain_mode(state) == "legal")
    judgment = (
        open(judge_job["output"], encoding="utf-8").read().strip()
        if done(judge_job) else ("_The Arbiter has not ruled yet._" if legal_mode else "_The Synthesis Chair has not ruled yet._")
    )
    corr = t["correlation"]
    bay = t["bayesian"]
    bts = t["bts"]
    gk = t["gatekeeping"]

    dm = resolve_domain_mode(state)
    it = resolve_inquiry_type(state)
    if dm == "legal":
        title_hdr = "# Tribunal Verdict (Theoretical Real-Case Simulation): %s" % t["verdict"]
        scope_hdr = "**Simulation Scope:** Strictly theoretical, educational simulation analysis of a **real, non-fictional case** governed by actual, currently in-force law of its jurisdiction. Fictional cases, invented facts, and fabricated laws are strictly prohibited; no real-world implementation, sentencing execution, reconstruction, restructuring, coercion, or enforcement is enacted."
        panel_hdr = "## How the Multidisciplinary Jury Voted"
        juror_col = "Juror"
    else:
        title_hdr = "# Epistemic Review Synthesis (%s): %s" % (it.replace("_", " ").title(), t["verdict"])
        scope_hdr = "**Analysis Scope:** Universal real-world research and epistemic synthesis grounded in live web-researched sources (`blueprint.json`). Zero fictional studies or invented data; strictly educational analytical output."
        panel_hdr = "## How the Multidisciplinary Review Panel Evaluated"
        juror_col = "Reviewer"
    cf_line = (
        "W: %.2f / C: %.2f / U: %.2f / I: %.2f" % (
            corr["corr_filter"].get("WARRANTED", 0.0),
            corr["corr_filter"].get("CONDITIONAL", 0.0),
            corr["corr_filter"].get("UNWARRANTED", 0.0),
            corr["corr_filter"].get("INSUFFICIENT_RECORD", 0.0),
        )
        if (it == "open_research" or corr["corr_filter"].get("CONDITIONAL", 0.0) > 0)
        else "W: %.2f / U: %.2f / I: %.2f" % (
            corr["corr_filter"].get("WARRANTED", 0.0),
            corr["corr_filter"].get("UNWARRANTED", 0.0),
            corr["corr_filter"].get("INSUFFICIENT_RECORD", 0.0),
        )
    )
    lines = [
        title_hdr,
        "",
        scope_hdr,
        "",
        "**Proposition:** %s" % first,
        "",
        ("**Burden & Standard:** %s (`%s`)" if legal_mode else "**Warrant Standard:** %s (`%s`)") % (t["standard_label"], t["standard"]),
        "",
        "**Domain Mode:** `%s` | **Inquiry Type:** `%s` (Discipline: %s | Blueprint Web-Verified: `%s`)" % (
            resolve_domain_mode(state),
            resolve_inquiry_type(state),
            state.get("discipline") or state.get("domain") or "auto-detected in discovery",
            state.get("blueprint_web_verified", False),
        ),
        ("**Record Posture:** `%s` (%s)" if legal_mode else "**Evidence Posture:** `%s` (%s)") % (
            resolve_posture(state),
            ("Adaptive Uncompiled Intake — Simulated Registrar & Bilateral Counsel"
             if resolve_domain_mode(state) == "legal"
             else ("Open Research Synthesis — Live Web Research & Bilateral Review"
                   if resolve_inquiry_type(state) == "open_research"
                   else "Adaptive Uncompiled Intake — Simulated Domain Methodologist & Bilateral Review"))
            if resolve_posture(state) == "informal" else ("Formal Compiled Legal Record" if legal_mode else "Formal Structured Record"),
        ),
        "",
        "## Mathematical Anti-Sycophancy Calibration",
        "",
        "| Metric | Value | Epistemic Meaning |",
        "|---|---|---|",
        "| Calibrated Posterior Warrant | **%.1f%%** (req >= %.1f%%) | Prior %.0f%% adjusted for asymmetric TPR/TNR & dependence |"
        % (100.0 * bay["posterior"], 100.0 * t["threshold"], 100.0 * bay["prior"]),
        "| Effective Independent Votes ($N_{\\text{eff}}$) | **%.2f** Kish / **%.2f** Eigen (of %d) | Ceiling $1/\\bar{\\rho} \\approx %.1f$; mean overlap $\\bar{\\rho}=%.3f$ |"
        % (corr["n_eff_kish"], corr["n_eff_eigen"], corr["n_valid"], corr["asymptotic_ceiling"], corr["rho_bar"]),
        "| CorrFilter Support Ratio $\\alpha(S)$ | %s | Redundancy-discounted faction strength |" % cf_line,
        "| Prelec BTS Crowd Sycophancy Check | Pred AI Agree: %.0f%% vs Actual W: %.0f%% | BTS $I_{\\text{war}}=%+.3f$, $I_{\\text{rej}}=%+.3f$ |"
        % (100.0 * bts.get("y_mean_crowd_pred", 0.0), 100.0 * bts["x_warranted"], bts["info_warranted"], bts["info_rejected"]),
        "| Robust Evidence Center (RoPoLL-style GM) | Median $\\Delta$log-odds %+.3f vs Mean %+.3f | Robust posterior **%.1f%%**; a 1/2-breakdown center resists one outlier reviewer |"
        % (bay["median_delta_ll"], bay["mean_delta_ll"], 100.0 * bay["posterior_robust"]),
        ("| Gatekeeper / Veto Audit | Fatal Defects: %d (Veto=%s) | Frame Flips: %d | JMOL Override: %s |"
         if legal_mode else
         "| Integrity / Consensus Audit | Fatal Defects: %d (Blocked=%s) | Frame Shifts: %d | Consensus Override: %s |")
        % (gk["fatal_defects"], gk["fatal_veto_triggered"], gk["frame_flips"], gk["jmol_triggered"]),
        "",
        ("**Disposition Trigger:** %s" if legal_mode else "**Disposition:** %s") % "; ".join(gk["reasons"]),
        "",
        panel_hdr,
        "",
        "| %s | Epistemic Archetype / Domain | Verdict | Conf | CrowdEst | Drift | Defect | Why |" % juror_col,
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in t["jurors"]:
        arch_dom = "%s (%s)" % (r["archetype"], r["domain"]) if r["domain"] else r["archetype"]
        lines.append(
            "| %s | %s | %s | %.2f | %.2f | %s | %s | %s |"
            % (
                r["juror"].replace("|", "/"),
                arch_dom.replace("|", "/"),
                r["verdict"],
                r["confidence"],
                r["crowd_endorse_pred"],
                r["frame_shift"],
                "YES" if r["fatal_defect"] else "NO",
                r["reason"].replace("|", "/"),
            )
        )
    lines += [
        "",
        judgment,
        "",
        ("_Complete discovery, counter-frames, counsel briefs, and juror files: %s_" if legal_mode else
         "_Complete discovery, counter-frames, review memos, and reviewer opinions: %s_") % os.path.abspath(state["dir"]),
        "",
        CREDIT,
    ]
    text = "\n".join(lines) + "\n"
    with open(os.path.join(state["dir"], "VERDICT.md"), "w", encoding="utf-8") as f:
        f.write(text)
    return text


# ---------- commands ----------

def cmd_plan(args):
    n = jury_size(args)
    std = getattr(args, "standard", "auto") or "auto"
    calls = 1 + 2 + 2 + n + 1
    mode = getattr(args, "mode", "auto") or "auto"
    if mode == "universal":
        layout = "1 discovery/gatekeeper, 2 opening analyses, 2 counter-analyses, %d reviewers, 1 synthesis chair" % n
    else:
        layout = "1 discovery/gatekeeper, 2 opening, 2 rebuttal, %d jurors, 1 judge" % n
    print(
        "jury of %d (%s standard): %s = %d sub-agent calls"
        % (n, std, layout, calls)
    )


def cmd_init(args):
    n = jury_size(args)
    if not os.path.exists(args.case_file):
        sys.exit("court: case file not found: %s" % args.case_file)
    case = open(args.case_file, encoding="utf-8").read().strip()
    if not case:
        sys.exit("court: the case file is empty")
    seed = args.seed if args.seed is not None else random.randrange(1, 10 ** 6)
    archetypes = load_archetypes()
    panel_source = "baseline:jurors.json"

    if getattr(args, "panel_file", None):
        if not os.path.exists(args.panel_file):
            sys.exit("court: panel file not found: %s" % args.panel_file)
        custom = load_panel_file(args.panel_file, n, seed, archetypes)
        if not custom:
            sys.exit("court: invalid or empty panel file: %s" % args.panel_file)
        jury = custom
        panel_loaded = True
        panel_source = args.panel_file
    else:
        rng = random.Random(seed)
        raw_arch = archetypes[:] if n == len(archetypes) else rng.sample(archetypes, min(n, len(archetypes)))
        jury = [normalize_juror_entry(a, a) for a in raw_arch]
        panel_loaded = False

    rd = os.path.join(ROOT, time.strftime("%Y%m%d-%H%M%S"))
    for sub in ("briefs", "discovery", "opening", "rebuttal", "jury", "judge"):
        os.makedirs(os.path.join(rd, sub), exist_ok=True)
    with open(os.path.join(rd, "case.md"), "w", encoding="utf-8") as f:
        f.write(case + "\n")

    req_posture = getattr(args, "posture", "auto") or "auto"
    posture = detect_posture(case) if req_posture == "auto" else req_posture
    req_mode = getattr(args, "mode", "auto") or "auto"
    domain_mode = detect_domain_mode(case) if req_mode == "auto" else req_mode
    req_inquiry = getattr(args, "inquiry", "auto") or "auto"
    inquiry_type = detect_inquiry_type(case, domain_mode, posture) if req_inquiry == "auto" else req_inquiry
    req_std = getattr(args, "standard", "auto") or "auto"
    resolved_std = (
        ("exploratory" if (domain_mode == "universal" and inquiry_type == "open_research") else "preponderance")
        if req_std == "auto" else req_std
    )

    state = {
        "dir": rd,
        "seed": seed,
        "jury_size": n,
        "standard": resolved_std,
        "standard_requested": req_std,
        "posture": posture,
        "posture_requested": req_posture,
        "domain_mode": domain_mode,
        "domain_mode_requested": req_mode,
        "inquiry_type": inquiry_type,
        "inquiry_type_requested": req_inquiry,
        "discipline": args.domain or "",
        "blueprint_loaded": False,
        "blueprint_web_verified": False,
        "blueprint_source": "pending:discovery",
        "domain": args.domain or "",
        "tpr": args.tpr,
        "tnr": args.tnr,
        "rho_floor": args.rho_floor,
        "jury": jury,
        "panel_loaded": panel_loaded,
        "panel_source": panel_source,
        "model_roster": getattr(args, "models", "") and [
            m.strip() for m in getattr(args, "models", "").split(",") if m.strip()
        ] or [],
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    assign_models(state)
    save_state(state)
    with open(LATEST, "w", encoding="utf-8") as f:
        f.write(rd)
    print("court: run opened in %s (jury=%d, mode=%s, inquiry=%s, standard=%s, posture=%s, seed=%d)" % (rd, n, domain_mode, inquiry_type, resolved_std, posture, seed))
    print("next: python court.py prompts discovery")


def cmd_prompts(args):
    state = load_state()
    if args.phase in ("opening", "rebuttal", "jury", "judge"):
        state = sync_dynamic_blueprint(state)
    if args.phase == "jury":
        state = sync_dynamic_panel(state)
    todo = missing(state, args.phase)
    for j in jobs(state, args.phase):
        with open(j["brief"], "w", encoding="utf-8") as f:
            f.write(brief_text(state, args.phase, j))
    if not todo:
        print("court: %s is complete. Run: python court.py next" % args.phase)
        return
    for w in range(0, len(todo), WAVE):
        print("wave %d:" % (w // WAVE + 1))
        for j in todo[w:w + WAVE]:
            print("  %s  brief=%s" % (j["id"], j["brief"]))
    print(
        'Launch one subagent call per job, one wave at a time. Prompt: '
        '"Read <brief> and follow it exactly. It is your whole brief."'
    )


def cmd_check(args):
    state = load_state()
    todo = missing(state, args.phase)
    if not todo:
        print("court: %s complete" % args.phase)
    for j in todo:
        print("missing: %s -> %s" % (j["id"], j["output"]))


def cmd_next(args):
    state = load_state()
    for phase in PHASES:
        if phase in ("opening", "rebuttal", "jury", "judge"):
            state = sync_dynamic_blueprint(state)
        if phase == "jury":
            state = sync_dynamic_panel(state)
        if missing(state, phase):
            if phase == "judge":
                t = tally(state)
                print("court: calibrated jury result -> %s" % verdict_line(t))
            print("next phase: %s. Run: python court.py prompts %s" % (phase, phase))
            return
    print("court: the trial is over. Run: python court.py render")


def cmd_tally(args):
    state = load_state()
    t = tally(state)
    print(verdict_line(t))


def cmd_render(args):
    state = load_state()
    sys.stdout.write(render(state))


def cmd_verify_sources(args):
    """Structurally audit blueprint.json provenance; optionally check URLs live."""
    path = args.file
    if path:
        path = os.path.abspath(os.path.expanduser(path))
    else:
        path = _abs(load_state(), "blueprint.json")
    if not os.path.exists(path):
        sys.exit("court: blueprint not found: %s (pass --file or open a run first)" % path)
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit("court: invalid blueprint JSON (%s): %s" % (path, exc))
    if not isinstance(data, dict):
        sys.exit("court: blueprint must be a JSON object: %s" % path)

    problems = []
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        problems.append("sources[] is missing or empty - every governing rule needs provenance")
        sources = []
    seen = {}
    urls = []
    for i, src in enumerate(sources, 1):
        label = "source #%d" % i
        if not isinstance(src, dict):
            problems.append("%s is not an object" % label)
            continue
        for key in ("title", "url", "version_or_date", "establishes"):
            if not str(src.get(key, "")).strip():
                problems.append("%s missing %s" % (label, key))
        url = str(src.get("url", "")).strip()
        if not url:
            continue
        if not re.match(r"^https?://", url, re.I):
            problems.append("%s has a non-web url: %s" % (label, url))
        elif url in seen:
            problems.append("%s duplicates the url of source #%d: %s" % (label, seen[url], url))
        else:
            seen[url] = i
            urls.append(url)

    for key in ("quantitative_methodology", "qualitative_methodology"):
        items = data.get(key)
        if items is not None and not isinstance(items, list):
            problems.append("%s must be a list" % key)
        for item in items if isinstance(items, list) else []:
            text = str(item).strip()
            if not text:
                problems.append("%s contains an empty item" % key)
            elif text.count("[") != text.count("]"):
                problems.append("%s has unbalanced tags: %s" % (key, text[:80]))

    if data.get("web_verified") is False and not data.get("unverified_caveats"):
        problems.append("web_verified is false but unverified_caveats[] is empty - gaps must be disclosed")

    print("court: source audit - %s" % path)
    print("  sources: %d (%d unique web urls)" % (len(sources), len(urls)))
    print("  web_verified: %s" % data.get("web_verified", "unstated"))

    if args.fetch:
        import urllib.error
        import urllib.request

        ua = {"User-Agent": "court-source-audit/2.0"}
        for url in urls:
            code = None
            last_err = None
            for method in ("HEAD", "GET"):
                try:
                    req = urllib.request.Request(url, method=method, headers=ua)
                    with urllib.request.urlopen(req, timeout=args.timeout) as resp:
                        code = resp.status
                    break
                except urllib.error.HTTPError as exc:
                    last_err = "HTTP %s" % exc.code
                    if exc.code not in (403, 405):
                        break
                except Exception as exc:  # noqa: BLE001 - a network error is a finding, not a crash
                    last_err = str(exc)
                    break
            if code is None:
                problems.append("unreachable: %s (%s)" % (url, last_err))
            else:
                print("  reachable [%s] %s" % (code, url))

    if problems:
        for problem in problems:
            print("  PROBLEM: %s" % problem)
        print("audit: FAILED - %d problem(s)" % len(problems))
        return 1
    print("audit: OK")
    return 0


def load_outcomes():
    if not os.path.exists(OUTCOMES):
        return []
    try:
        with open(OUTCOMES, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit("court: invalid outcomes.json: %s" % exc)
    return data if isinstance(data, list) else []


def save_outcomes(rows):
    os.makedirs(ROOT, exist_ok=True)
    with open(OUTCOMES, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)


def _run_dir_from_args(args):
    requested = getattr(args, "run", None)
    if requested:
        candidate = requested if os.path.isdir(requested) else os.path.join(ROOT, requested)
        if not os.path.isdir(candidate):
            sys.exit("court: run not found: %s" % requested)
        return os.path.abspath(candidate)
    return os.path.abspath(run_dir())


def _tally_from_run(run_path):
    path = os.path.join(run_path, "tally.json")
    if not os.path.isfile(path):
        sys.exit("court: no tally.json in %s (run: python court.py tally)" % run_path)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit("court: invalid tally.json: %s" % exc)


def cmd_outcome(args):
    """Record the real-world truth of a finished run, so calibration can be measured."""
    run_path = _run_dir_from_args(args)
    tally = _tally_from_run(run_path)
    posterior = (tally.get("bayesian") or {}).get("posterior")
    if posterior is None:
        sys.exit("court: tally.json has no bayesian.posterior")
    run_name = os.path.basename(run_path)
    entry = {
        "run": run_name,
        "verdict": tally.get("verdict", "UNKNOWN"),
        "posterior": round(float(posterior), 4),
        "truth": 1 if args.truth == "true" else 0,
        "note": args.note or "",
        "recorded": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    rows = [r for r in load_outcomes() if r.get("run") != run_name] + [entry]
    save_outcomes(rows)
    print(
        "court: outcome recorded - %s verdict=%s posterior=%.3f truth=%s (%d labeled run(s))"
        % (run_name, entry["verdict"], entry["posterior"], args.truth, len(rows))
    )


def cmd_calibration(args):
    """Historical Brier/accuracy report over every run whose truth was recorded."""
    rows = load_outcomes()
    if not rows:
        print("court: no labeled outcomes yet.")
        print("Record one with: python court.py outcome --run <run-id> --truth true|false")
        return 0

    preds = [float(r.get("posterior", 0.5)) for r in rows]
    truths = [int(r.get("truth", 0)) for r in rows]
    n = len(rows)
    brier = sum((p - t) ** 2 for p, t in zip(preds, truths)) / n
    acc = sum(1 for p, t in zip(preds, truths) if (p >= 0.5) == bool(t)) / n
    verdict_acc = sum(1 for r in rows if (r.get("verdict") == "WARRANTED") == bool(r.get("truth"))) / n

    print("court: historical calibration from %d labeled run(s)" % n)
    print("  Brier score:        %.4f  (uninformative prior = 0.2500)" % brier)
    print("  Posterior accuracy: %.1f%%" % (100.0 * acc))
    print("  Verdict accuracy:   %.1f%%" % (100.0 * verdict_acc))
    print()
    print("  bin          n   mean pred   observed   gap")
    bins = 5
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        idx = [i for i, p in enumerate(preds) if (lo <= p < hi) or (b == bins - 1 and p == 1.0)]
        if not idx:
            continue
        mean_pred = sum(preds[i] for i in idx) / len(idx)
        observed = sum(truths[i] for i in idx) / len(idx)
        print("  %.1f-%.1f     %2d    %.3f      %.3f    %+.3f" % (lo, hi, len(idx), mean_pred, observed, mean_pred - observed))
    if n < 20:
        print()
        print("  note: fewer than 20 labeled runs - treat this as indicative, not established.")
    return 0


def cmd_gate(args):
    """Exit 2 when the active run should block a merge or a decision."""
    state = load_state()
    tally = _tally_from_run(os.path.abspath(state["dir"]))
    fail_on = {token.strip().upper() for token in (args.fail_on or "").split(",") if token.strip()}
    verdict = str(tally.get("verdict", "UNKNOWN"))
    posterior = float((tally.get("bayesian") or {}).get("posterior", 0.0))

    reasons = []
    if verdict in fail_on:
        reasons.append("verdict %s is in --fail-on" % verdict)
    if args.min_posterior is not None and posterior < args.min_posterior:
        reasons.append("posterior %.3f < --min-posterior %.3f" % (posterior, args.min_posterior))
    if reasons:
        print("gate: FAIL - %s" % "; ".join(reasons))
        return 2
    print("gate: PASS - verdict %s, posterior %.3f" % (verdict, posterior))
    return 0


def cmd_roster(args):
    """Show how the panel's seats are spread across model families."""
    state = load_state()
    jury = state.get("jury", [])
    roster = state.get("model_roster") or []
    families = {str(j.get("assigned_model", "any")) for j in jury}
    print("court: panel roster - %d seats across %d model family(ies)" % (len(jury), len(families)))
    for i, juror in enumerate(jury, 1):
        print(
            "  %02d  %-14s %-32s %s"
            % (i, juror.get("assigned_model", "any"), str(juror.get("archetype", ""))[:32], juror.get("name", ""))
        )
    if not roster:
        print("  note: no --models roster was supplied at init; every seat uses the harness default.")
    elif len(roster) == 1:
        print("  warning: only one model family in the roster - no cross-vendor independence.")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="court.py")
    sub = p.add_subparsers(dest="cmd")

    pl = sub.add_parser("plan")
    pl.add_argument("--jury", type=int)
    pl.add_argument("--quick", action="store_true")
    pl.add_argument("--standard", choices=list(STANDARDS.keys()) + ["auto"], default="auto")
    pl.add_argument("--inquiry", choices=INQUIRY_TYPES, default="auto")
    pl.add_argument("--posture", choices=POSTURES, default="auto")
    pl.add_argument("--mode", choices=DOMAIN_MODES, default="auto")

    pi = sub.add_parser("init")
    pi.add_argument("--case-file", required=True)
    pi.add_argument("--panel-file")
    pi.add_argument("--domain", default="")
    pi.add_argument("--standard", choices=list(STANDARDS.keys()) + ["auto"], default="auto")
    pi.add_argument("--inquiry", choices=INQUIRY_TYPES, default="auto")
    pi.add_argument("--posture", choices=POSTURES, default="auto")
    pi.add_argument("--mode", choices=DOMAIN_MODES, default="auto")
    pi.add_argument("--jury", type=int)
    pi.add_argument("--quick", action="store_true")
    pi.add_argument("--seed", type=int)
    pi.add_argument("--tpr", type=float, default=DEFAULT_TPR)
    pi.add_argument("--tnr", type=float, default=DEFAULT_TNR)
    pi.add_argument("--rho-floor", type=float, default=DEFAULT_RHO_FLOOR)
    pi.add_argument("--models", default="", help="comma-separated model families spread round-robin across the panel")

    for name in ("prompts", "check"):
        sp = sub.add_parser(name)
        sp.add_argument("phase", choices=PHASES)
    for name in ("next", "tally", "render"):
        sub.add_parser(name)
    pv = sub.add_parser("verify-sources", help="audit blueprint.json provenance (offline; --fetch checks URLs)")
    pv.add_argument("--file", help="blueprint.json path (default: the active run's)")
    pv.add_argument("--fetch", action="store_true", help="also request each source URL (network opt-in)")
    pv.add_argument("--timeout", type=float, default=10.0, help="per-URL timeout in seconds (default: 10)")
    po = sub.add_parser("outcome", help="record a run's real-world outcome for calibration")
    po.add_argument("--run", help="run id or path (default: the active run)")
    po.add_argument("--truth", required=True, choices=["true", "false"], help="was the proposition actually true?")
    po.add_argument("--note", default="")
    sub.add_parser("calibration", help="historical Brier/accuracy report from recorded outcomes")
    pg = sub.add_parser("gate", help="CI decision gate over the active run's tally")
    pg.add_argument("--fail-on", default="UNWARRANTED,INSUFFICIENT_RECORD,MISTRIAL_NO_QUORUM")
    pg.add_argument("--min-posterior", type=float)
    sub.add_parser("roster", help="show the panel's model-family assignment")

    args = p.parse_args(argv)
    if not args.cmd:
        p.print_help()
        return 1
    return {
        "plan": cmd_plan,
        "init": cmd_init,
        "prompts": cmd_prompts,
        "check": cmd_check,
        "next": cmd_next,
        "tally": cmd_tally,
        "render": cmd_render,
        "verify-sources": cmd_verify_sources,
        "outcome": cmd_outcome,
        "calibration": cmd_calibration,
        "gate": cmd_gate,
        "roster": cmd_roster,
    }[args.cmd](args) or 0


if __name__ == "__main__":
    sys.exit(main())