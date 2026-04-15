"""
One-off script: extract main content from legacy HTML and write Django page templates.
Run from my_site/: python build_page_templates.py
"""
from __future__ import annotations

import pathlib
import re

# Legacy HTML lives next to my_site/: .../edustage-master/edustage-master/*.html
_ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_DIR = _ROOT / "edustage-master"
if not SRC_DIR.is_dir():
    SRC_DIR = _ROOT

OUT_DIR = pathlib.Path(__file__).resolve().parent / "pages" / "templates" / "pages"
OUT_DIR.mkdir(parents=True, exist_ok=True)

HEADER_END = "<!--================ End Header Menu Area =================-->"
FOOTER_START = "<!--================ Start footer Area"
SCRIPTS_START = "<!-- Optional JavaScript -->"

HREF_MAP = {
    "index.html": "{% url 'pages:home' %}",
    "about-us.html": "{% url 'pages:about' %}",
    "courses.html": "{% url 'pages:courses' %}",
    "admission-open.html": "{% url 'pages:admission_open' %}",
    "admission-details.html": "{% url 'pages:admission_details' %}",
    "contact.html": "{% url 'pages:contact' %}",
    "single-blog.html": "{% url 'pages:blog_detail' %}",
    "course-details.html": "{% url 'pages:course_detail' %}",
}

FILE_MAP = [
    ("index.html", "home.html"),
    ("about-us.html", "about_us.html"),
    ("courses.html", "courses.html"),
    ("admission-open.html", "admission_open.html"),
    ("admission-details.html", "admission_details.html"),
    ("contact.html", "contact.html"),
    ("course-details.html", "course_details.html"),
    ("single-blog.html", "single_blog.html"),
]


def normalize(text: str) -> str:
    return text.replace("\r\n", "\n")


def extract_main(html: str) -> str:
    html = normalize(html)
    i = html.find(HEADER_END)
    if i < 0:
        raise ValueError("header end not found")
    i += len(HEADER_END)
    j = html.find(FOOTER_START, i)
    if j < 0:
        j = html.find('<footer class="footer-area', i)
    if j < 0:
        raise ValueError("footer start not found")
    return html[i:j].strip()


def extract_after_footer(html: str) -> str | None:
    """Content after footer (e.g. contact modals) before scripts."""
    html = normalize(html)
    fe = "<!--================ End footer Area  =================-->"
    i = html.find(fe)
    if i < 0:
        return None
    i += len(fe)
    j = html.find(SCRIPTS_START, i)
    if j < 0:
        return None
    chunk = html[i:j].strip()
    return chunk if chunk else None


def transform_body_fixed(body: str) -> str:
    for old, new in HREF_MAP.items():
        body = body.replace(f'href="{old}"', f'href="{new}"')

    def static_img(m: re.Match[str]) -> str:
        return 'src="{% static \'img/' + m.group(1) + '\' %}"'

    def static_dl(m: re.Match[str]) -> str:
        return 'href="{% static \'downloads/' + m.group(1) + '\' %}"'

    body = re.sub(r'src="img/([^"]+)"', static_img, body)
    body = re.sub(r'href="downloads/([^"]+)"', static_dl, body)
    return body


def wrap(name: str, body: str, after_footer: str | None = None) -> str:
    lines = [
        "{% extends \"base.html\" %}",
        "{% load static %}",
        "",
        "{% block title %}{{ page_title }}{% endblock %}",
        "",
        "{% block content %}",
        body,
        "{% endblock %}",
    ]
    if after_footer:
        lines.extend(["", "{% block after_footer %}", after_footer, "{% endblock %}"])
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    if not SRC_DIR.is_dir():
        raise SystemExit(f"Source directory not found: {SRC_DIR}")

    for src_name, out_name in FILE_MAP:
        src_path = SRC_DIR / src_name
        raw = src_path.read_text(encoding="utf-8")
        body = transform_body_fixed(extract_main(raw))
        after = extract_after_footer(raw) if src_name == "contact.html" else None
        if after:
            after = transform_body_fixed(after)
        out_path = OUT_DIR / out_name
        out_path.write_text(wrap(out_name, body, after), encoding="utf-8")
        print("Wrote", out_path.name)

    print("Done. Source:", SRC_DIR)


if __name__ == "__main__":
    main()
