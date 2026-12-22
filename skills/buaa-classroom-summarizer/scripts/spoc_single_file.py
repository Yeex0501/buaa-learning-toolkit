"""Validate a single selected SPOC file and stream it to a caller-owned path."""
from pathlib import Path
import shutil
import sys
from zipfile import BadZipFile, ZipFile


def unpack(archive, target):
    with ZipFile(archive) as bundle:
        entries = bundle.infolist()
        if not entries:
            raise ValueError("empty toolbar archive")
        if len(entries) != 1 or entries[0].filename != target.name:
            raise ValueError("unexpected toolbar archive contents")
        entry = entries[0]
        if not 0 < entry.file_size <= 1024**3:
            raise ValueError("invalid toolbar file size")
        # Use the caller's destination only. Reading to EOF verifies the member CRC.
        with bundle.open(entry) as source, target.open("xb") as output:
            shutil.copyfileobj(source, output, length=1024 * 1024)
            if output.tell() != entry.file_size:
                raise ValueError("incomplete toolbar file")


if __name__ == "__main__":
    try:
        unpack(Path(sys.argv[1]), Path(sys.argv[2]))
    except (ValueError, BadZipFile, OSError, RuntimeError) as error:
        sys.exit(str(error))
