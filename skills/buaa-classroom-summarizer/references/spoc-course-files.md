# BUAA SPOC Course Files

## Connection and login

Use `https://spoc.buaa.edu.cn` with the original `/spocnew/...` course path. Default `--proxy-mode direct` bypasses proxy for this browser process only; it does not alter system settings. Known WebVPN SPOC URLs are normalized to this origin in direct mode. Use `--proxy-mode system` when the user's current network requires that route.

The replay login and SPOC login are separate sessions. When a deep link shows an empty course shell with `未发布`, enter the SPOC homepage, complete unified authentication in the visible browser, then return to the course-file URL. Reuse the dedicated persistent profile on later runs; request login again only when expired. Verify the actual course title and file table before accepting a successful connection.

Use this workflow when source PPT, PDF, document, or video files are stored in BUAA SPOC.

Derive the SPOC course key from classroom metadata instead of asking the user to copy a course-files URL:

```powershell
python scripts\extract_buaa_spoc_files.py "<livingroom-url>" --output-dir "<output-dir>" --download-extensions ".ppt,.pptx"
python scripts\extract_buaa_spoc_files.py --day "<YYYY-MM-DD>" --course-title "<course-title>" --output-dir "<output-dir>" --download-extensions ".ppt,.pptx"
```

The helper uses the classroom term, course code, section, and complete teacher list. Use `--spoc-url` only for a nonstandard key. It keeps an isolated persistent browser profile under `.codex/cache`. When login is required, let the user authenticate in the opened browser; never request passwords or verification codes in chat.

Listing is read-only. Download only when requested or when the requested note requires the source file. Keep workflow copies outside the vault unless the user asks to retain them with the course.

## Courseware in the lesson teaching profile

Use the confirmed lesson-level source policy from `teaching-profile.json`. When the teacher, chapter, or lesson format changes, check the current sources before reusing that policy. See the adjacent `obsidian-course-vault/references/teaching-profiles.md` for the profile schema and composable teaching modules.

- `dual-source`: cover relevant courseware definitions, diagrams, problems, and data together with the teacher's explanations and taught scope.
- `lecture-led`: use the teacher's complete explanation as the learning sequence; courseware supports terminology, figures, and context. Preserve explicit assessment boundaries without treating every displayed slide as required examination content.
- `courseware-led`: use the matched original courseware for chapter order, terminology, hierarchy, and coverage; use the transcript to confirm taught pages and add explanations, emphasis, examples, and course affairs.
- Preserve source definitions and complete mechanism/process chains with supported causal explanations.
- Verify version and page identity. Use the classroom PPT stream for a page that differs from the supplied file; retain teacher views for handwriting and equipment.
- Record unavailable materials and evidence limits explicitly. Claims of courseware coverage require actually reading the relevant source pages.

## Complete batch inventory and download recovery

Run `node scripts/spoc_batch.cjs <output-directory> <config.json>` with Node.js 20+ and an installed Playwright runtime. Keep configuration, authenticated browser profiles, raw table responses and downloads outside the skill and repository. The output directory must be beneath an existing `work_root`; its immediate parent must exist. Reuse one browser-profile owner at a time.

Configuration fields:

- `work_root`: existing directory containing prior run folders and their `spoc-all-pages.json` manifests.
- `targets_manifest`: JSON array of verified `{course, url}` entries. Confirm the current term and course identity against course configs before reusing routes. Record courses without a verified route separately.
- `profile_dir`: dedicated authenticated Chromium profile.
- Optional: `browser_channel` (default `chrome`), `playwright_module` (module path), `proxy_mode` (`direct` by default, or `system`), `download_timeout_ms` (default 300000), `exclude_download_names` (array).

Start at the SPOC homepage, then verify the course title, real file table and successful file-list response. For recovery orchestration, `scripts/auth_recovery.cjs` exports `recover(adapter, continuation, report)`: the adapter supplies `open(visible)`, `sleep()` and a session with `closed()`, `check()`, `persist()` and `close()`. Checks return `authenticated`, `login_required` or `permission_denied`; network or table-verification errors throw. A visible login window waits until authentication or window closure, without requiring a chat acknowledgement. Close the profile before invoking the continuation. Run independent sites separately. Authentication verification errors and subsequent `material_check_error` are distinct states.

SPOC may receive an entire file through a page request before emitting a browser download event. Allow the bounded download interval for this preparation stage as well as file saving. A short navigation timeout is not an appropriate download-event timeout. Validate file signatures before accepting downloads, cancel timed-out transfers, and retain per-file errors for retry.

The worker records each table row before attempting a download. One failed transfer becomes `download_status=retry_pending`; remaining rows, pages and courses continue. Match exact filenames and their occurrences within the table. Raw permission fields may contain strings or identifiers.

For eligible files without a row download button, the worker checks the row's enabled checkbox, verifies a single selection, clicks the upper-left 下载 button, then clears the selection. The toolbar returns 课程文件.zip even for one file. The Python helper (`python` on PATH or the executable specified by config field `python`) checks for exactly one matching, nonempty member up to 1 GiB and verifies its CRC. Only the validated original is cached. Empty archives and unexpected contents remain pending. Disabled checkboxes are `selection_unavailable`; use only permitted alternatives. Set `include_videos: true` for explicitly requested MP4 downloads.

`all_pages_checked=true` requires verified page advancement, a stable total and an exact observed-row count. Repeated file IDs can be legitimate table rows; report row count separately from unique material count. Cache reuse requires course URL, file ID, filename, size, upload timestamp and current byte hash to match a complete prior inventory. Store different material identities in separate directories even when names match. Do not use a partial inventory as a complete baseline. A transient page-navigation error receives one retry; persistent errors remain course-specific.

`authenticated_files` describes the verified table. Inspect `pending_downloads`, `selection_unavailable` and `listed_only` independently. Recheck historical `no_row_download_button` rows through the toolbar. Table completion and successful local downloads do not imply vault publication. Keep publication and content-review records separate. Update notes only from verified, source-matched material.

After requested vault publication, verify each destination's SHA-256 and index link. Point cache records at the verified vault originals before removing task-owned download copies. For user-designated downloads, verify every archive member against its published counterpart and preserve unmatched files. Keep provenance, verification results and retry status outside the vault.

Run `node --test tests/spoc_batch.test.cjs tests/auth_recovery.test.cjs` from this component and the repository's `python scripts/run_tests.py`. After a workflow change, exercise authenticated multi-page tables and inspect downloaded bytes and outstanding per-file states before reporting live success.
