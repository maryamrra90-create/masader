"""Relevance guard for extracted claims (D-31).

A brief on "Egypt's economy and IMF programme" (final test, EE09) led with a fuel-tanker crash in Cairo: the
source feed had Egyptian news, retrieval matched "Egypt", and the extractor, asked for "at most 8 claims",
filled them from what it was given. Nothing downstream asked whether a claim answers the question.

Two checks now drop such a claim before it is verified or written:
  1. the extractor marks each claim answers_question = true / false (prompt extractor.en.v1.2);
  2. `off_topic` (this module, no model): the claim, its passage and the headline of its source share no
     content word with the request's topic and questions, once place names and demonyms are set aside
     (they say where, not what). Words match on their first five letters ("economic" ~ "economy").
"""
from __future__ import annotations

import re

from ..simulated.heuristics import content_words

# place names and demonyms of the region (first five letters are compared): they locate a request, they do not
# make a claim relevant to it
PLACES = set("""egypt cairo saudi arabi riyad emira dubai abudh dhabi qatar doha oman omani musca iran irani tehra
iraq iraqi baghd israe gaza leban beiru syria damas yemen sanaa jorda amman kuwai bahra turke turki ankar india
delhi gulf middl east regio count gover state natio pakis afgha sudan libya somal""".split())


def _keys(text: str) -> set[str]:
    return {w[:5] for w in content_words(text) if w[:5] not in PLACES}


def off_topic(request: dict, *texts: str) -> bool:
    """True when none of `texts` (claim, passage, headline) shares a content word with the request."""
    want = _keys(" ".join([request.get("topic", "")] + list(request.get("questions", []))))
    if not want:
        return False
    return not (_keys(" ".join(texts)) & want)


# ---------------------------------------------------------------------------------- final sentences (D-33)
_PUBLICATION_ONLY = re.compile(
    r"^(?:according to [^,]+,\s*)?(?:the|this|a|an)\s+(?:report|reporting|piece|article|story|headline|item)\s+"
    r"(?:was|were|is)\s+(?:published|dated|headlined)\b(?:\s+on)?"
    r"(?:\s+\d{1,2}\s+[A-Za-z]+(?:\s+\d{4})?|\s+[A-Za-z]+\s+\d{1,2}(?:,?\s+\d{4})?)?\s*\.?$", re.I)


def publication_only(text: str) -> bool:
    """True for a sentence that says only when a report was published ("According to albawaba.net, the report was
    published on 28 November."). Such a sentence is true and cited, and answers no question."""
    return bool(_PUBLICATION_ONLY.match(text.strip()))


def _stems(text: str) -> set[str]:
    return {w[:5] for w in content_words(text)}


def near_duplicate(text: str, earlier: list[str], threshold: float = 0.8) -> bool:
    """True when `text` says the same as a sentence already kept: the same figures, and the same content words
    compared on their first five letters (Jaccard >= threshold). Two sentences that differ in a figure are two
    versions, not a repeat, and both are kept."""
    a, nums = _stems(text), set(re.findall(r"\d[\d.,]*", text))
    if not a:
        return False
    for e in earlier:
        b = _stems(e)
        if b and nums == set(re.findall(r"\d[\d.,]*", e)) and len(a & b) / len(a | b) >= threshold:
            return True
    return False
