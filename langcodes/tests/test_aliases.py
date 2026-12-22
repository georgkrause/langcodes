import pytest

from langcodes import Language, standardize_tag


@pytest.mark.parametrize(
    "tag, expected",
    [
        ("en-US-heploc", "en-US-alalc97"),
        ("aaa-Adlm-AC-fonipa-hepburn-heploc", "aaa-Adlm-AC-alalc97-fonipa"),
        ("en-US-polytoni", "en-US-polyton"),
        ("sgn-076", "bzs"),
        ("sgn-724", "ssp"),
        ("und-Qaai", "und-Zinh"),
        ("aaa-Qaai-AC-fonipa", "aaa-Zinh-AC-fonipa"),
    ],
)
def test_cldr_aliases(tag, expected):
    assert standardize_tag(tag) == expected
    assert Language.get(tag).to_tag() == expected
