"""Regression test for D-31: the Egypt/IMF brief of the first live final test (EE09) led with a fuel-tanker
crash in Cairo. Sentences, passages and headlines below are copied from eval/results/live/brief_EE09.json."""
from masader.processing.relevance import off_topic

EGYPT = {"topic": "Egypt's economy and IMF programme",
         "questions": ["What was reported about Egypt's economy, currency or IMF programme in the last 7 days?"]}
CRASH = [
    ("Thirty-one people were killed in a massive fire after a fuel tanker crashed on a Cairo highway.",
     "Thirty-one killed in massive fire as fuel tanker crashes on Cairo highway"),
    ("Another 21 people were injured after the tanker reportedly overturned on a busy ring road in the Egyptian capital.",
     "Another 21 are injured after the tanker reportedly overturns on a busy ring road in the Egyptian capital."),
    ("Egyptian authorities arrested a motorist over a tanker crash that killed 31 people.",
     "Egyptian authorities arrest motorist over tanker crash that killed 31"),
    ("Officials say the arrested man confessed to travelling at speed and clipping the fuel truck while overtaking traffic.",
     "Officials say the man confessed to travelling at speed and clipping the fuel truck as he was overtaking traffic."),
]


def test_tanker_crash_is_off_topic_for_an_economy_brief():
    for claim, passage in CRASH:
        assert off_topic(EGYPT, claim, passage, "Egyptian authorities arrest motorist over tanker crash that killed 31")


def test_mentioning_the_same_country_does_not_make_a_claim_relevant():
    assert off_topic(EGYPT, "Egypt and Jordan called for stabilizing Gaza and ensuring aid delivery.",
                     "Egypt , Jordan call for stabilizing Gaza , ensuring aid delivery", "Egypt, Jordan call for stabilizing Gaza")


def test_claims_that_answer_the_question_are_kept():
    assert not off_topic(EGYPT, "Egypt's central bank kept rates on hold as the IMF review continued.", "", "")
    assert not off_topic(EGYPT, "The Egyptian pound weakened against the dollar.", "", "Egypt currency slides")  # headline counts
    oil = {"topic": "Brent crude oil prices", "questions": ["How did oil prices move in the last 7 days, and what reasons did markets give?"]}
    assert not off_topic(oil, "Brent crude dipped below $91 as traders weighed new attacks.",
                         "Brent crude dips below $91 as traders weigh new attacks , rising supply",
                         "Oil price today November 25: Brent crude dips below $91")
    gold = {"topic": "Gold prices", "questions": ["How did gold prices move in the last 7 days, and what reasons were given?"]}
    assert not off_topic(gold, "MCX gold rate jumped.", "MCX gold rate jumps", "")
