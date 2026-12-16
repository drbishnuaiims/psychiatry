#!/usr/bin/env python3
"""Scan books/<book>/**/*.html and write data/books-data.js"""
import html, json, re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent

# Optional: nicer names for folders that don't convert well
NAMES = {
    "abc-of-epilepsy-bmjbooks": "ABC of Epilepsy",
    "epilepsy-prescriber-guide-to-aed": "Epilepsy Prescriber's Guide to AEDs",
    "nelson-textbook-of-pediatrics": "Nelson Textbook of Pediatrics",
    "oxford-textbook-epilepsy": "Oxford Textbook of Epilepsy",
    "oxford-textbook-headache": "Oxford Textbook of Headache",
    "perioperative-psychiatry": "Perioperative Psychiatry",
    "prescribers-guide-psychiatry": "Prescriber's Guide: Psychiatry",
    "textbook-clinical-pharmacology": "Textbook of Clinical Pharmacology",
}

def pretty(name):
    text = re.sub(r"[-_]+", " ", name).strip()
    return text[:1].upper() + text[1:]

def chapter_title(path):
    text = path.read_text(encoding="utf-8", errors="ignore")
    match = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
    title = " ".join(html.unescape(match.group(1)).split()) if match else ""
    return title or pretty(path.stem)

books = []
for folder in sorted(p for p in (ROOT / "books").iterdir() if p.is_dir()):
    files = sorted(f for f in folder.rglob("*.html") if f.name.lower() != "index.html")
    if files:
        books.append({
            "id": folder.name,
            "title": NAMES.get(folder.name, pretty(folder.name)),
            "chapters": [{"title": chapter_title(f),
                          "file": quote(f.relative_to(ROOT).as_posix())} for f in files],
        })

out = ROOT / "data" / "books-data.js"
out.parent.mkdir(exist_ok=True)
out.write_text("window.BOOKS = " + json.dumps(books, indent=1, ensure_ascii=False) + ";\n", encoding="utf-8")
print(f"{len(books)} books, {sum(len(b['chapters']) for b in books)} chapters -> {out}")
