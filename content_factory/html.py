import html as html_module
import re
from pathlib import Path
from typing import Any

from .writer import ItineraryArtifact

DEFAULT_CSS = """
body {
  margin: 0;
  font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  line-height: 1.6;
  color: #111827;
  background: #f7f8fb;
}

.container {
  max-width: 960px;
  margin: 0 auto;
  padding: 24px;
}

.hero {
  text-align: center;
  margin-bottom: 24px;
}

.hero-image {
  width: 100%;
  height: auto;
  border-radius: 16px;
  box-shadow: 0 20px 50px rgba(15, 23, 42, 0.12);
  margin-top: 16px;
}

.subtitle {
  color: #4b5563;
  margin: 0.5rem 0 0;
}

.content h1,
.content h2,
.content h3,
.content h4 {
  color: #111827;
  margin-top: 1.5rem;
}

.content p,
.content li {
  color: #374151;
}

.content ul {
  list-style: disc inside;
  margin: 0.75rem 0 1.25rem;
  padding: 0;
}

.content li {
  margin: 0.4rem 0;
}

.content a {
  color: #2563eb;
  text-decoration: none;
}

.content a:hover {
  text-decoration: underline;
}

.footer {
  margin-top: 32px;
  color: #6b7280;
  font-size: 0.95rem;
  text-align: center;
}

@media (max-width: 640px) {
  .container {
    padding: 16px;
  }

  .hero h1 {
    font-size: 1.8rem;
  }
}
"""


def _escape_html(text: str) -> str:
    return html_module.escape(text, quote=True)


def _replace_links(text: str) -> str:
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)


def _replace_inline_format(text: str) -> str:
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    return text


def _render_text(text: str) -> str:
    text = _escape_html(text)
    text = _replace_links(text)
    text = _replace_inline_format(text)
    return text


def markdown_to_html(markdown_text: str) -> str:
    lines = [line.rstrip() for line in markdown_text.splitlines()]
    html_parts: list[str] = []
    in_list = False

    for line in lines:
        stripped = line.strip()
        if stripped == "":
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            continue

        if stripped in {"---", "***", "___"}:
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            html_parts.append("<hr />")
            continue

        heading_match = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading_match:
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            level = len(heading_match.group(1))
            content = _render_text(heading_match.group(2))
            html_parts.append(f"<h{level}>{content}</h{level}>")
            continue

        list_match = re.match(r"^-\s+(.*)$", stripped)
        if list_match:
            if not in_list:
                html_parts.append("<ul>")
                in_list = True
            content = _render_text(list_match.group(1))
            html_parts.append(f"<li>{content}</li>")
            continue

        if in_list:
            html_parts.append("</ul>")
            in_list = False

        content = _render_text(stripped)
        html_parts.append(f"<p>{content}</p>")

    if in_list:
        html_parts.append("</ul>")

    return "\n".join(html_parts)


def make_data_uri(image_artifact: dict[str, str]) -> str:
    mime_type = image_artifact.get("image_mime_type", "image/png")
    image_b64 = image_artifact["image_base64"]
    return f"data:{mime_type};base64,{image_b64}"


def compile_itinerary_html(itinerary: ItineraryArtifact, image_artifact: dict[str, str], title: str | None = None) -> str:
    title_text = title or f"{itinerary.brief.destination} Travel Itinerary"
    body_html = markdown_to_html(itinerary.markdown)
    image_uri = make_data_uri(image_artifact)

    html_content = f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />
  <title>{_escape_html(title_text)}</title>
  <style>{DEFAULT_CSS}</style>
</head>
<body>
  <article class=\"container\">
    <header class=\"hero\">
      <h1>{_escape_html(title_text)}</h1>
      <p class=\"subtitle\">A self-contained travel itinerary for {_escape_html(itinerary.brief.destination)}.</p>
      <img class=\"hero-image\" src=\"{image_uri}\" alt=\"Travel feature image\" />
    </header>
    <section class=\"content\">{body_html}</section>
    <footer class=\"footer\">
      <p>Generated itinerary for {_escape_html(itinerary.brief.destination)}. This file is fully portable and works offline.</p>
    </footer>
  </article>
</body>
</html>"""

    return html_content


def save_html_file(path: str, html_content: str) -> None:
    Path(path).write_text(html_content, encoding="utf-8")
