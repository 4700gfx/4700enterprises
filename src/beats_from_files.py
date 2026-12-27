"""Add beats to beats/beats.csv from audio files, so the catalog fills itself.

1. Name each preview file like this (dashes with spaces around them):
       Title - Producer - BPM - Key - Genre.mp3
   e.g. "Midnight Run - Blackmon Don - 142 - F minor - Trap.mp3"
2. Put the files in beats/previews/
3. Run:  python3 src/beats_from_files.py
Each new file gets the next code (B-001, B-002, ...), is renamed to that code,
and gets a row in beats/beats.csv with status "live". Length is read from WAV files;
for MP3 it is left blank unless the mutagen library is installed.
Edit the CSV afterwards (in Google Sheets, Excel or Numbers) to fix anything,
mark one beat featured, or set status to "hidden" to take a beat off the store.
"""
import csv, pathlib, re, sys, wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV = ROOT / "beats" / "beats.csv"
DIR = ROOT / "beats" / "previews"
FIELDS = ["code", "title", "producer", "bpm", "key", "genre", "length", "featured", "status"]
AUDIO = {".mp3", ".wav", ".m4a"}


def length_of(p):
    try:
        if p.suffix.lower() == ".wav":
            with wave.open(str(p)) as w:
                s = w.getnframes() / w.getframerate()
        else:
            import mutagen  # optional
            s = mutagen.File(str(p)).info.length
        return f"{int(s // 60)}:{int(s % 60):02d}"
    except Exception:
        return ""


def main():
    rows = list(csv.DictReader(CSV.open(newline="", encoding="utf-8"))) if CSV.exists() else []
    rows = [r for r in rows if r.get("status") != "example"]
    used = [int(m.group(1)) for r in rows if (m := re.match(r"B-(\d+)$", r["code"]))]
    n = max(used, default=0)
    added = []
    for p in sorted(DIR.iterdir()):
        if p.suffix.lower() not in AUDIO or re.match(r"B-\d+$", p.stem):
            continue
        parts = [x.strip() for x in p.stem.split(" - ")]
        if len(parts) != 5 or not parts[2].isdigit():
            print("skipped (name it Title - Producer - BPM - Key - Genre):", p.name)
            continue
        n += 1
        code = f"B-{n:03d}"
        title, producer, bpm, key, genre = parts
        dest = p.with_name(code + p.suffix.lower())
        p.rename(dest)
        rows.append({"code": code, "title": title, "producer": producer, "bpm": bpm, "key": key,
                     "genre": genre, "length": length_of(dest), "featured": "no", "status": "live"})
        added.append(f"{code}  {title} ({producer})")
    with CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"added {len(added)} beat(s)")
    for a in added:
        print("  " + a)


if __name__ == "__main__":
    sys.exit(main())
