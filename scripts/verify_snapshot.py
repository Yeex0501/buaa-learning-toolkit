from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]

def main():
    snapshot = json.loads((ROOT / "docs/source-snapshot.json").read_text(encoding="utf-8-sig"))
    mismatches = []
    for entry in snapshot["files"]:
        path = ROOT / entry["path"]
        expected = entry["normalized_sha256"]
        if not path.is_file():
            mismatches.append(entry["path"])
            continue
        content = path.read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(content).hexdigest() != expected:
            mismatches.append(entry["path"])
    for path in mismatches:
        print(f"Changed from source snapshot: {path}")
    print(f"Source files: {len(snapshot['files'])}; differences: {len(mismatches)}")
    return bool(mismatches)

if __name__ == "__main__":
    raise SystemExit(main())
