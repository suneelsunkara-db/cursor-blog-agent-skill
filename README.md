# Cursor Blog Agent Skill

A reusable Cursor Agent Skill for writing grounded technical and product blogs.

The skill helps an agent:

- turn rough requirements into a structured blog outline;
- generate title options before drafting;
- ground claims in docs, code, and approved public sources;
- explain design choices, alternatives, and trade-offs;
- decide when to use code snippets;
- create Mermaid workflow diagrams and Lucid-style architecture specs;
- generate local browser previews for Medium, LinkedIn, and Markdown;
- prepare manual publish bundles.

## Install

Install as a personal Cursor skill available across projects:

```bash
git clone https://github.com/<owner>/cursor-blog-agent-skill ~/.cursor/skills/blog-agent
```

Install into a single project:

```bash
git submodule add https://github.com/<owner>/cursor-blog-agent-skill .cursor/skills/blog-agent
```

Or copy this folder into:

```text
.cursor/skills/blog-agent/
```

## Usage

Ask Cursor to use the skill:

```text
Use the blog-agent skill to write a grounded technical blog about this project for Medium.
Audience: intermediate developers.
Tone: professional, concise, non-commercial.
Include architecture, trade-offs, diagrams, and limitations.
```

Useful flags:

```text
--platform medium
--platform linkedin
--platform markdown
--length short|standard|deep
--diagram source|preview|svg
--visual mermaid|lucid-style|mixed
--thumbnail generate|provided|none
--publish none|medium|linkedin|both
```

## Preview A Blog

```bash
python3 scripts/preview_blog.py examples/sample-blog.md --platform medium
```

With a thumbnail:

```bash
python3 scripts/preview_blog.py docs/blog/post.md \
  --platform medium \
  --thumbnail docs/blog/assets/post/header.png
```

For Medium copy-paste with images, use public image URLs:

```bash
python3 scripts/preview_blog.py docs/blog/post.md \
  --platform medium \
  --thumbnail docs/blog/assets/post/header.png \
  --public-base-url https://raw.githubusercontent.com/<owner>/<repo>/main \
  --repo-root "$PWD"
```

Then open the generated HTML and click `Copy and Open Medium`.

## Render Mermaid Diagrams

```bash
python3 scripts/render_mermaid.py docs/blog/post.md
```

If Mermaid CLI or Chromium hangs:

```bash
python3 scripts/render_mermaid.py docs/blog/post.md --preview-only
```

## Export Publish Bundle

```bash
python3 scripts/export_publish.py docs/blog/post.md \
  --platform both \
  --thumbnail docs/blog/assets/post/header.png \
  --canonical-url https://github.com/<owner>/<repo>
```

This creates:

```text
docs/blog/publish/<platform>/<slug>/
├── post.md
├── metadata.json
└── README.md
```

## Publishing Notes

This skill intentionally defaults to manual publishing.

- It does not require Medium or LinkedIn tokens.
- It does not auto-publish public posts.
- Browser copy-paste cannot directly control Medium or LinkedIn editors; you still paste into the opened editor.
- Images copied into Medium need public image URLs. Local `file://` images and data URLs are unreliable.

## Skill Design

The main `SKILL.md` is self-contained and intentionally concise. Scripts are optional helpers for previewing, rendering Mermaid diagrams, and preparing publish bundles.

## License

MIT
