"""D-33: sentences that are true to their evidence and still do not answer the request, and the two rule changes
that stopped correct sentences being removed (rules-1.5.0)."""
import httpx
import pytest

from masader.connectors.base import SourceFailed, get_with_retry, retry_after
from masader.gateway.schemas import SCHEMAS
from masader.pipeline.stages.validate import not_an_answer
from masader.processing.relevance import near_duplicate, publication_only
from masader.rules.evidence_rules import Assertion, Claim, Label, actors_not_in, check_assertion
from masader.simulated.heuristics import support


@pytest.mark.parametrize("text", [
    "According to albawaba.net, the report was published on 28 November.",
    "The reporting was published on 28 November.",
    "According to presstv.co.uk, a piece was published on 28 November 2026.",
    "According to Economic Times, the report was dated 27 November.",
])
def test_publication_only_sentences_are_recognised(text):
    assert publication_only(text)


@pytest.mark.parametrize("text", [
    "According to tradearabia.com, in a report published on 28 November, India-UAE annual trade is set to reach $200bn by 2032.",
    "A headline was published on 26 November 2026 about the gold price crash in India.",
    "Aramco published its third-quarter results on 3 November.",
])
def test_sentences_with_content_are_kept(text):
    assert not publication_only(text)


def test_repeat_is_a_duplicate():
    first = "Iraq is seeking a higher estimate of its oil output capacity ahead of the 2027 OPEC+ quota debate."
    assert near_duplicate("Iraq seeks a higher estimate of its oil output capacity ahead of the 2027 OPEC+ quota debate.", [first])


def test_two_versions_of_a_figure_are_not_duplicates():
    a = "Underwriters said war-risk insurance premiums for Hormuz voyages rose to 0.7 percent of hull value this week."
    b = "Brokers said war-risk insurance premiums for Hormuz voyages rose to 0.5 percent of hull value this week."
    assert not near_duplicate(b, [a])


def test_not_an_answer_reasons():
    assert not_an_answer(["off_question: x"]) and not_an_answer(["duplicate"]) and not_an_answer(["publication_only"])
    assert not not_an_answer(["unsupported: x"]) and not not_an_answer([])


def test_outlet_named_in_words_matches_its_domain():
    ev = "Brent rose to $95. economictimes.indiatimes.com thehindubusinessline.com"
    assert actors_not_in("According to Economic Times and The Hindu BusinessLine, Brent rose to $95.", ev) == []
    assert actors_not_in("According to Reuters, Brent rose to $95.", ev) == ["Reuters"]


def _disputed():
    claims = {1: Claim(1, "Oil prices rose on supply concerns.", "fact", None, passages=["Oil prices rose on supply concerns."],
                       outlets=["business-standard.com"])}
    labels = {1: Label("disputed", False, False, [1], "sources disagree")}
    return Assertion(1, "disputed", "Oil prices rose on supply concerns.", [1]), claims, labels


def test_disputed_assertion_split_from_a_two_version_sentence_passes():
    a, claims, labels = _disputed()
    assert "disputed_without_other_version" in check_assertion(a, claims, labels)
    assert "disputed_without_other_version" not in check_assertion(a, claims, labels, paired=True)


def test_support_schema_allows_answers_question_and_old_outputs():
    item = SCHEMAS["support"]["properties"]["results"]["items"]
    assert item["properties"]["answers_question"] == {"type": "boolean"}
    assert "answers_question" not in item["required"]


def test_simulated_support_marks_off_question():
    request = {"topic": "Saudi Aramco", "questions": ["What did Saudi Aramco announce or report?"]}
    out = support({"request": request, "assertions": [
        {"n": 1, "text": "Aramco announced a new gas project.", "cites": [1], "evidence": ["Aramco announced a new gas project."]},
        {"n": 2, "text": "A football match in Riyadh ended in a draw.", "cites": [2],
         "evidence": ["A football match in Riyadh ended in a draw."]}]})["results"]
    assert [r["result"] for r in out] == ["pass", "pass"]
    assert [r["answers_question"] for r in out] == [True, False]


def test_simulated_support_without_request_is_unchanged():
    out = support({"assertions": [{"n": 1, "text": "Oil rose.", "cites": [1], "evidence": ["Oil rose."]}]})["results"]
    assert "answers_question" not in out[0]


def test_retry_after_header():
    assert retry_after("7") == 7.0 and retry_after("600") == 60.0 and retry_after(None) == 0.0 and retry_after("soon") == 0.0


def test_rate_limited_source_waits_longer():
    sleeps = []
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(429, headers={"Retry-After": "20"})))
    with pytest.raises(SourceFailed):
        get_with_retry(client, "https://example.org/x", sleep=sleeps.append, backoff_base=6)
    assert sleeps == [20, 20, 24]


def test_gdelt_query_quotes_dashed_words():
    from masader.connectors.gdelt import safe_query
    assert safe_query("Somalia (al-Shabaab OR Mogadishu)") == 'Somalia ("al-Shabaab" OR Mogadishu)'
    assert safe_query('("Red Sea" OR "Bab el-Mandeb") shipping') == '("Red Sea" OR "Bab el-Mandeb") shipping'
    assert safe_query("Qatar LNG sourcelang:english") == "Qatar LNG sourcelang:english"


def test_empty_brief_causes():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "eval"))
    from empty_briefs import answered, classify, from_saved, gdelt_final
    assert classify({"assertions": {"pass": 2}}, {"claims": 3}, True) is None
    assert classify({"assertions": {"removed": 4}}, {"claims": 3}, True) == "validation_removed"
    assert classify({"assertions": {}}, {"claims": 0}, False) == "feed_refused"
    assert classify({"assertions": {}}, {"claims": 0}, True) == "no_usable_source"
    assert classify({"assertions": {}}, {"claims": 2}, True) == "evidence_insufficient"
    last = gdelt_final([{"ok": False}, {"ok": True}, {"ok": True}], ["A", "B"], ["A"])
    assert last["A"]["ok"] is True and last["B"]["ok"] is True
    assert answered({"A": {"useful": 2}, "B": {"useful": 0}, "HORMUZ_CORPUS": {"useful": 9}}) == {
        "requests": 2, "with_supported_relevant_answer": 1, "which": ["A"]}
    saved = from_saved(Path(__file__).resolve().parents[2] / "eval" / "results" / "ai-1.2_fresh")
    assert saved["empty_briefs"] == 5 and saved["causes"]["no_usable_source"] == 3 and saved["causes"]["feed_refused"] == 2
    assert saved["answered"]["with_supported_relevant_answer"] == 3
