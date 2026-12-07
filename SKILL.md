---
name: ppt-cute
description: Turn Markdown slide blocks into Traditional Chinese or English paper-cut image prompts, then assemble 16:9 slide images into a PPTX with speaker notes.
---

# PPT Cute

1. Read the user's Markdown or use `examples/skill-talk/deck.md` as the input format. Preserve slide order and exact wording.
2. Run `python scripts/build_render_prompt.py INPUT.md -o build/prompts.json`. The output is text only; it does not call an image API.
3. If an image tool is available and the user asks for rendering, generate one 16:9 image per slide; check each image for exact title and label wording. Save as `SLIDE_01.png`, etc. Otherwise return the prompts, or use the included demo images for an offline assembly test.
4. Run `python scripts/make_ppt.py --md INPUT.md --images IMAGE_DIR --output build/deck.pptx`. Report any missing images or text errors. Slide artwork is flattened; speaker notes remain editable.
