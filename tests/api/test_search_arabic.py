"""Search by name in English and Arabic.

Seed data used: Omar Hassan / عمر حسن, Ahmed Khan / أحمد خان, Noura Al-Shehri / نورة الشهري,
Abdullah Al-Otaibi / عبدالله العتيبي.
"""
import pytest


def search(server, text):
    r = server.api("hr").get(server.url("/api/employees"), params={"q": text})
    assert r.status_code == 200
    return [e["name_en"] for e in r.json()]


def test_english_search_ignores_case(server):
    """TC-SRC-01 | Brief | Searching 'omar' finds Omar Hassan"""
    assert "Omar Hassan" in search(server, "omar")


def test_partial_english_name_is_found(server):
    """TC-SRC-02 | Brief | A partial name ('Shehri') finds Noura Al-Shehri"""
    assert search(server, "Shehri") == ["Noura Al-Shehri"]


def test_exact_arabic_name_is_found(server):
    """TC-SRC-03 | Brief | Searching the exact Arabic name 'عمر' finds Omar Hassan"""
    assert "Omar Hassan" in search(server, "عمر")


def test_search_with_no_match_returns_nothing(server):
    """TC-SRC-04 | Brief | A name that does not exist returns an empty list"""
    assert search(server, "Zzzz Nobody") == []


def test_surrounding_spaces_are_ignored(server):
    """TC-SRC-05 | Brief | '  omar  ' with spaces still finds Omar Hassan"""
    assert "Omar Hassan" in search(server, "  omar  ")


@pytest.mark.parametrize(
    "typed,expected",
    [
        ("احمد", "Ahmed Khan"),        # alef without hamza vs stored أحمد
        ("نوره", "Noura Al-Shehri"),   # ha at the end vs stored ta marbuta in نورة
        ("عُمَر", "Omar Hassan"),      # typed with vowel marks (tashkeel) vs stored عمر
    ],
    ids=["alef-hamza", "ta-marbuta", "tashkeel"],
)
def test_common_arabic_spelling_variants_are_found(server, typed, expected):
    """TC-SRC-06 | R-AR | Common Arabic spelling variants still find the person"""
    assert expected in search(server, typed)
