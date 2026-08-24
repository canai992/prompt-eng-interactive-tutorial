"""Tests for the `hints` modules shipped with each version of the tutorial."""

import re

import pytest

from notebook_tools import (
    HINTS_MODULES,
    HINT_NAME_PATTERN,
    load_module,
    hint_references,
    notebook_paths,
)


@pytest.fixture(scope="module")
def hints_modules():
    return {name: load_module(path, f"hints_{name}") for name, path in HINTS_MODULES.items()}


def public_names(module):
    return {name for name in vars(module) if not name.startswith("_")}


@pytest.mark.parametrize("variant", sorted(HINTS_MODULES))
def test_hints_are_non_empty_strings(hints_modules, variant):
    module = hints_modules[variant]
    names = public_names(module)
    assert names, f"{variant} hints module exposes no hints"
    for name in sorted(names):
        value = getattr(module, name)
        assert isinstance(value, str), f"{name} is {type(value).__name__}, expected str"
        assert value.strip(), f"{name} is blank"


@pytest.mark.parametrize("variant", sorted(HINTS_MODULES))
def test_hint_names_follow_exercise_convention(hints_modules, variant):
    offenders = [
        name
        for name in sorted(public_names(hints_modules[variant]))
        if not re.match(HINT_NAME_PATTERN, name)
    ]
    assert offenders == []


@pytest.mark.parametrize("variant", sorted(HINTS_MODULES))
def test_hints_are_not_duplicated(hints_modules, variant):
    module = hints_modules[variant]
    by_value: dict = {}
    for name in sorted(public_names(module)):
        by_value.setdefault(getattr(module, name), []).append(name)
    duplicates = {value[:40]: names for value, names in by_value.items() if len(names) > 1}
    assert duplicates == {}


def test_both_variants_expose_the_same_hints(hints_modules):
    names = {variant: public_names(module) for variant, module in hints_modules.items()}
    assert names["anthropic_1p"] == names["amazon_bedrock"]


def test_both_variants_agree_on_hint_text(hints_modules):
    first, second = hints_modules["anthropic_1p"], hints_modules["amazon_bedrock"]
    differing = [
        name
        for name in sorted(public_names(first))
        if getattr(first, name) != getattr(second, name, None)
    ]
    assert differing == []


@pytest.mark.parametrize("notebook", notebook_paths(), ids=lambda p: p.name)
def test_notebook_hint_references_resolve(hints_modules, notebook):
    variant = "amazon_bedrock" if "AmazonBedrock" in notebook.parts else "anthropic_1p"
    available = public_names(hints_modules[variant])
    missing = sorted(set(hint_references(notebook)) - available)
    assert missing == []
