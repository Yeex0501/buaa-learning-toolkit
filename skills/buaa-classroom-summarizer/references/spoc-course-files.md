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

## Courseware in the lesson teaching profile

Use the confirmed lesson-level source policy from `teaching-profile.json`. When the teacher, chapter, or lesson format changes, check the current sources before reusing that policy. See the adjacent `obsidian-course-vault/references/teaching-profiles.md` for the profile schema and composable teaching modules.

- `dual-source`: cover relevant courseware definitions, diagrams, problems, and data together with the teacher's explanations and taught scope.
- `lecture-led`: use the teacher's complete explanation as the learning sequence; courseware supports terminology, figures, and context. Preserve explicit assessment boundaries without treating every displayed slide as required examination content.
- `courseware-led`: use the matched original courseware for chapter order, terminology, hierarchy, and coverage; use the transcript to confirm taught pages and add explanations, emphasis, examples, and course affairs.
- Preserve source definitions and complete mechanism/process chains with supported causal explanations.
- Verify version and page identity. Use the classroom PPT stream for a page that differs from the supplied file; retain teacher views for handwriting and equipment.
- Record unavailable materials and evidence limits explicitly. Claims of courseware coverage require actually reading the relevant source pages.
