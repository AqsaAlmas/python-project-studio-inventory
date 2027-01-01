"""Lists every picture in screenshots/ inside README.md. Run: python update_readme_screenshots.py"""
import re
from pathlib import Path

pictures = sorted(p for p in Path("screenshots").glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
if not pictures:
    raise SystemExit("No pictures found in screenshots/. README not changed.")
lines = "\n".join(f"### {p.stem}\n![{p.stem}](screenshots/{p.name.replace(' ', '%20')})\n" for p in pictures)
readme = Path("README.md")
text = re.sub(r"(## Screenshots\n).*?(?=\n## )", lambda m: m[1] + lines, readme.read_text(encoding="utf-8"), flags=re.S)
readme.write_text(text, encoding="utf-8")
print(f"Added {len(pictures)} screenshots to README.md")
