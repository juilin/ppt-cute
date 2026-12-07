"""Build paper-cut slide prompts from numbered Markdown blocks."""
import argparse
import json
import re
from pathlib import Path

SLIDE_RE = re.compile(r"^#\s*SLIDE\s+(\d+)\s*[｜|].*$", re.MULTILINE)
HEADING_RE = re.compile(r"^#+\s*SLIDE\b.*$", re.MULTILINE)
FIELD_RE = re.compile(r"^(?:【(LAYOUT|VISUAL|SPEAKER|KEY MESSAGE)】|\*\*(標題|Title)\*\*[：:])", re.MULTILINE)
QUOTE_RE = re.compile(r"「([^」]+)」")

def field_name(match):
    # Both language labels represent the same title field.
    return match.group(1) or "標題"

def parse_slides(text: str) -> list[tuple[int, dict[str, str]]]:
    """Split a deck into numbered slides. A heading without a number, such as the template's SLIDE XX, or a field given
    twice would silently fold one slide into another, so both raise ValueError."""
    bad = [(text.count("\n", 0, match.start()) + 1, match.group(0)) for match in HEADING_RE.finditer(text)
           if not SLIDE_RE.fullmatch(match.group(0))]
    if bad:
        raise ValueError("Use a numbered heading like '# SLIDE 05｜... ' or '# SLIDE 05 | ...'; replace any XX with a unique number. "
                         + "; ".join(f"line {line}: {heading}" for line, heading in bad))
    heads = list(SLIDE_RE.finditer(text))
    slides = []
    for i, head in enumerate(heads):
        block = text[head.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        marks = list(FIELD_RE.finditer(block))
        names = [field_name(mark) for mark in marks]
        repeated = sorted({name for name in names if names.count(name) > 1})
        if repeated:
            raise ValueError(f"SLIDE {head.group(1)} has {', '.join(repeated)} more than once")
        fields = {}
        for j, mark in enumerate(marks):
            stop = marks[j + 1].start() if j + 1 < len(marks) else len(block)
            fields[field_name(mark)] = block[mark.end():stop].strip()
        slides.append((int(head.group(1)), fields))
    return slides



def load_deck(path):
    try:
        source = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Cannot read deck {path}: {exc}") from exc
    slides = parse_slides(source)
    ids = [n for n, _ in slides]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("Expected one or more uniquely numbered slides.")
    return slides

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("markdown")
    cli.add_argument("-o", "--output", required=True)
    args = cli.parse_args()
    style = (Path(__file__).resolve().parents[1] / "references" / "paper-cut.md").read_text(encoding="utf-8")
    try:
        slides = load_deck(args.markdown)
    except ValueError as exc:
        cli.error(str(exc))
    items = []
    for number, fields in slides:
        visual = fields.get("VISUAL", "")
        visible = [fields.get("標題", ""), *QUOTE_RE.findall(visual), fields.get("KEY MESSAGE", "")]
        visible = list(dict.fromkeys(x for x in visible if x))
        prompt = "\n\n".join([
            "Create one finished 16:9 slide image. Follow the supplied language and preserve its script; do not translate.",
            style.strip(), "Layout: " + fields.get("LAYOUT", ""), "Illustration: " + visual,
            "Print only these exact strings, once each:\n" + "\n".join("- " + x for x in visible),
            "Do not show slide numbers, instructions, or field labels."
        ])
        items.append({"slide": number, "prompt": prompt})
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"aspect_ratio":"16:9","items":items}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
