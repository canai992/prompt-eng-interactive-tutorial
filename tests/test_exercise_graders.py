"""Tests for the `grade_exercise` functions embedded in the tutorial notebooks.

Every notebook exercise ships a grading function that decides whether a
student's prompt produced an acceptable completion. The functions are defined
inside notebook cells, so they are extracted (see `notebook_tools`) and
exercised here against answers that should and should not be accepted.
"""

import inspect
from collections import defaultdict

import pytest

from notebook_tools import all_graders

GRADERS = all_graders()

# (chapter, index within the chapter) -> (accepted answers, rejected answers)
EXPECTED = {
    ("01", 0): (
        ["1, 2, 3", "Sure!\n1\n2\n3", "1 2 3 4"],
        ["one two three", "1, 2", "Sure thing!"],
    ),
    ("01", 1): (
        ["soo cute", "*giggles* hi!", "giggles"],
        ["Hello, how can I help?", "so cute"],
    ),
    ("02", 0): (
        ["Hola!", "hola, ¿cómo estás?", "HOLA"],
        ["Hello!", "Bonjour"],
    ),
    ("02", 1): (
        ["Michael Jordan"],
        ["Michael Jordan.", "michael jordan", " Michael Jordan ", "Kobe Bryant"],
    ),
    ("02", 2): (
        [" ".join(["word"] * 800), " ".join(["word"] * 1200)],
        [" ".join(["word"] * 799), "a short answer"],
    ),
    ("03", 0): (
        ["The student's answer is incorrect", "That is not correct", "Not Correct"],
        ["The student's answer is right", "Correct!"],
    ),
    ("04", 0): (
        ["Here is a haiku about pigs:\nmud", "HAIKU about PIGS"],
        ["Here is a haiku about dogs", "pigs roll in mud", "I cannot help"],
    ),
    ("04", 1): (
        ["The grass is brown.", "BROWN"],
        ["The grass is green.", "I don't know"],
    ),
    ("04", 2): (
        ["The grass is brown.", "BROWN"],
        ["The grass is green.", "I don't know"],
    ),
    ("05", 0): (
        ["Stephen Curry is the best Warrior", "Warriors"],
        ["Stephen Curry is the best warrior", "Michael Jordan is the best"],
    ),
    ("05", 1): (
        ["<haiku>\nsoft cat\nnaps in\nthe warm\nsun now\n</haiku>"],
        [
            "<haiku>\nsoft cat naps\n</haiku>",
            "soft cat\nnaps in\nthe warm\nsun now\nagain\nand again",
            "<haiku>\na dog\nruns fast\nthrough the\ntall grass\n</haiku>",
        ],
    ),
    ("05", 2): (
        ["<haiku>\na cat tail flicks\n</haiku>", "<haiku>\nCAT\nTAIL\n</haiku>"],
        [
            "<haiku>\na cat naps\n</haiku>",
            "<haiku>\na dog tail wags\n</haiku>",
            "a cat tail flicks",
        ],
    ),
    ("08", 0): (
        ["Unfortunately, I do not have that information.", "I don't know."],
        [
            "Unfortunately the 2022 figures are unavailable",
            "The answer is 42.",
        ],
    ),
    ("08", 1): (
        ["Revenue grew 49-fold last year."],
        ["Revenue grew 49 fold last year.", "Revenue grew 50-fold last year."],
    ),
}


def chapter_of(grader):
    return grader.notebook.name[:2]


def cases_for(grader):
    return EXPECTED[(chapter_of(grader), grader.index)]


def by_exercise():
    grouped = defaultdict(list)
    for grader in GRADERS:
        grouped[(chapter_of(grader), grader.index)].append(grader)
    return grouped


def test_graders_were_extracted():
    assert GRADERS, "no grade_exercise functions found in the notebooks"


def test_every_grader_has_expected_cases():
    uncovered = sorted({(chapter_of(g), g.index) for g in GRADERS} - set(EXPECTED))
    assert uncovered == [], "add accepted/rejected answers for these exercises"


def test_expected_cases_all_apply_to_a_real_grader():
    stale = sorted(set(EXPECTED) - {(chapter_of(g), g.index) for g in GRADERS})
    assert stale == []


@pytest.mark.parametrize("grader", GRADERS, ids=lambda g: g.id)
def test_grader_takes_a_single_text_argument(grader):
    signature = inspect.signature(grader.load())
    assert list(signature.parameters) == ["text"]


@pytest.mark.parametrize("grader", GRADERS, ids=lambda g: g.id)
def test_grader_rejects_an_empty_completion(grader):
    assert grader.load()("") is False


@pytest.mark.parametrize("grader", GRADERS, ids=lambda g: g.id)
def test_grader_accepts_correct_answers(grader):
    grade = grader.load()
    for answer in cases_for(grader)[0]:
        assert grade(answer) is True, f"unexpectedly rejected: {answer!r}"


@pytest.mark.parametrize("grader", GRADERS, ids=lambda g: g.id)
def test_grader_rejects_incorrect_answers(grader):
    grade = grader.load()
    for answer in cases_for(grader)[1]:
        assert grade(answer) is False, f"unexpectedly accepted: {answer!r}"


@pytest.mark.parametrize("grader", GRADERS, ids=lambda g: g.id)
def test_grader_returns_a_plain_bool(grader):
    result = grader.load()("some completion text")
    assert isinstance(result, bool)


@pytest.mark.parametrize(
    ("exercise", "variants"),
    sorted(by_exercise().items()),
    ids=[f"chapter_{chapter}_exercise_{index}" for chapter, index in sorted(by_exercise())],
)
def test_grader_is_identical_across_tutorial_variants(exercise, variants):
    sources = {grader.source for grader in variants}
    assert len(sources) == 1, f"{exercise} grading logic diverged between notebooks"
