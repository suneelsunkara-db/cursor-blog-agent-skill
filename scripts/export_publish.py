#!/usr/bin/env python3
"""Export a blog markdown file into a manual publish bundle.

Usage:
  python3 scripts/export_publish.py docs/blog/post.md --platform medium
  python3 scripts/export_publish.py docs/blog/post.md --platform linkedin --thumbnail docs/blog/assets/post/header.png
  python3 scripts/export_publish.py docs/blog/post.md --platform both --canonical-url https://github.com/example/repo

This script does not publish. It prepares files for manual review and publishing.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return cleaned or "blog"


def extract_title(markdown: str) -> str:
    for line in markdown.splitlines():
        match = re.match(r"^#\s+(.+)$", line.strip())
        if match:
            return match.group(1)
    return "Untitled Blog"


def extract_description(markdown: str) -> str:
    for line in markdown.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and not stripped.startswith("```"):
            return stripped[:240]
    return ""


def default_output_root(markdown_path: Path) -> Path:
    return markdown_path.parent / "publish"


def platform_intro(platform: str) -> str:
    if platform == "medium":
        return (
            "<!-- Medium publish copy. Paste into Medium, verify headings, "
            "code blocks, diagrams, links, and images before publishing. -->\n\n"
        )
    if platform == "linkedin":
        return (
            "<!-- LinkedIn publish copy. Consider shortening further if posting as a feed post. "
            "Verify thumbnail, links, and paragraph spacing before publishing. -->\n\n"
        )
    return ""


def write_readme(
    out_dir: Path,
    platform: str,
    title: str,
    thumbnail: str | None,
    canonical_url: str | None,
) -> None:
    checklist = f"""# Manual Publish Checklist

Platform: `{platform}`

Title: {title}

## Before Publishing

- [ ] Open and review `post.md`.
- [ ] Confirm the title and opening are final.
- [ ] Confirm all citations are public hyperlinks.
- [ ] Confirm no internal docs, local paths, tokens, or private URLs are present.
- [ ] Confirm the header thumbnail is correct.
- [ ] Confirm diagrams render or have suitable image replacements.
- [ ] Confirm limitations and human responsibility remain visible.

## Platform Steps

- Medium: paste `post.md` or use the HTML preview copy action, check code blocks and images, then publish manually.
- LinkedIn: paste into an article or post, add the thumbnail/link preview, check paragraph spacing, then publish manually.

## Assets

- Thumbnail: {thumbnail or "not provided"}
- Canonical/source URL: {canonical_url or "not provided"}
"""
    (out_dir / "README.md").write_text(checklist, encoding="utf-8")


def export_platform(
    markdown_path: Path,
    platform: str,
    output_root: Path,
    thumbnail: str | None,
    canonical_url: str | None,
    tags: list[str],
    preview: str | None,
) -> Path:
    markdown = markdown_path.read_text(encoding="utf-8")
    title = extract_title(markdown)
    description = extract_description(markdown)
    slug = slugify(markdown_path.stem)
    out_dir = output_root / platform / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    post = platform_intro(platform) + markdown
    (out_dir / "post.md").write_text(post, encoding="utf-8")

    metadata = {
        "title": title,
        "description": description,
        "platform": platform,
        "source_markdown": str(markdown_path),
        "thumbnail": thumbnail,
        "canonical_url": canonical_url,
        "tags": tags,
        "preview": preview,
        "publish_mode": "manual",
        "status": "draft",
    }
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    write_readme(out_dir, platform, title, thumbnail, canonical_url)
    return out_dir


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("markdown", type=Path, help="Markdown blog to export")
    parser.add_argument("--platform", choices=["medium", "linkedin", "both"], required=True)
    parser.add_argument("--out", type=Path, help="Output root directory")
    parser.add_argument("--thumbnail", help="Header thumbnail path or URL")
    parser.add_argument("--canonical-url", help="Canonical/source URL")
    parser.add_argument("--preview", help="Preview HTML path or URL")
    parser.add_argument("--tag", action="append", default=[], help="Tag to include in metadata; repeatable")
    args = parser.parse_args()

    markdown_path = args.markdown
    if not markdown_path.exists():
        parser.error(f"Markdown file not found: {markdown_path}")

    output_root = args.out or default_output_root(markdown_path)
    platforms = ["medium", "linkedin"] if args.platform == "both" else [args.platform]
    for platform in platforms:
        out_dir = export_platform(
            markdown_path=markdown_path,
            platform=platform,
            output_root=output_root,
            thumbnail=args.thumbnail,
            canonical_url=args.canonical_url,
            tags=args.tag,
            preview=args.preview,
        )
        print(f"Exported {platform} bundle: {out_dir}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
