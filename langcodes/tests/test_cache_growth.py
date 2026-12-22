"""
Tests for the bounded class-level caches on Language.

Language.get() stores the tags it parses in Language._PARSE_CACHE, and
Language.make() stores the objects it builds in Language._INSTANCES. Both are
capped, so a process that checks tags it receives from clients no longer keeps
memory for every distinct well-formed tag it has ever seen, valid or not,
until it exits.

These tests assert on entry counts rather than bytes, since the entry count is
the mechanism, and unlike a megabyte threshold it is deterministic across
platforms, Python versions and allocators.
"""

import pytest

from langcodes import Language, tag_is_valid, _MAX_CACHE_SIZE

# Sample the cache size every STEP tags, STEPS times over.
STEP = 1000
STEPS = 10


@pytest.fixture
def clean_caches():
    """
    Run the test against empty caches, and put the originals back afterwards,
    so that neither the measurement nor the leftover entries leak into other
    tests.
    """
    saved_instances = Language._INSTANCES
    saved_parse_cache = Language._PARSE_CACHE
    Language._INSTANCES = {}
    Language._PARSE_CACHE = {}
    try:
        yield
    finally:
        Language._INSTANCES = saved_instances
        Language._PARSE_CACHE = saved_parse_cache


def distinct_tags(start, count):
    """
    Well-formed tags: a language subtag plus a variant subtag that differs
    every time, as a service checking tags from its clients could receive.
    The tags must be distinct, or the caches would rightly not grow.
    """
    return (f"en-{n:06x}" for n in range(start, start + count))


def measure_growth():
    """
    Feed STEP distinct tags at a time, STEPS times, recording the size of both
    caches after each batch. Returns a list of (parse_cache, instances) sizes,
    one pair per batch.
    """
    sizes = []
    for step in range(STEPS):
        for tag in distinct_tags(step * STEP, STEP):
            tag_is_valid(tag)
        sizes.append((len(Language._PARSE_CACHE), len(Language._INSTANCES)))
    return sizes


def test_tags_used_here_parse_but_are_not_valid(clean_caches):
    """
    The premise of the other tests: these tags are well formed, so they parse
    and get cached, but they are not valid. Being rejected does not keep a tag
    out of the caches.
    """
    tag = "en-000000"
    assert tag_is_valid(tag) is False
    assert Language.get(tag).variants == ["000000"]
    assert (tag, True) in Language._PARSE_CACHE


@pytest.mark.parametrize("index,cache_name", [(0, "_PARSE_CACHE"), (1, "_INSTANCES")])
def test_cache_stays_bounded(clean_caches, index, cache_name):
    sizes = [pair[index] for pair in measure_growth()]

    report = f"Language.{cache_name} sizes {sizes}"
    assert max(sizes) <= _MAX_CACHE_SIZE, report
    # Saturated, not still climbing.
    assert sizes[-1] == sizes[-2], report


def test_caches_release_everything_when_cleared(clean_caches):
    measure_growth()
    assert len(Language._PARSE_CACHE) > 0 and len(Language._INSTANCES) > 0

    Language._PARSE_CACHE.clear()
    Language._INSTANCES.clear()
    assert len(Language._PARSE_CACHE) == 0
    assert len(Language._INSTANCES) == 0
