import importlib.util
from pathlib import Path
from zipfile import ZipFile

import pytest

SPEC = importlib.util.spec_from_file_location(
    "spoc_single_file", Path(__file__).parents[1] / "scripts" / "spoc_single_file.py"
)
helper = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(helper)


@pytest.mark.parametrize("names", [[], ["other.pdf"], ["../a.pdf"], ["a.pdf", "b.pdf"]])
def test_only_one_exact_member_is_accepted(tmp_path, names):
    archive = tmp_path / "bundle.zip"
    with ZipFile(archive, "w") as bundle:
        for name in names:
            bundle.writestr(name, b"data")
    with pytest.raises(ValueError):
        helper.unpack(archive, tmp_path / "a.pdf")
    assert list(tmp_path.iterdir()) == [archive]


def test_selected_file_keeps_original_bytes(tmp_path):
    archive = tmp_path / "bundle.zip"
    dest = tmp_path / "例题.pdf"
    with ZipFile(archive, "w") as bundle:
        bundle.writestr(dest.name, b"%PDF-1.7 example")
    helper.unpack(archive, dest)
    assert dest.read_bytes() == b"%PDF-1.7 example"
    with pytest.raises(FileExistsError):
        helper.unpack(archive, dest)
