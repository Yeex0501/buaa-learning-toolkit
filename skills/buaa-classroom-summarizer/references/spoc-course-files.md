# BUAA SPOC Course Files

## Verified direct route (2026-09-08)

Use `https://spoc.buaa.edu.cn` with the original `/spocnew/...` course path. Default `--proxy-mode direct` bypasses proxy for this browser process only; it does not alter system settings. The previous system-proxy route reset connections while direct access worked. Known WebVPN SPOC URLs are normalized to this origin in direct mode. Use `--proxy-mode system` only when the user's current network requires that route.

The replay login and SPOC login are separate sessions. When a deep link shows an empty course shell with `未发布`, enter the SPOC homepage, complete unified authentication in the visible browser, then return to the course-file URL. Reuse the dedicated persistent profile on later runs; request login again only when expired. A page title or HTTP status alone is not success: verify the actual course title and file table. This route successfully downloaded the Bioinformatics first-chapter PPT; its SHA-256 matched the user-supplied original.

Use this workflow when source PPT, PDF, document, or video files are stored in BUAA SPOC.

Derive the SPOC course key from classroom metadata instead of asking the user to copy a course-files URL:

```powershell
python scripts\extract_buaa_spoc_files.py "<livingroom-url>" --output-dir "<output-dir>" --download-extensions ".ppt,.pptx"
python scripts\extract_buaa_spoc_files.py --day "2026-09-07" --course-title "生物信息学" --output-dir "<output-dir>" --download-extensions ".ppt,.pptx"
```

The helper uses the classroom term, course code, section, and complete teacher list. Use `--spoc-url` only for a nonstandard key. It keeps an isolated persistent browser profile under `.codex/cache`. When login is required, let the user authenticate in the opened browser; never request passwords or verification codes in chat.

Listing is read-only. Download only when requested or when the requested note requires the source file. Keep workflow copies outside the vault unless the user asks to retain them with the course.

## PPT-primary course mode

The default replay workflow remains transcript-primary. If the user selects PPT-primary mode or the course config records it:

- Use the original SPOC PPT for chapter order, terminology, hierarchy, and formal-note coverage.
- Use the transcript to confirm taught pages and add teacher explanations, emphasis, assessment hints, and course affairs.
- Preserve the PPT's definitions and classification language instead of substituting generic textbook wording.
- Keep complete mechanism/process chains and supported causal explanations.
- Do not claim a PPT-primary final note when the original PPT could not be read.
