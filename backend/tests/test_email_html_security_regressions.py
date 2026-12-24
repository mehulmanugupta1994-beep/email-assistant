"""Regression coverage for hostile and malformed HTML in untrusted email bodies."""

import pytest

from app.email_html import html_to_text, sanitize_email_html


@pytest.mark.parametrize(
    "href",
    [
        "javascript:alert(1)",
        "JaVaScRiPt:alert(1)",
        "data:text/html,<script>alert(1)</script>",
        "//attacker.example/collect",
        "vbscript:msgbox(1)",
        "file:///etc/passwd",
    ],
)
def test_unsafe_or_ambiguous_link_schemes_are_removed(href):
    safe = sanitize_email_html(f'<a href="{href}">open</a>')
    assert "<a" in safe
    assert "href=" not in safe
    assert "open" in safe


@pytest.mark.parametrize(
    "source",
    [
        '<img src="data:image/svg+xml,<svg onload=alert(1)>">',
        '<img src="//tracker.example/pixel.gif">',
        '<img src="file:///tmp/pixel.gif">',
    ],
)
def test_unsafe_image_sources_are_removed(source):
    safe = sanitize_email_html(source)
    assert "<img" in safe
    assert "src=" not in safe


def test_css_with_active_url_discards_the_entire_style_attribute():
    safe = sanitize_email_html(
        '<p style="color: red; background-image: url(https://tracker.example/pixel)">Hello</p>'
    )
    assert "Hello" in safe
    assert "style=" not in safe
    assert "tracker.example" not in safe


def test_css_expression_and_import_payloads_are_removed():
    for style in (
        "width: expression(alert(1))",
        "color: red; @import url(https://attacker.example/x.css)",
        "-moz-binding: url(https://attacker.example/x.xml)",
    ):
        safe = sanitize_email_html(f'<span style="{style}">safe text</span>')
        assert "safe text" in safe
        assert "style=" not in safe


def test_nested_active_content_is_not_exposed_after_malformed_closing_tags():
    source = (
        "<p>before</p><script><iframe>hidden one</script>"
        "<p>hidden two</p></iframe><p>after</p>"
    )
    safe = sanitize_email_html(source)
    assert "before" in safe
    assert "hidden one" not in safe
    assert "hidden two" not in safe
    assert "after" not in safe


def test_unclosed_active_content_fails_closed_for_remaining_body():
    safe = sanitize_email_html("<p>visible</p><script>secret()</script><script>still hidden")
    assert "visible" in safe
    assert "secret" not in safe
    assert "still hidden" not in safe


def test_text_fallback_does_not_extract_active_content_or_embedded_media():
    source = (
        "<p>Visible</p><script>secret()</script><style>.x{display:none}</style>"
        "<iframe>frame secret</iframe><p>Also visible</p>"
    )
    text = html_to_text(source)
    assert text == "Visible\nAlso visible"
    assert "secret" not in text
