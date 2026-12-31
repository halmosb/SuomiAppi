"""Tests for the language list."""

import pytest

from suomiappi.languages import LANGUAGES, find_language


@pytest.mark.parametrize(
    ("header", "code"),
    [
        ("Finnish", "fi"),
        ("hungarian", "hu"),
        (" English ", "en"),
        ("Finnish (partitive)", "fi"),
        ("Finnish(monikko)", "fi"),
        ("Français", "fr"),
    ],
)
def test_find_language(header: str, code: str) -> None:
    """Headers are recognised regardless of case, spaces and notes."""
    language = find_language(header)
    assert language is not None
    assert language.code == code


@pytest.mark.parametrize("header", ["Klingon", "", "(partitive)"])
def test_unknown_language(header: str) -> None:
    """An unknown header gives no language."""
    assert find_language(header) is None


def test_names_are_unique() -> None:
    """No name may refer to two languages."""
    names = [
        name.casefold()
        for language in LANGUAGES
        for name in (language.code, language.name, *language.aliases)
    ]
    assert len(names) == len(set(names))
