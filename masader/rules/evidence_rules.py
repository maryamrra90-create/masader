"""Evidence labels, reliability reasons and the rule part of the output validator (rules-1.3.0).

Carried over unchanged from validation experiment E3 (architecture I.4), where the 20 A15 cases pass;
the same cases run as unit tests in tests/unit/test_rules_a15.py.

Pure functions with no I/O: the pipeline's `label` stage calls `label_claim` for every claim and the
`validate` stage calls `check_assertion` before the LLM support check. Interface (section C, "function
interfaces"):

    label_claim(claim: Claim, evidence: list[Evidence]) -> Label
    check_assertion(a: Assertion, claims: dict[int, Claim], labels: dict[int, Label]) -> list[str]
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime

RULE_VERSION = "rules-1.5.0"  # 1.1: reported speech may contain forecast words; "will" counts as forecast wording
# 1.2: the forecast check is per clause, so a forecast appended to an attributed sentence no longer passes
# 1.3: one speaker named two ways ("Zelenskyy", "Volodymyr Zelenskyy") is the same speaker; attribution is
#      checked on the brief sentence; a cited outlet's name is part of the evidence for the number check and
#      an attribution to it is not a wrong speaker; "Iran" and "Iran's security chief" are one speaker
# 1.4: the details of the source are kept (D-29): every name, group, place or title in an assertion must be in the
#      cited passages or the outlet name ("actor_not_in_evidence"); a day and month must be in the passages, or be
#      the publication date in a "reported on" phrase ("date_not_in_evidence"); a hedge in the passage
#      ("reportedly", "allegedly") must survive ("qualifier_dropped"). These three read the passages and the
#      headline of the cited items, not the extractor's claim sentence, because that sentence is where added
#      details came from (where no headline is recorded, as in the E3 fixtures, the claim sentence stands in).
#                               1.1.1: reason wording only (no stray comma without an official source); labels unchanged
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩٫", "0123456789.")
MONTHS = ("January February March April May June July August September October November December").split()


@dataclass
class Evidence:
    item_id: int
    origin_group: int
    tier: str                    # A, B, C from the source register
    verdict: str                 # supports, contradicts, not_addressed (from the Verifier)
    first_hand: bool             # publisher of the statement or figure
    published: datetime
    publisher: str
    value: str | None = None     # the figure as stated in this passage, if any
    superseded: bool = False     # a newer passage from the same publisher replaces it
    official: bool = False


@dataclass
class Claim:
    id: int
    text: str
    type: str                    # fact, attributed, opinion, forecast, other
    speaker: str | None = None
    party_to_dispute: bool = False   # figure given by a party about the other side
    passages: list[str] = field(default_factory=list)
    outlets: list[str] = field(default_factory=list)   # naming a source is not a number "not in the evidence"
    published: list[str] = field(default_factory=list)  # ISO dates the cited items were published (metadata)
    context: list[str] | None = None   # headlines of the cited items; None = not recorded (the claim text stands in)


@dataclass
class Label:
    label: str
    low_reliability: bool
    attribution_required: bool
    cite_items: list[int]
    reason: str
    replaced: list[int] = field(default_factory=list)   # secondhand figures replaced by the primary


def _mark_superseded(ev: list[Evidence]) -> list[Evidence]:
    """Within one publisher, a newer passage stating a different figure supersedes the older ones."""
    by_pub: dict[str, list[Evidence]] = {}
    for e in ev:
        by_pub.setdefault(e.publisher, []).append(e)
    for items in by_pub.values():
        items.sort(key=lambda e: e.published)
        newest = items[-1]
        for e in items[:-1]:
            if e.value is not None and newest.value is not None and e.value != newest.value:
                e.superseded = True
    return ev


def label_claim(claim: Claim, evidence: list[Evidence]) -> Label:
    ev = _mark_superseded([e for e in evidence])
    sup = [e for e in ev if e.verdict == "supports" and not e.superseded]
    con = [e for e in ev if e.verdict == "contradicts" and not e.superseded]
    sup_groups = {e.origin_group for e in sup}
    con_groups = {e.origin_group for e in con} - sup_groups      # only independent contradictions count
    attribution = claim.type == "attributed" or claim.party_to_dispute

    # primary over secondhand: cite the publisher of the figure when it is available
    primary = [e for e in sup if e.first_hand]
    replaced = []
    if primary:
        pval = primary[0].value
        replaced = [e.item_id for e in sup if not e.first_hand and e.value is not None and pval is not None and e.value != pval]
    cite = [e.item_id for e in (primary or sup) if e.item_id not in replaced]

    if not sup_groups:
        superseded = any(e.superseded and e.verdict == "supports" for e in ev)
        why = "only superseded figures support it" if superseded else "no cited passage supports it"
        return Label("insufficient", False, attribution, [], why)
    if con_groups:
        return Label("disputed", False, True, cite + [e.item_id for e in con],
                     f"{len(sup_groups)} supporting and {len(con_groups)} contradicting independent origins", replaced)
    best = min(e.tier for e in sup)                                 # 'A' < 'B' < 'C'
    newest = max(e.published for e in sup)
    if len(sup_groups) >= 2 and best in ("A", "B"):
        lab, low = "corroborated", False
    else:
        lab, low = "single_source", best == "C"
        attribution = True
    official = ", including an official statement" if any(e.official for e in sup) else ""
    reason = (f"{len(sup_groups)} independent origin{'s' if len(sup_groups) > 1 else ''}{official} (best tier {best}); "
              f"newest {newest.day} {newest.strftime('%B')}; no contradiction found")
    if low:
        reason += "; low reliability: only tier C sources"
    return Label(lab, low, attribution, cite, reason, replaced)


# ---------------- output validator: rule checks (steps 2, 3 and 5) ----------------
NUM = re.compile(r"\d+(?:[.,]\d+)?")
ATTRIB = re.compile(r"\b(according to|said|says|stated|reported|announced|told)\b", re.I)
HEDGE = re.compile(r"\b(may|might|could|likely|expected to|is set to|would|will)\b", re.I)
# clause boundaries for the forecast check: a reporting verb covers its own clause, not one joined after it
CLAUSE = re.compile(r";|\s[-\u2013\u2014]\s|,\s*(?:and|but|while|whereas|with|which)\b|\s(?:and|but)\s(?=(?:it|this|they)\b)", re.I)


QUALIFIER = re.compile(r"\b(reportedly|allegedly|purportedly|unconfirmed|unverified|apparently|claimed|claims|"
                       r"said to|believed to|appears? to|suspected)\b", re.I)
REPORTED_ON = re.compile(r"\b(reported|published|announced|said|stated|according to|as of|released)\b", re.I)
_DAY_MONTH = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(" + "|".join(MONTHS) + r")\b|\b(" + "|".join(MONTHS) +
                        r")\s+(\d{1,2})(?:st|nd|rd|th)?\b")
_NOT_ACTORS = set("""a an the and but or of in on at to for from by with as after before during while since until over under
this that these those it its they their he she his her we our there here today yesterday tomorrow according
monday tuesday wednesday thursday friday saturday sunday i""".split()) | {m.lower() for m in MONTHS}
_ALIASES = {"us": ["united states", "u.s.", "american", "washington"], "un": ["united nations"],
            "uk": ["united kingdom", "britain", "british"], "eu": ["european union"],
            "uae": ["united arab emirates", "emirati"], "gcc": ["gulf cooperation council"]}


def _day_months(s: str) -> set[tuple[str, int]]:
    out = set()
    for m in _DAY_MONTH.finditer(s):
        day, month = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
        out.add((month, int(day)))
    return out


def _published_day_months(dates: list[str]) -> set[tuple[str, int]]:
    out = set()
    for d in dates:
        try:
            x = datetime.fromisoformat(d[:10])
        except ValueError:
            continue
        out.add((MONTHS[x.month - 1], x.day))
    return out


def _words(s: str) -> list[str]:
    return [w.lower() for w in re.findall(r"[A-Za-z][\w]*", re.sub(r"['\u2019]s\b", "", s))]


def actors_not_in(text: str, evidence: str) -> list[str]:
    """Capitalised words of the assertion (names, groups, places, titles) that the evidence does not contain.
    The first word of each sentence is skipped (it is capitalised anyway); "Israeli" matches "Israel" and
    "Houthi" matches "Houthis" (same first five letters); US, UN, UK, EU, UAE match their long forms."""
    ev_low = evidence.lower()
    ev_words = set(_words(evidence))
    # rules-1.5.0: an outlet is often known to the rules only by its domain ("economictimes.indiatimes.com"), while
    # the brief names it as people do ("Economic Times"); a word found inside a domain label counts as present
    domain_labels = {lab for d in re.findall(r"\b[\w-]+(?:\.[\w-]+)+\b", ev_low) for lab in re.split(r"[.-]", d)}
    missing = []
    for sent in re.split(r"(?<=[.!?])\s+", text.strip()):
        tokens = re.findall(r"[A-Za-z][\w'\u2019]*", sent)
        for i, tok in enumerate(tokens):
            for part in re.split(r"[-]", re.sub(r"['\u2019]s$", "", tok)):
                if not part or not part[0].isupper() or (i == 0 and not part.isupper()):
                    continue
                w = part.lower()
                if w in _NOT_ACTORS or w in ev_words:
                    continue
                if len(w) >= 5 and any(x[:5] == w[:5] for x in ev_words if len(x) >= 4):
                    continue
                if any(a in ev_low for a in _ALIASES.get(w, [])):
                    continue
                if len(w) >= 4 and any(w in lab for lab in domain_labels):
                    continue
                missing.append(part)
    return sorted(set(missing))


def _unattributed_forecast(text: str) -> bool:
    """True when some clause has forecast wording and no reporting verb of its own (rules-1.2.0)."""
    return any(HEDGE.search(c) and not ATTRIB.search(c) for c in CLAUSE.split(text))


@dataclass
class Assertion:
    n: int
    section: str                 # key_findings, by_the_numbers, analysis, scenarios ...
    text: str
    cited: list[int]
    speaker: str | None = None
    typed_as: str = "fact"       # what the classifier or LLM said; ignored for evidence checks


def _numbers(s: str) -> set[str]:
    s = s.translate(ARABIC_DIGITS).replace(",", "")
    return {n.rstrip("0").rstrip(".") if "." in n else n for n in NUM.findall(s)}


def _months(s: str) -> set[str]:
    # capitalised month names only, so the hedge word "may" is not read as a date
    return {m for m in MONTHS if re.search(rf"\b{m}\b", s)}


_TITLE = re.compile(r"\b(president|prime minister|minister|king|crown prince|sheikh|emir|dr|mr|mrs|ms|the)\b\.?", re.I)


def same_speaker(a: str, b: str) -> bool:
    """One speaker named two ways: "Zelenskyy" and "Volodymyr Zelenskyy", "President Erdogan" and "Erdogan".
    The words of the shorter name (titles and "the" removed) must all appear in the longer one."""
    wa, wb = (set(re.findall(r"[\w-]+", re.sub(r"['\u2019]s\b", "", _TITLE.sub(" ", x)).lower())) for x in (a, b))
    if not wa or not wb:
        return a.strip().lower() == b.strip().lower()
    return wa <= wb or wb <= wa


def check_assertion(a: Assertion, claims: dict[int, Claim], labels: dict[int, Label], *,
                    attributed: bool = False, paired: bool = False) -> list[str]:
    """Return the reasons the assertion fails; [] means it passes to the LLM support check.

    attributed=True: the brief sentence the assertion was split from carries the attribution (rules-1.3.0);
    the attribution is a property of the published sentence, and the split assertion may restate only its
    content.
    paired=True: the brief sentence the assertion was split from cites two or more claims, so the other version of
    a disputed claim is in the published sentence even though this split assertion cites one of them (rules-1.5.0)."""
    fails = []
    cited = [claims[i] for i in a.cited if i in claims]
    if not cited:                                                    # step 2
        return ["no_citation"]
    support_text = " ".join([c.text for c in cited] + [p for c in cited for p in c.passages] + [o for c in cited for o in c.outlets])
    reported = attributed or bool(REPORTED_ON.search(a.text))
    if reported:                                     # a publication date may be named as the date of the report
        support_text += " " + " ".join(f"{d[1]} {d[0]} {iso[:4]}" for c in cited for iso in c.published
                                       for d in _published_day_months([iso]))
    extra_nums = _numbers(_DAY_MONTH.sub(" ", a.text)) - _numbers(support_text)   # step 3 (day + month: date rule below)
    if extra_nums:
        fails.append(f"number_not_in_evidence:{sorted(extra_nums)}")
    extra_months = _months(a.text) - _months(support_text)
    if extra_months:
        fails.append(f"date_not_in_evidence:{sorted(extra_months)}")
    # rules-1.4.0: the source's own details (actor, date, qualifier), read from the passages and the metadata
    passages = [p for c in cited for p in c.passages] or [c.text for c in cited]
    context = [x for c in cited for x in (c.context if c.context is not None else [c.text])]
    detail_text = " ".join(passages + context + [o for c in cited for o in c.outlets])
    actors = actors_not_in(a.text, detail_text)
    if actors:
        fails.append(f"actor_not_in_evidence:{actors}")
    published = _published_day_months([d for c in cited for d in c.published])
    for dm in _day_months(a.text) - _day_months(" ".join(passages + context)):
        if not (dm in published and reported):
            fails.append(f"date_not_in_evidence:{dm[1]} {dm[0]}")
    if any(QUALIFIER.search(p) for p in passages) and not (
            attributed or QUALIFIER.search(a.text) or ATTRIB.search(a.text) or HEDGE.search(a.text)):
        fails.append("qualifier_dropped")
    speakers = {c.speaker for c in cited if c.speaker}
    outlets = {o for c in cited for o in c.outlets}
    if a.speaker and speakers and not any(same_speaker(a.speaker, s) for s in speakers | outlets):
        fails.append("speaker_mismatch")
    for i in a.cited:                                                # step 5: wording must match the label
        lab = labels.get(i)
        if lab is None:
            continue
        if lab.label == "insufficient":
            fails.append("cites_insufficient_claim")
        if lab.attribution_required and not attributed and not ATTRIB.search(a.text):
            fails.append("attribution_missing")
        if lab.label == "disputed" and len(a.cited) < 2 and not paired:
            fails.append("disputed_without_other_version")
    if a.section in ("key_findings", "by_the_numbers") and _unattributed_forecast(a.text):
        fails.append("forecast_wording_in_findings")
    return sorted(set(fails))
