# PPT Cute

A small Codex Skill for turning numbered Markdown slides into paper-cut image prompts, then assembling slide images into a 16:9 PowerPoint with editable speaker notes. The bundled three-slide Skill Talk is an original demo, not a copy of an existing talk.

**[Download the 3-slide demo PPTX](examples/skill-talk/skill-talk.pptx)** · [View the Markdown source](examples/skill-talk/deck.md) · [Run locally without an API key](#try-it-without-an-api-key)

![Original demo: An AI Skill is a reusable workflow](examples/skill-talk/images/SLIDE_01.png)

## Try it without an API key

Requires Python 3.10 or newer. From the repository root:

```sh
python -m pip install -r requirements.txt
python scripts/build_render_prompt.py examples/skill-talk/deck.md -o build/prompts.json
python scripts/make_ppt.py --md examples/skill-talk/deck.md --images examples/skill-talk/images --output build/skill-talk.pptx
```

The first command after installation writes text prompts. The second assembles the bundled example images locally, so it needs neither Codex nor API credentials. To render a different deck, use an image tool to generate 16:9 images named `SLIDE_01.png`, etc. Only text inside 「」 in `【VISUAL】` is intended to appear as labels. `【SPEAKER】` becomes notes, not image text. Slide art itself is not editable.

For Codex, place this folder in your skills directory and invoke `$ppt-cute`. This public edition supports one style and has no logo overlays, character assets, or OCR.

## License

Apache-2.0. See [LICENSE](LICENSE).
