"""Proposal A15: the evidence rules on 20 constructed claims (must be 100%), and the rule layer of the
output validator on the E3 good / seeded / mistyped assertions."""
import pytest

from eval import cases_e3 as E3
from masader.rules import RULE_VERSION, check_assertion, label_claim


def test_rule_version_is_recorded():
    assert RULE_VERSION == "rules-1.4.0"


@pytest.mark.parametrize("name,claim,evidence,expected", E3.A15, ids=[c[0] for c in E3.A15])
def test_a15_case(name, claim, evidence, expected):
    assert E3.check_a15(label_claim(claim, evidence), expected), name


@pytest.mark.parametrize("a", E3.GOOD, ids=[f"good-{g.n}" for g in E3.GOOD])
def test_correct_assertions_are_not_blocked(a):
    assert check_assertion(a, E3.CLAIMS, E3.LABELS) == []


def test_rules_catch_most_seeded_errors():
    caught = [t for t, a in E3.SEEDED if check_assertion(a, E3.CLAIMS, E3.LABELS)]
    assert len(caught) >= 17          # E3 measured 17/20 for the rule layer alone; the rest is the support check's job


def test_mistyped_sentences_are_checked_like_facts():
    """The typing is ignored: same result as E3 (19/20; the miss is the 'new claim with a real citation'
    case, which only the support check can catch)."""
    right = [bool(check_assertion(a, E3.CLAIMS, E3.LABELS)) == bad for a, bad in E3.MISTYPED]
    assert sum(right) == 19


def test_reason_wording_without_official_source():
    from datetime import datetime

    from masader.rules import Claim, Evidence
    lab = label_claim(Claim(1, "x", "fact"), [Evidence(1, 1, "B", "supports", False, datetime(2026, 10, 3), "p")])
    assert lab.reason.startswith("1 independent origin (best tier B); newest 3 October")


@pytest.mark.parametrize("text, blocked", [
    ("Oman's ministry said transits fell, and it will continue next week.", True),   # forecast joined after attribution
    ("Insurers raised premiums, according to Gulf Wire, and rates will rise further.", True),
    ("Tanker transits fell and it is likely to continue.", True),
    ("Oman's ministry said transits will recover next week.", False),               # reported forecast, own clause
    ("Transits will recover, the ministry said.", False),
    ("Officials said shipping will resume and that traffic would recover.", False),
    ("Tanker transits fell 30% in the week.", False),
])
def test_forecast_check_is_per_clause(text, blocked):
    from masader.rules.evidence_rules import _unattributed_forecast
    assert _unattributed_forecast(text) is blocked


@pytest.mark.parametrize("a,b,same", [
    ("Zelenskyy", "Volodymyr Zelenskyy", True),
    ("President Erdogan", "Recep Tayyip Erdogan", True),
    ("the IAEA", "IAEA", True),
    ("Putin", "Zelenskyy", False),
    ("Saudi Aramco", "Aramco", True),
    ("Qatar", "Qatar Energy", True),
    ("Iran's foreign ministry", "Israel's foreign ministry", False),
    ("Iran", "Iran's security chief", True),
    ("Iran", "Iraq's oil ministry", False),
])
def test_speaker_named_two_ways_is_the_same_speaker(a, b, same):
    from masader.rules.evidence_rules import same_speaker
    assert same_speaker(a, b) is same


def test_attribution_is_checked_on_the_brief_sentence_and_outlet_names_are_evidence():
    from masader.pipeline.stages.validate import _attributed
    from masader.rules import Assertion, Claim, Label
    claims = {1: Claim(1, "Seven people died in the collision.", "fact", passages=["Seven people died in the collision."],
                       outlets=["GDELT DOC 2.0 (discovery only)"])}
    labels = {1: Label("single_source", False, True, [10], "1 independent origin")}
    bare = Assertion(1, "key_findings", "Seven people died in the collision.", [1])
    assert check_assertion(bare, claims, labels) == ["attribution_missing"]
    assert check_assertion(bare, claims, labels, attributed=True) == []
    named = Assertion(2, "key_findings", "According to GDELT DOC 2.0 (discovery only), seven people died.", [1])
    assert check_assertion(named, claims, labels) == []                  # "2.0" is the outlet's name, not a figure
    sentences = {"key_findings": [{"text": "According to BBC News, seven people died in the collision.", "cites": [1]}]}
    assert _attributed({"section": "key_findings", "cites": [1]}, sentences)
    assert not _attributed({"section": "analysis", "cites": [1]}, sentences)
    assert not _attributed({"section": "key_findings", "cites": [2]}, sentences)


def test_attribution_to_the_cited_outlet_is_not_a_wrong_speaker():
    from masader.rules import Assertion, Claim, Label
    claims = {1: Claim(1, "Iraq's oil ministry rejected the review.", "attributed", speaker="Iraq's oil ministry",
                       passages=["Iraq's oil ministry rejected the review."], outlets=["Reuters"])}
    labels = {1: Label("single_source", False, True, [10], "1 independent origin")}
    ok = Assertion(1, "key_findings", "According to Reuters, Iraq rejected the review.", [1], "Reuters")
    bad = Assertion(2, "key_findings", "According to Reuters, Kuwait rejected the review.", [1], "Kuwait")
    assert check_assertion(ok, claims, labels) == []
    assert check_assertion(bad, claims, labels) == ["actor_not_in_evidence:['Kuwait']", "speaker_mismatch"]


def _one(text, passage, headline="", published=("2026-11-27",), qualifier_attr=False):
    from masader.rules import Assertion, Claim, Label
    claims = {1: Claim(1, "claim text with Houthi strikes on 24 November", "fact", passages=[passage],
                       outlets=["BBC News"], published=list(published), context=[headline])}
    labels = {1: Label("corroborated", False, False, [10], "2 independent origins")}
    return check_assertion(Assertion(1, "key_findings", text, [1]), claims, labels, attributed=qualifier_attr)


def test_rules_1_4_actor_added_by_the_writer_is_blocked():
    passage = "Markets and restaurants in Riyadh remain busy despite the strikes."
    assert _one("Markets and restaurants in Riyadh remain busy despite Houthi strikes.", passage) == \
        ["actor_not_in_evidence:['Houthi']"]
    assert _one("Markets and restaurants in Riyadh remain busy despite the strikes.", passage) == []
    # the headline of the cited item is part of the source; "Houthis" covers "Houthi"
    assert _one("Markets in Riyadh remain busy despite Houthi strikes.", passage, headline="Houthis strike Saudi capital") == []
    # the outlet named in the metadata may be named
    assert _one("According to BBC News, markets in Riyadh remain busy despite the strikes.", passage) == []


def test_rules_1_4_date_must_be_in_the_passage_or_the_report_date():
    passage = "MCX gold rate jumps after a sharp crash."
    assert _one("MCX gold jumped on 27 November.", passage) == ["date_not_in_evidence:27 November"]
    assert _one("MCX gold jumped, according to BBC News on 27 November.", passage) == []        # publication date, as report date
    assert _one("MCX gold jumped, BBC News reported on 27 November 2026.", passage) == []
    assert _one("MCX gold jumped, BBC News reported on 26 November 2026.", passage) == ["date_not_in_evidence:26 November"]
    assert _one("MCX gold jumped on November 24.", passage) == ["date_not_in_evidence:24 November"]
    assert _one("MCX gold jumped on 24 November.", "On 24 November the MCX gold rate jumped.") == []


def test_rules_1_4_hedge_in_the_source_must_survive():
    passage = "The Mossad chief reportedly pushed the US to attack Iran."
    assert _one("The Mossad chief pushed the US to attack Iran.", passage) == ["qualifier_dropped"]
    assert _one("The Mossad chief reportedly pushed the US to attack Iran.", passage) == []
    assert _one("The Mossad chief pushed the US to attack Iran.", passage, qualifier_attr=True) == []
