import pytest

from langcodes import Language, standardize_tag, tag_is_valid
from langcodes.tag_parser import LanguageTagError, parse_tag

# Well-formed tags with more subtags than Python's default recursion limit.
MANY_VARIANTS = "en-" + "-".join(["aaaaa"] * 1200)
MANY_EXTENSIONS = "en-" + "-".join(["a-bb"] * 700)


@pytest.mark.parametrize(
    "tag, expected_length", [(MANY_VARIANTS, 1201), (MANY_EXTENSIONS, 701)]
)
def test_long_tag_parses_without_recursion_error(tag, expected_length):
    parsed = parse_tag(tag)
    assert parsed[0] == ('language', 'en')
    assert len(parsed) == expected_length


def test_long_variant_tag_through_public_api():
    assert Language.get(MANY_VARIANTS).variants == ["aaaaa"] * 1200
    assert tag_is_valid(MANY_VARIANTS) is False
    assert standardize_tag(MANY_VARIANTS).startswith("en-aaaaa-aaaaa")


def test_long_extension_tag_through_public_api():
    assert Language.get(MANY_EXTENSIONS).extensions == ["a-bb"] * 700


def test_long_ill_formed_tag_still_raises_language_tag_error():
    with pytest.raises(LanguageTagError):
        parse_tag(MANY_VARIANTS + "-Latn")


def test_at_most_three_extlangs():
    assert parse_tag('zh-aaa-bbb-ccc') == [
        ('language', 'zh'),
        ('extlang', 'aaa'),
        ('extlang', 'bbb'),
        ('extlang', 'ccc'),
    ]
    with pytest.raises(LanguageTagError):
        parse_tag('zh-aaa-bbb-ccc-ddd')


def test_parse_results_unchanged():
    assert parse_tag('zh-yue-Hant') == [
        ('language', 'zh'),
        ('extlang', 'yue'),
        ('script', 'Hant'),
    ]
    assert parse_tag('en-u-co-backward-x-pig-latin') == [
        ('language', 'en'),
        ('extension', 'u-co-backward'),
        ('private', 'x-pig-latin'),
    ]
    assert parse_tag('sl-rozaj-biske-1994') == [
        ('language', 'sl'),
        ('variant', 'rozaj'),
        ('variant', 'biske'),
        ('variant', '1994'),
    ]
    assert parse_tag('de-Latn-DE-1901-u-co-phonebk') == [
        ('language', 'de'),
        ('script', 'Latn'),
        ('territory', 'DE'),
        ('variant', '1901'),
        ('extension', 'u-co-phonebk'),
    ]
