import importlib.util
import sys
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "extract_buaa_spoc_files.py"
SPEC = importlib.util.spec_from_file_location("extract_buaa_spoc_files", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def test_normalize_term() -> None:
    assert MODULE.normalize_term("2026-20271") == "2026-2027-1"
    assert MODULE.normalize_term("_2026-20271_") == "2026-2027-1"
    assert MODULE.normalize_term("2026-2027-1") == "2026-2027-1"


def test_build_spoc_course_keys_matches_bioinformatics() -> None:
    keys = MODULE.build_spoc_course_keys(
        "2026-20271",
        "202620271B100031047001",
        ["10723", "10253", "10724"],
    )
    assert keys[0] == "2026-2027-1-B100031047-10253-10723-107241"
    assert len(keys) == len(set(keys))


def test_course_identity_from_sub_info() -> None:
    identity = MODULE.course_identity_from_sub_info(
        {
            "course_title": "生物信息学",
            "course_id": "151134",
            "sub_id": "5933154",
            "sub_title": "第1周星期1第3,4节",
            "start_at": "1788745800",
            "bind_id": "202620271B100031047001121CDkcml",
            "teachers": {
                "0": {"username": "10723"},
                "1": {"username": "10253"},
                "2": {"username": "10724"},
            },
        }
    )
    assert identity["term"] == "2026-2027-1"
    assert identity["course_code"] == "B100031047001"
    assert identity["teacher_ids"] == ["10253", "10723", "10724"]


def test_build_spoc_files_url() -> None:
    key = "2026-2027-1-B100031047-10253-10723-107241"
    url = MODULE.build_spoc_files_url(key)
    assert url.startswith("https://spoc.buaa.edu.cn/spocnew/")
    assert f"/coursecenter/{key}/kcfiles/{key}kcwj" in url
    assert "sflx=2" in url


def test_flatten_day_courses_keeps_section() -> None:
    courses = MODULE.flatten_day_courses(
        {"list": {"1": {"section": "上午", "course": [{"title": "生物信息学"}]}}}
    )
    assert courses == [{"title": "生物信息学", "day_section": "上午"}]
