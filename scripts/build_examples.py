"""Recreate the interactive examples from the original story and its hand-checked links."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "skills" / "page-for-page"
sys.path.insert(0, str(BASE / "scripts"))
import marks  # noqa: E402

READER = BASE / "scripts" / "reader.py"
BOOK = ROOT / "examples" / "after-dark.md"
MARKS = ROOT / "examples" / "alignments.json"


def run(*args):
    result = subprocess.run([sys.executable, "-B", str(READER), *map(str, args)],
                            capture_output=True, text=True, encoding="utf-8",
                            env={**os.environ, "PYTHONUTF8": "1"})
    if result.returncode:
        raise ValueError(result.stdout + result.stderr)
    return result.stdout


def write_lines(path, rows):
    path.write_bytes("".join(f"{i}\t{row}\n" for i, row in enumerate(rows, 1)).encode("utf-8"))


def build(lang, aligned, source=BOOK):
    with tempfile.TemporaryDirectory() as folder:
        dest = Path(folder) / ("after-dark-" + lang)
        run("open", source, "--from", "en", "--to", lang, "--out", dest)
        book = json.loads((dest / "book.json").read_text(encoding="utf-8"))
        if len(book["order"]) != len(aligned) or len(book["parts"]) != 1:
            raise ValueError("The source sentences have changed")
        run("show", dest, 1)
        for (block, sentence), line in zip(book["order"], aligned):
            b = book["blocks"][block]
            src = b["src"][slice(*b["s"][sentence])]
            _, links, missing = marks.read(line, src)
            if not links or missing:
                raise ValueError((lang, src, line, missing))
        write_lines(dest / "translation" / "01.txt", map(marks.strip, aligned))
        run("pairs", dest, 1)
        write_lines(dest / "marks" / "01.txt", aligned)
        result = run("build", dest, 1)
        data = (dest / (dest.name + ".html")).read_bytes()
        data = data.replace(b"\r\n", b"\n")
        print(lang, result.splitlines()[0])
        return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report stale readers without writing")
    parser.add_argument("--output", type=Path, default=ROOT / "docs" / "read")
    parser.add_argument("--pdf", action="store_true", help="build the additional PDF editions (requires Pillow and pypdfium2)")
    args = parser.parse_args()
    source = BOOK.with_suffix(".pdf") if args.pdf else BOOK
    suffix = "-pdf.html" if args.pdf else ".html"
    if not args.check:
        args.output.mkdir(parents=True, exist_ok=True)
    for lang, aligned in json.loads(MARKS.read_text(encoding="utf-8")).items():
        path = args.output / ("after-dark-" + lang + suffix)
        data = build(lang, aligned, source)
        if args.check:
            if not path.is_file() or data != path.read_bytes():
                sys.exit(f"Stale example {path.name}. Run scripts/build_examples.py" + (" --pdf" if args.pdf else ""))
        else:
            path.write_bytes(data)


if __name__ == "__main__":
    main()
