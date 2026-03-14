from scraper.utils import clean_text, extract_page_number, join_url, parse_price


def test_clean_text_removes_extra_whitespace():
    assert clean_text("  hello  \n world \t") == "hello world"


def test_parse_price_handles_currency_and_commas():
    assert parse_price("$1,234.56") == 1234.56
    assert parse_price("USD 99") == 99.0
    assert parse_price("") is None


def test_join_url_resolves_relative_paths():
    assert join_url("https://example.com/base/", "../foo") == "https://example.com/foo"


def test_extract_page_number_returns_default_when_missing():
    assert extract_page_number("https://example.com") == 1
    assert extract_page_number("https://example.com?page=3") == 3
