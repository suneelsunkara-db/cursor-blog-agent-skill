#!/usr/bin/env python3
"""Create a browser preview for a markdown blog.

Usage:
  python3 scripts/preview_blog.py examples/sample-blog.md
  python3 scripts/preview_blog.py examples/sample-blog.md --platform medium
  python3 scripts/preview_blog.py docs/blog/post.md --thumbnail docs/blog/assets/post/header.png

The generated HTML contains pre-rendered Markdown. Mermaid diagrams are
enhanced in the browser when the CDN script is available.
"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path


def slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return cleaned or "blog"


def default_output_path(markdown_path: Path, platform: str) -> Path:
    return markdown_path.parent / "previews" / f"{slugify(markdown_path.stem)}-{platform}.html"


def platform_css(platform: str) -> str:
    widths = {"medium": "760px", "linkedin": "720px", "markdown": "920px"}
    font_sizes = {"medium": "20px", "linkedin": "18px", "markdown": "17px"}
    width = widths.get(platform, widths["markdown"])
    font_size = font_sizes.get(platform, font_sizes["markdown"])

    return f"""
    :root {{
      color-scheme: light;
      --text: #17202a;
      --muted: #5f6b7a;
      --border: #d9dee7;
      --code-bg: #f6f8fa;
      --accent: #1f6feb;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: #f8fafc;
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      line-height: 1.68;
    }}
    .preview-shell {{
      max-width: {width};
      margin: 40px auto;
      background: #fff;
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 48px;
      box-shadow: 0 24px 80px rgba(15, 23, 42, 0.08);
    }}
    .preview-meta {{
      display: flex;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 32px;
      color: var(--muted);
      font-size: 14px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 18px;
    }}
    article {{ font-size: {font_size}; }}
    h1 {{
      font-size: {"44px" if platform == "medium" else "36px"};
      line-height: 1.12;
      letter-spacing: -0.035em;
      margin: 0 0 20px;
    }}
    h2 {{
      font-size: {"30px" if platform == "medium" else "26px"};
      line-height: 1.25;
      letter-spacing: -0.02em;
      margin: 48px 0 16px;
    }}
    h3 {{ font-size: 22px; line-height: 1.3; margin: 34px 0 12px; }}
    p {{ margin: 0 0 20px; }}
    ul, ol {{ padding-left: 1.4em; margin: 0 0 24px; }}
    li {{ margin: 8px 0; }}
    blockquote {{
      margin: 28px 0;
      border-left: 4px solid var(--accent);
      padding: 4px 0 4px 18px;
      color: var(--muted);
      font-style: italic;
    }}
    pre {{
      overflow: auto;
      background: var(--code-bg);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
      font-size: 14px;
      line-height: 1.5;
    }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
      font-size: 0.88em;
      background: var(--code-bg);
      border-radius: 5px;
      padding: 0.15em 0.35em;
    }}
    pre code {{ background: transparent; padding: 0; }}
    .mermaid {{
      background: #fff;
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px;
      margin: 28px 0;
      text-align: center;
    }}
    table {{ width: 100%; border-collapse: collapse; margin: 24px 0; font-size: 0.92em; }}
    th, td {{ border: 1px solid var(--border); padding: 10px; text-align: left; }}
    img {{ max-width: 100%; border-radius: 12px; }}
    .preview-hero {{
      width: 100%;
      aspect-ratio: 1200 / 630;
      object-fit: cover;
      border-radius: 16px;
      border: 1px solid var(--border);
      margin: 0 0 32px;
      display: block;
    }}
    .publish-panel {{
      background: linear-gradient(135deg, #f8fbff 0%, #ffffff 100%);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 20px;
      margin: 0 0 32px;
      box-shadow: 0 12px 36px rgba(15, 23, 42, 0.08);
      font-size: 14px;
      line-height: 1.45;
    }}
    .publish-panel h2 {{ font-size: 22px; margin: 0 0 10px; letter-spacing: -0.01em; }}
    .publish-panel p {{ margin: 0 0 12px; color: var(--muted); }}
    .publish-actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 14px 0; }}
    .publish-actions button {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border: 1px solid var(--border);
      border-radius: 10px;
      background: #f8fafc;
      color: var(--text);
      padding: 9px 10px;
      text-align: center;
      font: 600 13px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      cursor: pointer;
    }}
    .publish-actions button:hover {{ border-color: var(--accent); color: var(--accent); }}
    .copy-status {{ min-height: 18px; color: var(--accent); font-size: 13px; margin-top: 8px; }}
    .publish-note {{ margin: 8px 0 0; color: var(--muted); font-size: 13px; }}
    @media (max-width: 820px) {{
      .preview-shell {{ margin: 0; border-radius: 0; padding: 28px; }}
      h1 {{ font-size: 34px; }}
      h2 {{ font-size: 25px; }}
    }}
    """


def resolve_markdown_asset(url: str, source_path: Path, out_path: Path) -> str:
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url) or url.startswith("#"):
        return url
    resolved = (source_path.parent / url).resolve()
    try:
        return resolved.relative_to(out_path.parent.resolve()).as_posix()
    except ValueError:
        return resolved.as_uri()


def public_url_for_path(path: Path, repo_root: Path, public_base_url: str | None) -> str:
    if not public_base_url:
        return ""
    try:
        relative_path = path.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        return ""
    return f"{public_base_url.rstrip('/')}/{relative_path}"


def render_markdown_image(
    match: re.Match[str],
    source_path: Path,
    out_path: Path,
    public_base_url: str | None,
    repo_root: Path,
) -> str:
    alt = html.unescape(match.group(1))
    url = html.unescape(match.group(2))
    browser_src = resolve_markdown_asset(url, source_path, out_path)
    public_src = ""
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url) and not url.startswith("#"):
        public_src = public_url_for_path(source_path.parent / url, repo_root, public_base_url)
    public_attr = f' data-public-src="{html.escape(public_src)}"' if public_src else ""
    return f'<img src="{html.escape(browser_src)}" alt="{html.escape(alt)}"{public_attr} />'


def render_inline(
    text: str,
    source_path: Path,
    out_path: Path,
    public_base_url: str | None,
    repo_root: Path,
) -> str:
    rendered = html.escape(text)
    rendered = re.sub(
        r"!\[([^\]]*)\]\(([^)]+)\)",
        lambda m: render_markdown_image(m, source_path, out_path, public_base_url, repo_root),
        rendered,
    )
    rendered = re.sub(r"`([^`]+)`", r"<code>\1</code>", rendered)
    rendered = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", rendered)
    rendered = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', rendered)
    rendered = re.sub(r"(?<![\"'=])(https?://[^\s<]+)", r'<a href="\1">\1</a>', rendered)
    return rendered


def markdown_to_html(
    markdown: str,
    source_path: Path,
    out_path: Path,
    public_base_url: str | None,
    repo_root: Path,
) -> str:
    """Render a practical subset of Markdown without external dependencies."""
    lines = markdown.splitlines()
    parts: list[str] = []
    paragraph: list[str] = []
    list_type: str | None = None
    in_code = False
    code_lang = ""
    code_lines: list[str] = []

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            parts.append(
                f"<p>{render_inline(' '.join(paragraph), source_path, out_path, public_base_url, repo_root)}</p>"
            )
            paragraph = []

    def close_list() -> None:
        nonlocal list_type
        if list_type:
            parts.append(f"</{list_type}>")
            list_type = None

    def start_list(tag: str) -> None:
        nonlocal list_type
        if list_type != tag:
            close_list()
            parts.append(f"<{tag}>")
            list_type = tag

    for line in lines:
        stripped = line.strip()

        if in_code:
            if stripped.startswith("```"):
                escaped = html.escape("\n".join(code_lines))
                if code_lang == "mermaid":
                    source_attr = html.escape("\n".join(code_lines), quote=True)
                    parts.append(f'<pre class="mermaid" data-mermaid-source="{source_attr}">{escaped}</pre>')
                else:
                    lang_class = f' class="language-{html.escape(code_lang)}"' if code_lang else ""
                    parts.append(f"<pre><code{lang_class}>{escaped}</code></pre>")
                in_code = False
                code_lang = ""
                code_lines = []
            else:
                code_lines.append(line)
            continue

        if stripped.startswith("```"):
            flush_paragraph()
            close_list()
            in_code = True
            code_lang = stripped.removeprefix("```").strip()
            code_lines = []
            continue

        if not stripped:
            flush_paragraph()
            close_list()
            continue

        heading = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if heading:
            flush_paragraph()
            close_list()
            level = len(heading.group(1))
            text = render_inline(heading.group(2), source_path, out_path, public_base_url, repo_root)
            parts.append(f"<h{level}>{text}</h{level}>")
            continue

        unordered = re.match(r"^[-*]\s+(.+)$", stripped)
        if unordered:
            flush_paragraph()
            start_list("ul")
            parts.append(f"<li>{render_inline(unordered.group(1), source_path, out_path, public_base_url, repo_root)}</li>")
            continue

        ordered = re.match(r"^\d+\.\s+(.+)$", stripped)
        if ordered:
            flush_paragraph()
            start_list("ol")
            parts.append(f"<li>{render_inline(ordered.group(1), source_path, out_path, public_base_url, repo_root)}</li>")
            continue

        quote = re.match(r"^>\s*(.+)$", stripped)
        if quote:
            flush_paragraph()
            close_list()
            parts.append(
                f"<blockquote>{render_inline(quote.group(1), source_path, out_path, public_base_url, repo_root)}</blockquote>"
            )
            continue

        close_list()
        paragraph.append(stripped)

    flush_paragraph()
    close_list()
    if in_code:
        escaped = html.escape("\n".join(code_lines))
        parts.append(f"<pre><code>{escaped}</code></pre>")

    return "\n".join(parts)


def extract_title(markdown: str) -> str:
    for line in markdown.splitlines():
        match = re.match(r"^#\s+(.+)$", line.strip())
        if match:
            return match.group(1)
    return "Blog Preview"


def extract_description(markdown: str) -> str:
    for line in markdown.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and not stripped.startswith("```"):
            return stripped[:220]
    return "Technical blog preview"


def browser_path(path: Path | None, html_path: Path) -> str:
    if path is None:
        return ""
    try:
        return path.resolve().relative_to(html_path.parent.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_uri()


def publish_platform_links() -> str:
    return "\n".join(
        [
            '<button type="button" class="publish-open" data-publish-url="https://medium.com/new-story">Copy and Open Medium</button>',
            '<button type="button" class="publish-open" data-publish-url="https://www.linkedin.com/feed/">Copy and Open LinkedIn</button>',
        ]
    )


def build_html(
    markdown: str,
    platform: str,
    source_path: Path,
    out_path: Path,
    thumbnail_path: Path | None,
    public_base_url: str | None,
    repo_root: Path,
) -> str:
    escaped_source = html.escape(str(source_path))
    escaped_platform = html.escape(platform)
    rendered_article = markdown_to_html(markdown, source_path, out_path, public_base_url, repo_root)
    title = extract_title(markdown)
    description = extract_description(markdown)
    escaped_title = html.escape(title)
    escaped_description = html.escape(description)
    thumbnail_src = browser_path(thumbnail_path, out_path)
    escaped_thumbnail = html.escape(thumbnail_src)
    thumbnail_public_src = public_url_for_path(thumbnail_path, repo_root, public_base_url) if thumbnail_path else ""
    thumbnail_public_attr = f' data-public-src="{html.escape(thumbnail_public_src)}"' if thumbnail_public_src else ""
    hero_html = (
        f'    <img class="preview-hero" src="{escaped_thumbnail}" alt="{escaped_title}"{thumbnail_public_attr} />\n'
        if thumbnail_src else ""
    )
    escaped_markdown = html.escape(markdown)
    publish_links = publish_platform_links()
    image_meta = (
        f'  <meta property="og:image" content="{escaped_thumbnail}" />\n'
        f'  <meta name="twitter:image" content="{escaped_thumbnail}" />\n'
        if thumbnail_src else ""
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escaped_title}</title>
  <meta name="description" content="{escaped_description}" />
  <meta property="og:title" content="{escaped_title}" />
  <meta property="og:description" content="{escaped_description}" />
  <meta property="og:type" content="article" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{escaped_title}" />
  <meta name="twitter:description" content="{escaped_description}" />
{image_meta.rstrip()}
  <style>{platform_css(platform)}</style>
</head>
<body>
  <main class="preview-shell">
    <div class="preview-meta">
      <span>Preview mode: <strong>{escaped_platform}</strong></span>
      <span>{escaped_source}</span>
    </div>
    <section class="publish-panel" aria-label="Publish controls">
      <h2>Publish</h2>
      <p>Review this page, then copy the rich blog draft and open the platform editor in one click. Paste into the editor; Medium or LinkedIn creates the public URL after you publish there.</p>
      <div class="publish-actions">
        {publish_links}
      </div>
      <p class="publish-note">Images are copied using public URLs when <code>--public-base-url</code> is provided.</p>
      <div class="copy-status" id="copy-status"></div>
    </section>
{hero_html.rstrip()}
    <article id="blog-preview">
{rendered_article}
    </article>
  </main>

  <template id="markdown-source">{escaped_markdown}</template>
  <script>
    const article = document.getElementById("blog-preview");
    const status = document.getElementById("copy-status");

    function fallbackCopyRichHtml(htmlValue, textValue) {{
      const container = document.createElement("div");
      container.contentEditable = "true";
      container.style.position = "fixed";
      container.style.left = "-9999px";
      container.style.top = "0";
      container.innerHTML = htmlValue;
      document.body.appendChild(container);

      const range = document.createRange();
      range.selectNodeContents(container);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      const copied = document.execCommand("copy");
      selection.removeAllRanges();
      container.remove();

      if (!copied) {{
        const textArea = document.createElement("textarea");
        textArea.value = textValue;
        textArea.style.position = "fixed";
        textArea.style.left = "-9999px";
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        const textCopied = document.execCommand("copy");
        textArea.remove();
        return textCopied;
      }}

      return copied;
    }}

    function cleanMermaidLabel(value) {{
      return value
        .replace(/<br\\s*\\/?>/gi, " ")
        .replace(/&quot;/g, '"')
        .replace(/&#39;/g, "'")
        .replace(/[`"']/g, "")
        .replace(/\\s+/g, " ")
        .trim();
    }}

    function extractMermaidLabels(source) {{
      const labels = [];
      const seen = new Set();
      const addLabel = (value) => {{
        const label = cleanMermaidLabel(value);
        if (label && !seen.has(label)) {{
          seen.add(label);
          labels.push(label);
        }}
      }};

      source.split(/\\n/).forEach((line) => {{
        const trimmed = line.trim();
        if (!trimmed || /^(graph|flowchart|sequenceDiagram|classDiagram|stateDiagram|subgraph|end|classDef|style|linkStyle)\\b/i.test(trimmed)) {{
          return;
        }}

        const bracketMatches = trimmed.matchAll(/[A-Za-z0-9_-]*\\s*(?:\\[([^\\]]+)\\]|\\(([^)]+)\\)|\\{{([^}}]+)\\}})/g);
        for (const match of bracketMatches) {{
          addLabel(match[1] || match[2] || match[3] || "");
        }}
      }});

      return labels;
    }}

    function mermaidSourceToSummary(source) {{
      const labels = extractMermaidLabels(source);
      const figure = document.createElement("figure");
      const caption = document.createElement("p");
      caption.innerHTML = "<strong>Diagram summary</strong>";
      figure.appendChild(caption);

      if (labels.length) {{
        const list = document.createElement("ol");
        labels.forEach((label) => {{
          const item = document.createElement("li");
          item.textContent = label;
          list.appendChild(item);
        }});
        figure.appendChild(list);
      }} else {{
        const fallback = document.createElement("p");
        fallback.textContent = "See the local preview for the visual diagram.";
        figure.appendChild(fallback);
      }}

      return figure;
    }}

    function articleHtmlForPublishing() {{
      const clone = document.createElement("div");
      const hero = document.querySelector(".preview-hero");
      if (hero) {{
        clone.appendChild(hero.cloneNode(true));
      }}
      clone.appendChild(article.cloneNode(true));
      clone.querySelectorAll("img").forEach((image) => {{
        if (image.dataset.publicSrc) {{
          image.setAttribute("src", image.dataset.publicSrc);
          image.removeAttribute("data-public-src");
        }}
      }});
      clone.querySelectorAll(".mermaid, [data-mermaid-source]").forEach((node) => {{
        const source = node.getAttribute("data-mermaid-source") || node.textContent || "";
        node.replaceWith(mermaidSourceToSummary(source));
      }});
      return {{ html: clone.innerHTML, text: clone.innerText }};
    }}

    async function copyBlogDraft() {{
      const publishContent = articleHtmlForPublishing();
      const htmlValue = publishContent.html;
      const textValue = publishContent.text;

      try {{
        if (navigator.clipboard && window.ClipboardItem) {{
          await navigator.clipboard.write([
            new ClipboardItem({{
              "text/html": new Blob([htmlValue], {{ type: "text/html" }}),
              "text/plain": new Blob([textValue], {{ type: "text/plain" }}),
            }}),
          ]);
          status.textContent = "Blog draft copied with formatting.";
          return true;
        }}
      }} catch (err) {{
        // Local file previews may not have Clipboard API permission.
      }}

      const copied = fallbackCopyRichHtml(htmlValue, textValue);
      status.textContent = copied
        ? "Blog draft copied. Paste it into the platform editor."
        : "Could not copy automatically. Select the article content manually.";
      return copied;
    }}

    document.querySelectorAll("[data-publish-url]").forEach((button) => {{
      button.addEventListener("click", async () => {{
        await copyBlogDraft();
        window.open(button.dataset.publishUrl, "_blank", "noopener");
      }});
    }});
  </script>
  <script type="module">
    try {{
      const {{ default: mermaid }} = await import("https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs");
      mermaid.initialize({{ startOnLoad: false, theme: "default" }});
      await mermaid.run({{ nodes: article.querySelectorAll(".mermaid") }});
    }} catch (err) {{
      console.warn("Mermaid rendering skipped.", err);
    }}
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("markdown", type=Path, help="Markdown blog to preview")
    parser.add_argument("--platform", choices=["markdown", "medium", "linkedin"], default="markdown")
    parser.add_argument("--out", type=Path, help="Output HTML path")
    parser.add_argument("--thumbnail", type=Path, help="Header thumbnail image")
    parser.add_argument("--public-base-url", help="Public raw URL prefix for assets copied into publishing platforms")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd(), help="Repository root for public asset paths")
    args = parser.parse_args()

    markdown_path = args.markdown
    if not markdown_path.exists():
        parser.error(f"Markdown file not found: {markdown_path}")

    markdown = markdown_path.read_text(encoding="utf-8")
    out_path = args.out or default_output_path(markdown_path, args.platform)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    thumbnail_path = args.thumbnail
    if thumbnail_path and not thumbnail_path.exists():
        parser.error(f"Thumbnail file not found: {thumbnail_path}")

    out_path.write_text(
        build_html(markdown, args.platform, markdown_path, out_path, thumbnail_path, args.public_base_url, args.repo_root),
        encoding="utf-8",
    )

    print(f"Preview written: {out_path}")
    print(f"Open in browser: file://{out_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
