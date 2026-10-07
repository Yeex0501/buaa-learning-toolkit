# BUAA SPOC Course Files

## Access and authentication

Use `https://spoc.buaa.edu.cn` with the original `/spocnew/...` course path. The default `--proxy-mode direct` bypasses the proxy for this browser process only. Known WebVPN SPOC URLs are normalized to this origin in direct mode. Use `--proxy-mode system` when the current network requires the system proxy.

Replay and SPOC authentication use separate sessions. When a deep link shows an empty course shell with `未发布`, enter the SPOC homepage, complete unified authentication in the visible browser, then return to the course-file URL. Reuse the dedicated persistent profile while the session is valid. Verify the actual course title and file table before accepting the result.

## Discover and download files

Derive the SPOC course key from classroom metadata:

```powershell
python scripts\extract_buaa_spoc_files.py "<livingroom-url>" --output-dir "<output-dir>" --download-extensions ".ppt,.pptx"
python scripts\extract_buaa_spoc_files.py --day "<YYYY-MM-DD>" --course-title "<course-title>" --output-dir "<output-dir>" --download-extensions ".ppt,.pptx"
```

The helper uses the classroom term, course code, section, and complete teacher list. Use `--spoc-url` for a nonstandard key or when automatic discovery fails. It keeps an isolated persistent browser profile under `.codex/cache`. When login is required, let the user authenticate in the opened browser.

Download files the user requests or those needed for the requested note. Keep workflow copies outside the vault unless the user asks to retain them with the course.

## PPT-primary course mode

The default workflow uses the transcript as the primary source. When the user selects PPT-primary mode or the course config records it:

- Read the original SPOC PPT and use its chapter order, terminology, hierarchy, and definitions.
- Use the transcript to confirm taught pages and add teacher explanations, emphasis, assessment hints, and course affairs.
- Preserve complete mechanism/process chains and supported causal explanations.
- If the original PPT is unavailable, record the source limitation and use the available materials within their evidence scope.
