#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import parse_qs, urlparse

SPOC_HOST_TOKEN = "77726476706e69737468656265737421e3e74e9f69327d517f468ca88d1b203b"
SPOC_PROFILE = Path.home() / ".codex" / "cache" / "buaa_spoc_browser_profile"
KNOWN_FILE_SUFFIXES = (
    ".ppt", ".pptx", ".pdf", ".doc", ".docx", ".xls", ".xlsx",
    ".zip", ".rar", ".7z", ".mp4", ".txt",
)


def configure_utf8_stdio() -> None:
    for name in ("stdin", "stdout", "stderr"):
        stream = getattr(sys, name, None)
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def load_classroom_helper() -> Any:
    script = Path(__file__).with_name("extract_buaa_classroom.py")
    if not script.exists():
        raise SystemExit(f"Missing sibling helper: {script}")
    spec = importlib.util.spec_from_file_location("buaa_classroom_extract", script)
    if spec is None or spec.loader is None:
        raise SystemExit(f"Could not load sibling helper: {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def normalize_term(value: str) -> str:
    raw = str(value or "").strip().strip("_")
    match = re.fullmatch(r"(20\d{2})-?(20\d{2})-?([12])", raw)
    if match:
        return "-".join(match.groups())
    raise ValueError(f"Unsupported term value: {value!r}")


def split_course_code(value: str) -> tuple[str, int]:
    raw = re.sub(r"[^A-Za-z0-9]", "", str(value or "")).upper()
    match = re.search(r"([A-Z]\d{9})(\d{3})(?:\D.*)?$", raw)
    if not match:
        raise ValueError(f"Could not parse BUAA course code: {value!r}")
    return match.group(1), int(match.group(2))


def teacher_ids(value: Any) -> list[str]:
    entries: Iterable[Any]
    if isinstance(value, dict):
        entries = value.values()
    elif isinstance(value, list):
        entries = value
    else:
        entries = []
    result: list[str] = []
    for item in entries:
        username = str(item.get("username", "") if isinstance(item, dict) else item).strip()
        if username and username not in result:
            result.append(username)
    return sorted(result)


def build_spoc_course_keys(term: str, course_code: str, teachers: Iterable[str]) -> list[str]:
    term = normalize_term(term)
    core, section = split_course_code(course_code)
    ids = sorted({str(item).strip() for item in teachers if str(item).strip()})
    if not ids:
        raise ValueError("At least one teacher username is required to derive the SPOC course key")
    variants = [
        "-".join([*ids[:-1], ids[-1] + str(section)]),
        "-".join([*ids, str(section)]),
        "-".join(ids),
    ]
    keys: list[str] = []
    for suffix in variants:
        key = f"{term}-{core}-{suffix}"
        if key not in keys:
            keys.append(key)
    return keys


def build_spoc_files_url(course_key: str) -> str:
    route = f"/spocnew/mycourse/coursecenter/{course_key}/kcfiles/{course_key}kcwj"
    return f"https://spoc.buaa.edu.cn{route}?sflx=2&rouType&isZjDhl"


def parse_livingroom_ids(url: str) -> tuple[str, str]:
    query = parse_qs(urlparse(url).query)
    course_id = query.get("course_id", [""])[0]
    sub_id = query.get("sub_id", [""])[0]
    if not course_id or not sub_id:
        raise ValueError("Livingroom URL must contain course_id and sub_id")
    return course_id, sub_id


def course_identity_from_sub_info(data: dict[str, Any]) -> dict[str, Any]:
    bind_id = str(data.get("bind_id", ""))
    code_match = re.search(r"20\d{7}([A-Za-z]\d{12})", bind_id)
    term_match = re.search(r"(20\d{7})[A-Za-z]", bind_id)
    if not code_match or not term_match:
        raise ValueError("Replay metadata does not expose a parseable bind_id course code")
    return {
        "course_title": str(data.get("course_title", "")).strip(),
        "course_id": str(data.get("course_id", "")).strip(),
        "sub_id": str(data.get("sub_id", "")).strip(),
        "sub_title": str(data.get("sub_title", "")).strip(),
        "start_at": int(data.get("start_at") or 0),
        "term": normalize_term(term_match.group(1)),
        "course_code": code_match.group(1).upper(),
        "teacher_ids": teacher_ids(data.get("teachers")),
    }


def flatten_day_courses(payload: dict[str, Any]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for section in (payload.get("list") or {}).values():
        if not isinstance(section, dict):
            continue
        for course in section.get("course") or []:
            if isinstance(course, dict):
                item = dict(course)
                item["day_section"] = str(section.get("section", ""))
                result.append(item)
    return result


def course_identity_from_day_item(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "course_title": str(item.get("title", "")).strip(),
        "course_id": str(item.get("course_id") or item.get("id") or "").strip(),
        "sub_id": str(item.get("sub_id", "")).strip(),
        "sub_title": str(item.get("sub_title", "")).strip(),
        "start_at": int(item.get("course_begin") or 0),
        "term": normalize_term(str(item.get("term_name", ""))),
        "course_code": str(item.get("course_code", "")).upper(),
        "teacher_ids": teacher_ids(item.get("teachers")),
        "day_section": str(item.get("day_section", "")),
    }


def discover_identity(args: argparse.Namespace) -> dict[str, Any]:
    helper = load_classroom_helper()
    referer = args.source or "https://classroom.msa.buaa.edu.cn/"
    session = helper.build_session(
        referer,
        allow_runtime_auth=args.browser_runtime_auth,
        runtime_login_timeout=args.login_timeout,
        browser_channel=args.browser_channel,
    )
    if args.day:
        payload = helper.fetch_json(
            session,
            "https://classroom.msa.buaa.edu.cn/courseapi/v2/course-live/get-my-course-day",
            params={"day": args.day},
        )
        courses = flatten_day_courses(payload)
        matches = [item for item in courses if str(item.get("title", "")).strip() == args.course_title.strip()]
        if len(matches) != 1:
            labels = [f"{item.get('title')} ({item.get('day_section')}, {item.get('sub_title')})" for item in courses]
            raise SystemExit(
                f"Expected one course named {args.course_title!r} on {args.day}; found {len(matches)}. Available: {labels}"
            )
        return course_identity_from_day_item(matches[0])
    if not args.source or "/livingroom" not in urlparse(args.source).path:
        raise SystemExit("Pass a BUAA livingroom URL, or use --day with --course-title")
    course_id, sub_id = parse_livingroom_ids(args.source)
    payload = helper.fetch_json(
        session,
        "https://classroom.msa.buaa.edu.cn/courseapi/v3/portal-home-setting/get-sub-info",
        params={"course_id": course_id, "sub_id": sub_id},
    )
    data = payload.get("data") or {}
    if not isinstance(data, dict):
        raise SystemExit("BUAA replay metadata returned no usable data")
    return course_identity_from_sub_info(data)


@dataclass
class CourseFile:
    filename: str
    category: str
    directory: str
    size: str
    uploaded_at: str
    row_index: int
    downloadable: bool
    downloaded_path: str = ""
    download_error: str = ""


def row_to_file(row: Any, row_index: int) -> CourseFile | None:
    cells = [text.strip() for text in row.locator("td").all_inner_texts()]
    if not cells:
        cells = [text.strip() for text in row.inner_text().splitlines() if text.strip()]
    if not cells:
        return None
    filename = next((part for part in cells if part.lower().endswith(KNOWN_FILE_SUFFIXES)), "")
    if not filename:
        return None
    selector = "[class*='download'],[class*='Download'],[class*='xiazai'],[title*='下载'],[aria-label*='下载']"
    nonempty = [part for part in cells if part]
    return CourseFile(
        filename=filename,
        category=nonempty[1] if len(nonempty) > 1 else "",
        directory=nonempty[2] if len(nonempty) > 2 else "",
        size=nonempty[-2] if len(nonempty) > 2 else "",
        uploaded_at=nonempty[-1] if len(nonempty) > 1 else "",
        row_index=row_index,
        downloadable=row.locator(selector).count() > 0,
    )


def safe_filename(value: str) -> str:
    return re.sub(r'[<>:"/\\|?*]+', "_", value).strip(" .") or "course-file"


def extension_filter(value: str) -> set[str]:
    result: set[str] = set()
    for item in str(value or "").split(","):
        item = item.strip().lower()
        if item:
            result.add(item if item.startswith(".") else f".{item}")
    return result


def should_download(item: CourseFile, args: argparse.Namespace) -> bool:
    if args.list_only:
        return False
    suffixes = extension_filter(args.download_extensions)
    if suffixes and Path(item.filename).suffix.lower() not in suffixes:
        return False
    if args.download_pattern and not re.search(args.download_pattern, item.filename, re.IGNORECASE):
        return False
    return bool(suffixes or args.download_pattern)


def browser_channel_candidates(value: str) -> list[str]:
    return ["msedge", "chrome"] if value == "auto" else [value]


def navigate_course_files(page: Any, url: str, expected_title: str = "") -> bool:
    """Load a course via its center before opening the asynchronously populated file tab."""
    if "/kcfiles/" not in url:
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        return False
    page.goto(url.split("/kcfiles/")[0], wait_until="domcontentloaded", timeout=60000)
    try:
        page.get_by_text("课程内容", exact=True).wait_for(state="visible", timeout=15000)
        if expected_title:
            page.wait_for_function("title => document.body.innerText.includes(title)", arg=expected_title, timeout=15000)
        page.get_by_text("课程内容", exact=True).click()
        with page.expect_response(lambda response: "/kcwj/queryListPageXs" in response.url, timeout=30000) as pending:
            page.get_by_text("课程文件", exact=True).click()
        response = pending.value
        payload = response.json()
        if response.status != 200 or str(payload.get("code")) != "200":
            return False
        page.get_by_text("文件名", exact=True).wait_for(state="visible", timeout=10000)
        page.wait_for_timeout(1000)
        return True
    except Exception:
        # The existing authentication loop handles a login redirect or a course shell.
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        return False


def open_course_files(args: argparse.Namespace, urls: list[str], identity: dict[str, Any]) -> dict[str, Any]:
    try:
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit("Playwright is required for SPOC course-file extraction") from exc
    args.output_dir.mkdir(parents=True, exist_ok=True)
    launch_error = ""
    with sync_playwright() as playwright:
        for channel in browser_channel_candidates(args.browser_channel):
            try:
                context = playwright.chromium.launch_persistent_context(
                    user_data_dir=str(args.profile_dir), channel=channel, headless=args.headless, accept_downloads=True,
                    **({"proxy": {"server": "direct://"}, "args": ["--no-proxy-server"]} if args.proxy_mode == "direct" else {}),
                )
            except Exception as exc:
                launch_error = str(exc)
                continue
            try:
                page = context.pages[0] if context.pages else context.new_page()
                file_root: Any = page
                selected_url = ""
                files: list[CourseFile] = []
                for url in urls:
                    file_api_verified = navigate_course_files(page, url, str(identity.get("course_title", "")))
                    deadline = time.time() + max(30, args.login_timeout)
                    announced_login = False
                    homepage_login_started = False
                    while time.time() < deadline:
                        login_visible = False
                        for candidate in reversed(context.pages):
                            try:
                                title = candidate.title()
                                page_body = candidate.locator("body").inner_text(timeout=5000)
                            except Exception:
                                continue
                            if urlparse(candidate.url).path.rstrip('/') == '/spocnew/jxkj2':
                                file_api_verified = navigate_course_files(candidate, url, str(identity.get("course_title", "")))
                                continue
                            if not homepage_login_started and urlparse(candidate.url).hostname == 'spoc.buaa.edu.cn' and '未发布' in page_body and str(identity.get('course_title', '')) not in page_body:
                                homepage_login_started = True
                                candidate.goto('https://spoc.buaa.edu.cn/', wait_until='domcontentloaded', timeout=60000)
                                continue
                            if "login" in candidate.url.lower() or "统一身份认证" in title or "CAS Login" in title:
                                login_visible = True
                                continue
                            for frame in candidate.frames:
                                try:
                                    frame_body = frame.locator("body").inner_text(timeout=5000)
                                    rows = frame.locator("tr, [role='row'], .el-table__row")
                                    current = [row_to_file(rows.nth(i), i) for i in range(rows.count())]
                                except Exception:
                                    continue
                                files = [item for item in current if item is not None]
                                title_expected = str(identity.get("course_title", ""))
                                title_matches = not title_expected or title_expected in page_body or title_expected in frame_body
                                table_verified = file_api_verified and "文件名" in frame_body
                                if title_matches and (files or table_verified):
                                    page = candidate
                                    file_root = frame
                                    selected_url = candidate.url
                                    break
                            if selected_url:
                                break
                        if selected_url:
                            break
                        if login_visible:
                            if args.headless:
                                raise SystemExit("SPOC login is required. Rerun without --headless and complete login in the opened browser.")
                            if not announced_login:
                                print("Complete BUAA/VPN login in the opened browser; waiting for the course file table...")
                                announced_login = True
                        time.sleep(2)
                    if selected_url:
                        break
                if not selected_url:
                    raise SystemExit("No SPOC file table appeared for the derived course keys. Use --spoc-url once for a nonstandard key.")
                by_name: dict[str, list[CourseFile]] = {}
                for item in files:
                    by_name.setdefault(item.filename, []).append(item)
                selector = "[class*='download'],[class*='Download'],[class*='xiazai'],[title*='下载'],[aria-label*='下载']"
                for same_name in by_name.values():
                    chosen = next((item for item in same_name if item.downloadable), same_name[0])
                    if not should_download(chosen, args):
                        continue
                    rows = file_root.locator("tr, [role='row'], .el-table__row")
                    control = rows.nth(chosen.row_index).locator(selector).first
                    if control.count() == 0:
                        chosen.download_error = "No download control was exposed for this row"
                        continue
                    try:
                        with page.expect_download(timeout=60000) as pending:
                            control.click()
                        download = pending.value
                        destination = args.output_dir / safe_filename(download.suggested_filename or chosen.filename)
                        download.save_as(str(destination))
                        chosen.downloaded_path = str(destination)
                    except PlaywrightTimeoutError:
                        chosen.download_error = "Timed out waiting for a browser download"
                    except Exception as exc:
                        chosen.download_error = str(exc)
                payload = {
                    "status": "ok", "course": identity, "spoc_url": selected_url,
                    "file_api_verified": file_api_verified,
                    "file_table_status": "authenticated_files" if files else "authenticated_empty_file_table",
                    "profile_dir": str(args.profile_dir), "files": [asdict(item) for item in files],
                }
                (args.output_dir / "spoc_course_files.json").write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
                return payload
            finally:
                context.close()
    raise SystemExit(f"Could not launch Edge or Chrome for SPOC extraction: {launch_error}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Discover and optionally download BUAA SPOC course files.")
    parser.add_argument("source", nargs="?", help="BUAA livingroom URL or an explicit SPOC course-files URL")
    parser.add_argument("--day", help="Class date in YYYY-MM-DD format")
    parser.add_argument("--course-title", default="", help="Exact course title used with --day")
    parser.add_argument("--spoc-url", default="", help="Explicit SPOC course-files URL for a nonstandard course key")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--download-extensions", default="", help="Comma-separated extensions, for example .ppt,.pptx")
    parser.add_argument("--download-pattern", default="", help="Regular expression applied to filenames")
    parser.add_argument("--list-only", action="store_true")
    parser.add_argument("--browser-runtime-auth", action="store_true", help="Allow a visible classroom login when discovery auth expired")
    parser.add_argument("--browser-channel", choices=["auto", "msedge", "chrome"], default="auto")
    parser.add_argument("--profile-dir", type=Path, default=SPOC_PROFILE)
    parser.add_argument("--login-timeout", type=int, default=360)
    parser.add_argument("--headless", action="store_true", help="Fail instead of prompting when SPOC login is required")
    parser.add_argument("--proxy-mode", choices=["direct", "system"], default="direct", help="Direct bypasses proxy only for this browser process; system preserves the system proxy")
    args = parser.parse_args()
    if not args.spoc_url and args.source and "/spocnew/" in args.source:
        args.spoc_url = args.source
    vpn_prefix = f"https://d.buaa.edu.cn/https/{SPOC_HOST_TOKEN}"
    if args.spoc_url.startswith(vpn_prefix) and args.proxy_mode == "direct":
        args.spoc_url = "https://spoc.buaa.edu.cn" + args.spoc_url[len(vpn_prefix):]
    if not args.spoc_url and not args.day and not args.source:
        parser.error("pass a livingroom/SPOC URL, or use --day with --course-title")
    if args.day and not args.course_title:
        parser.error("--day requires --course-title")
    return args


def main() -> None:
    configure_utf8_stdio()
    args = parse_args()
    if args.spoc_url:
        identity = {"course_title": args.course_title}
        urls = [args.spoc_url]
    else:
        identity = discover_identity(args)
        keys = build_spoc_course_keys(identity["term"], identity["course_code"], identity["teacher_ids"])
        identity["spoc_course_key_candidates"] = keys
        urls = [build_spoc_files_url(key) for key in keys]
    print(json.dumps(open_course_files(args, urls, identity), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
