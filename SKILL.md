---
name: blog-agent
description: Creates grounded technical blogs with clear outlines, step-by-step narratives, diagrams, code-snippet guidance, platform formatting for Medium/LinkedIn/Markdown, and editorial quality checks. Use when writing, revising, outlining, previewing, or preparing technical/product blogs for publication.
---

# Blog Agent

Use this skill to turn a rough blog request into a clear, grounded, maintainable technical post. Keep claims tied to source material and make the reader journey explicit.

## Defaults

- Default voice: professional, grounded, concise, technically credible, reflective.
- Default platform: `--platform markdown`.
- Default length: `--length standard`.
- Default diagram mode: `--diagram source`.
- Default preview mode: `--preview web`.
- Default visual mode: Mermaid for flows and Lucid-style diagrams for critical architecture.
- Default constraints: no hype, no unsupported comparisons, no pricing claims, no commercial tone unless requested.

## Platform Flags

Recognize these flags in user requests:

- `--platform markdown`: repo-native markdown with Mermaid blocks, technical headings, and asset links.
- `--platform medium`: polished long-form article with title, subtitle, scannable headings, short paragraphs, diagrams or image assets, trade-offs, and a reflective close.
- `--platform linkedin`: concise professional post or article with a sharp hook, shorter paragraphs, fewer sections, minimal code, no markdown tables, and a thoughtful closing question or takeaway.
- `--length short|standard|deep`: target roughly 600-900, 1,000-1,600, or 1,800-2,500 words.
- `--diagram source|preview|svg`: keep Mermaid source, generate preview assets, or render SVG when local Mermaid rendering works.
- `--visual mermaid|lucid-style|mixed`: choose diagram style. Default: `mixed`.
- `--thumbnail generate|provided|none`: create, use, or skip a blog header thumbnail. Default: `generate` for Medium/LinkedIn, `none` for repo markdown unless requested.
- `--preview web|none`: generate or skip a browser preview page.
- `--publish none|medium|linkedin|both`: prepare publish artifacts. Default: `none`.

If no platform is provided, write for repo markdown.

## Workflow

1. Clarify only missing essentials:
   - Topic, audience, platform, length, diagram mode, sources, constraints, and desired editorial principles.

2. Ground before drafting:
   - Read relevant docs, code, PRDs, schemas, API routes, UI components, or user-provided sources.
   - Separate shipped behavior, planned behavior, and aspiration.
   - Do not invent capabilities, metrics, customer proof, or benchmarks.
   - Extract literal product/code terms, then translate them for unfamiliar readers.
   - Build a citation plan: public GitHub/docs links may be cited; private docs and local paths are grounding only.

3. Outline first:
   - Generate 8-12 title options before choosing one.
   - Recommend the best title and explain the positioning in one sentence.
   - Include opening tension, key highlights, guiding principles, primary diagram, step-by-step approach, architecture/workflow explanation, trade-offs, limitations, and closing takeaway.

4. Draft:
   - Keep paragraphs short.
   - Prefer concrete verbs: build, map, assess, persist, verify, scaffold.
   - Prefer "how it works" over promotional language.
   - Connect implementation details to the reader problem.
   - For each major design choice, include: problem pressure, chosen approach, why it fit, and what it cost.
   - Write headings as reader-facing ideas, not internal checklist labels.
   - When explaining terms in lists, bold the term and keep the explanation plain.

5. Add diagrams:
   - Use Mermaid for workflows, user journeys, state transitions, sequence diagrams, and simple data flows.
   - Use Lucid-style diagrams for critical architecture views: system boundaries, layers, trust zones, data stores, external services, and responsibilities.
   - Keep diagrams readable: usually 5-12 nodes for Mermaid flows and 3-6 grouped zones for architecture.
   - Use reader-facing labels. Avoid unexplained internal terms.
   - Make every diagram path intentional. Branches should rejoin, loop back, or be labeled as terminal outputs.
   - For rendered assets, run `scripts/render_mermaid.py <blog.md>`.
   - If SVG rendering fails or times out, run `scripts/render_mermaid.py <blog.md> --preview-only`.

6. Final review:
   - Check grounding, fairness, bias, non-commercial tone, limitations, diagram usefulness, and platform fit.
   - Add citations only according to Citation Rules.
   - If `--preview web`, run `scripts/preview_blog.py <blog.md> --platform <platform> --thumbnail <image>` when available.
   - If `--publish medium|linkedin|both`, run `scripts/export_publish.py` after preview approval.

## Editorial Principles

- Start with the reader's real tension, not the product.
- Define important terms before using them heavily.
- Use progressive structure: problem -> concept -> architecture/workflow -> trade-offs -> limits.
- Include "when to use / when not to use" where relevant.
- Anchor abstract architecture in a concrete scenario or example.
- Explain why each technical choice matters to the user.
- Make evaluation, governance, safety, or verification visible when AI systems are involved.
- End with a thoughtful takeaway, not a sales CTA.

## Visual Rules

- Header thumbnail: Medium/LinkedIn-ready blogs should have a 1200x630 header image concept for social sharing.
- Thumbnail style: professional, clean, editorial or architecture-inspired; avoid logos unless provided; avoid fake UI claims; avoid dense text.
- Mermaid diagrams: use for step-by-step flows, user journeys, agent loops, state machines, and sequence diagrams.
- Lucid-style diagrams: use for important architecture diagrams where visual hierarchy matters more than code-like syntax.
- For final Medium/LinkedIn architecture sections, do not leave critical architecture as Mermaid-only. Provide a rendered asset or a Lucid-ready spec.
- Before finalizing a diagram, trace every arrow as a reader. If a branch stops, either connect it back or explain that it is a terminal output.

## Translating Code Terms

Use implementation wording to stay accurate, but do not force unknown readers to decode internal vocabulary.

- First capture the literal code/product term.
- Then explain it in reader language.
- Use the reader-language version in diagrams.
- Use code terms only when they help connect the blog to implementation.

## Code In Blog Rules

Use code only when it makes the design more understandable than prose or diagrams.

Show code when it demonstrates:

- **API contract:** request/response shape, route, or endpoint behavior.
- **Data contract:** schema, typed object, JSON output, or persisted structure.
- **Agent/system contract:** prompt shape, role separation, interface, or structured output requirement.
- **Workflow hinge:** the small function or call that connects two major system parts.
- **Design trade-off:** code that shows why the chosen approach is reliable, testable, or maintainable.

Avoid code when:

- The same idea is clearer as a diagram.
- The snippet is only implementation plumbing.
- The code is long, repetitive, or framework boilerplate.
- It exposes secrets, credentials, private URLs, private data, or misleading pseudo-production values.

Snippet rules:

- Keep snippets short: usually 10-30 lines.
- Use one focused snippet per concept.
- Explain what the snippet shows, why it matters, and what it omits.
- If simplified, label it clearly: "Simplified example".
- If real, cite the public GitHub file link when available.

## Citation Rules

- Public blogs may cite public GitHub repository links, public docs, public papers, and approved public technical blogs.
- Internal docs, private PRDs, local paths, unpublished notes, and private files are grounding sources only. Do not cite them in public posts.
- Public research papers, public technical blogs, and public documentation may be cited only after user approval.
- Prefer a compact `Sources and further reading` section over dense inline citations for Medium/LinkedIn.
- All citations in public posts must be Markdown hyperlinks.
- Never cite private URLs, credentials, customer data, or local filesystem paths.
- Every non-obvious factual claim should be traceable to an approved source or softened.

## Publishing Rules

- Default publish behavior is `--publish none`.
- Never publish directly to Medium or LinkedIn without explicit user approval after preview.
- The HTML preview should expose a simple in-page Publish panel with `Copy and Open Medium` and `Copy and Open LinkedIn` actions.
- A static local preview cannot paste directly into Medium or LinkedIn because browsers block cross-site page control. The preview can copy rich HTML and open the editor; the user still pastes into the opened editor.
- Do not copy Mermaid source blocks directly into Medium or LinkedIn; convert them to readable diagram summaries, rendered image assets, or prose flow lists before placing content on the clipboard.
- Images copied into Medium must use public image URLs, not local `file://` paths or data URLs. If public URLs are not available, images may not survive paste.
- Do not store, print, or request publishing tokens in blog artifacts.

## Quality Checklist

Before finalizing, verify:

- The opening names a real problem.
- Key highlights appear near the top.
- The structure is easy to scan.
- Section headings are reader-facing, not mechanical.
- The post explains why the approach was chosen, not just how it was built.
- Important alternatives and trade-offs are visible.
- Diagrams clarify, not decorate.
- Code snippets are necessary, safe, and explained.
- Claims are grounded in sources or implementation.
- Citations follow the approved-source policy.
- Limitations and human responsibility are explicit.
- Future plans, if included, are clearly labeled and do not overclaim.
- Publish artifacts, if requested, are approval-gated and manual by default.
- The post avoids hype, unsupported comparisons, and commercial tone.
- A browser preview was generated unless skipped.
- A header thumbnail is present for Medium/LinkedIn outputs unless skipped.

## Previewing

Create a local webpage before publishing:

```bash
python3 scripts/preview_blog.py examples/sample-blog.md --platform medium
```

With a header thumbnail and public asset base URL:

```bash
python3 scripts/preview_blog.py docs/blog/post.md \
  --platform medium \
  --thumbnail docs/blog/assets/post/header.png \
  --public-base-url https://raw.githubusercontent.com/<owner>/<repo>/main \
  --repo-root "$PWD"
```

## Exporting For Manual Publish

Use `scripts/export_publish.py` after preview approval:

```bash
python3 scripts/export_publish.py docs/blog/post.md \
  --platform medium \
  --thumbnail docs/blog/assets/post/header.png \
  --canonical-url https://github.com/<owner>/<repo>
```
