from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BOOTSTRAP = """
from pathlib import Path
from unittest.mock import patch
import sys
import tempfile
import pytest

home = Path(sys.argv[1])
home.mkdir(parents=True, exist_ok=True)
temp_root = Path(sys.argv[2])
temp_root.mkdir(parents=True, exist_ok=True)
tempfile.tempdir = str(temp_root)
with patch('pathlib.Path.home', return_value=home):
    raise SystemExit(pytest.main(['tests', '-q', '-p', 'no:cacheprovider']))
"""

def main():
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="tests-", dir=work) as temp:
        for name in ("buaa-classroom-summarizer", "obsidian-course-vault", "open-book-exam-kit"):
            print(f"Running tests: {name}", flush=True)
            result = subprocess.run(
                [sys.executable, "-c", BOOTSTRAP, str(Path(temp) / name / "home"),
                 str(Path(temp) / name / "tmp")],
                cwd=ROOT / "skills" / name,
            )
            if result.returncode:
                return result.returncode
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
