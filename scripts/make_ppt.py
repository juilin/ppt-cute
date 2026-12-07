"""Assemble 16:9 PNG or JPEG slide images and Markdown notes into PPTX."""
import argparse
import re
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches
from build_render_prompt import load_deck, QUOTE_RE

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--md", required=True)
    cli.add_argument("--images", required=True)
    cli.add_argument("--output", required=True)
    args = cli.parse_args()
    try:
        slides = load_deck(args.md)
    except ValueError as exc:
        cli.error(str(exc))
    image_dir = Path(args.images)
    if not image_dir.is_dir():
        cli.error(f"Image folder not found: {image_dir}")
    images = {}
    for path in sorted(image_dir.iterdir()):
        match = re.search(r"(?:^|_)SLIDE_(\d+)\.(?:png|jpg|jpeg)$", path.name, re.I)
        if not match or not path.is_file():
            continue
        n = int(match[1])
        if n in images:
            cli.error(f"More than one image for SLIDE {n:02d}")
        images[n] = path
    missing = [n for n, _ in slides if n not in images]
    if missing:
        cli.error("Missing images for: " + ", ".join(str(n) for n in missing))
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(40 / 3), Inches(7.5)
    for n, fields in slides:
        path = images[n]
        # Load now so corrupt or mislabeled source images fail before any file is saved.
        try:
            with Image.open(path) as img:
                if img.format not in {"PNG", "JPEG"}:
                    cli.error(f"{path.name} must contain a PNG or JPEG image")
                if abs(img.width / img.height - 16 / 9) > 0.01:
                    cli.error(f"{path.name} must be 16:9")
                img.load()
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            picture = slide.shapes.add_picture(str(path), 0, 0, width=deck.slide_width, height=deck.slide_height)
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            cli.error(f"Cannot read image {path.name}: {exc}")
        alt = [fields.get("標題"), *QUOTE_RE.findall(fields.get("VISUAL", "")), fields.get("KEY MESSAGE")]
        picture._element.nvPicPr.cNvPr.set("descr", "；".join(dict.fromkeys(x for x in alt if x)))
        if fields.get("SPEAKER"):
            slide.notes_slide.notes_text_frame.text = fields["SPEAKER"]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    deck.save(str(output))

if __name__ == "__main__":
    main()
