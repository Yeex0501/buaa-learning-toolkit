"""Resolve a candidate inventory URL from an explicitly selected course."""
import re
from urllib.parse import parse_qs, urlsplit


def classroom_pair(value):
    if not isinstance(value, str):
        return None
    try:
        url = urlsplit(value)
        if url.scheme != "https" or url.netloc.lower() != "classroom.msa.buaa.edu.cn":
            return None
        if url.path.rstrip("/") not in {"/livingroom", "/coursedetail"}:
            return None
        params = parse_qs(url.query, keep_blank_values=True)
    except ValueError:
        return None
    ids = params.get("course_id", [])
    tenants = params.get("tenant_code", ["21"])
    if len(ids) != 1 or len(tenants) != 1:
        return None
    if all(re.fullmatch(r"[0-9]+", s) for s in (ids[0], tenants[0])):
        return ids[0], tenants[0]
    return None


def course_candidate(config):
    """Return only routing parameters. A candidate still needs platform confirmation."""
    page = config.get("course_page_url")
    links = config.get("replay_urls") or []
    if isinstance(links, dict):
        links = list(links.values())
    if isinstance(links, str):
        links = [links]
    if not isinstance(links, list):
        return {"status": "check_config"}
    if page and not classroom_pair(page):
        return {"status": "check_config"}
    pairs = {pair for link in [page, *links] if (pair := classroom_pair(link))}
    if not pairs:
        return {"status": "need_source"}
    if len(pairs) != 1:
        return {"status": "check_identity"}
    course_id, tenant = pairs.pop()
    if config.get("course_id") and str(config["course_id"]).strip() != course_id:
        return {"status": "check_identity"}
    return {
        "status": "candidate",
        "url": f"https://classroom.msa.buaa.edu.cn/coursedetail?course_id={course_id}&tenant_code={tenant}",
    }
