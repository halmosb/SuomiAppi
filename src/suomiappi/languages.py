"""The languages known to the app and how wordlist headers refer to them."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Language:
    """
    A language that can be practised with speech.

    Attributes
    ----------
    code : str
        ISO 639-1 code, for example ``"fi"``.
    name : str
        English name, as written in wordlist headers.
    aliases : tuple of str
        Other names accepted in wordlist headers.
    """

    code: str
    name: str
    aliases: tuple[str, ...] = ()


# To add a language, add a line here.
LANGUAGES = (
    Language("fi", "Finnish", ("suomi",)),
    Language("en", "English", ("englanti",)),
    Language("hu", "Hungarian", ("magyar",)),
    Language("fr", "French", ("français",)),
)


def find_language(header: str) -> Language | None:
    """
    Find the language of a wordlist column.

    Parameters
    ----------
    header : str
        Column header, optionally with a note: ``"Finnish (partitive)"``.

    Returns
    -------
    Language or None
        The language, or None if it is not a known one.
    """
    name = header.partition("(")[0].strip().casefold()
    for language in LANGUAGES:
        names = (language.code, language.name, *language.aliases)
        if name in (known.casefold() for known in names):
            return language
    return None
