# Dragon Castle illustrated lesson verification · 29 November 2026

Application `pilot-1.3.0`, Dragon Castle stimulus `stimuli-6-dragon-walkthrough-draft` (Azul remains version 5). The lesson begins with a full play-area orientation in English/Simplified Chinese, four component-area definitions and a face-up/face-down note. Six numbered image cards explain available tiles, identical pairs, mutually exclusive alternatives, placement, mandatory consolidation and immediate shrine building. A complete consolidation score table and countdown/end-game explanation follow. The original trial and quiz items/keys are unchanged.

**30 local tests pass.** New language-specific UI cases check the correct overview file, all six headings and their order, every step illustration, the scoring table and Previous availability. Both orders, strict/quick-review flows, previous-page/draft behavior and hot-module-refresh regression coverage continue to pass. All 19 manifest images were opened/verified and their hashes checked. Seven new images were inspected directly; the action illustration was corrected to place the unbuilt shrine off-grid in supply.

After application commit `40dd917` was pushed, full live sessions passed in English and Simplified Chinese. The hosted API check requires the new Dragon lesson heading and all six steps, fetches every displayed lesson image, and verifies all seven expected image contents against locally prepared Streamlit media bytes. It also checks Azul's correct board media, eleven Previous/forward round trips per language, blank answers, both game handoffs, final debrief and completed-session resume. Results are in `live-verification.json`; no bearer capabilities or cookies are included. This verifies deployed execution/media delivery through the actual Streamlit session API, not a fresh native-browser layout inspection or real external-questionnaire completion.

Primary rules were rechecked against the publisher-linked English rulebook pp.3, 5–7 and 9, including the visual scoring chart. The full-scene artwork is labelled an approximate orientation rather than an exact starting layout/inventory. Reading effort and image exposure between the games still need researcher review before recruitment.

---

# Previous-page navigation verification · 29 November 2026

Added bilingual Previous page / 上一页 and Return to current step / 返回当前步骤 controls. Review uses an in-memory page cursor rather than rewinding the database. Saved responses are displayed read-only, handoffs are not recreated, and revisiting completion does not finalize a second time. The Previous submit button inside task forms keeps unfinished choices in an in-memory draft, restored on return.

**28 local tests pass.** The new English and Simplified Chinese cases verify disabled back navigation at the first activity, product/lesson review, unsaved answer drafts, saved read-only responses, unchanged progress/timing rows, completed handoff review and repeated debrief navigation without data changes.

After application commit `c78f687` and verification guard `7e4195a` were pushed, the actual hosted Streamlit session API passed full flows in both languages. The live check requires Previous on every participant page, exercises it and both return controls throughout the flow, verifies the viewed page changes and returns to the same active step, repeats Previous on the completed session, checks blank-answer continuation, verifies board media and reconnects to the completed session. Both language sessions passed eleven backward/forward round trips. Counts and visited pages are recorded in `live-verification.json`. This is hosted execution verification, not a new native-browser layout inspection.

An initial English session began before the deployment exposed the new controls; its incomplete navigation coverage was rejected. The stricter final check was rerun after the deployed update loaded and passed in both languages.

---

# Deployment failure fix and live verification · 29 November 2026

A user screenshot showed `TypeError` at the callback that passes `quick_review` to `Store.advance`. The failure was reproduced by retaining the previous storage-method signature in Python's imported-module cache while rerunning the updated app. AppTest clean starts had not covered this deployment condition.

`pilot/runtime.py` now fingerprints the application dependency modules and refreshes content, settings, storage and analysis together before app imports when their source changes. This prevents the new callback from calling the old method signature. Unchanged reruns reuse loaded modules. `StaleStep` keeps its exception identity across refreshes. A new regression test deliberately loads the legacy method, starts the app and exercises product, lesson, blank trial and blank quiz callbacks without an exception.

**26 automated tests pass.** The fix was pushed as `a7a3b53`. Two fresh sessions on the actual hosted app, one English and one Simplified Chinese, then reached debrief with every task answer blank and no exceptions. Each loaded its correct language-specific full-board image: fetched hosted media was compared with the locally expected Streamlit-resized/reformatted bytes. Both sessions reconnected through their opaque resume capability and restored completed state. These two sessions happened to use Azul first; both orders are covered separately by the automated tests. See `live-verification.json`.

Native Chrome and in-app-browser control timed out. Live execution was instead verified using the deployed Streamlit WebSocket session API (through its Community Cloud `/~/+/` route) plus HTTP image requests. This verifies actual hosted callback execution, completion, resume and media delivery; it does not claim a fresh browser layout inspection or a real external questionnaire-provider test. Cookies and resume tokens remained in memory and are absent from published evidence.

Repeat the hosted check with `.venv/bin/python research/verify_deployment.py --output /tmp/pilot-live-verification.json`. It refuses to proceed without the test-preview notice. Project AGENTS.md now requires successful deployed execution checks before reporting a website update complete; a successful push and local tests alone are insufficient.

---

# Full-board orientation update · 29 November 2026

App `pilot-1.2.1`, stimulus `stimuli-5-bilingual-board-draft`. Azul now begins with a full, uncropped colored-side player-board rendering and three area definitions covering location, purpose and an example. English and Simplified Chinese image variants are selected by participant language; the score track is identified separately. The existing move walkthrough follows. Temporary quick review and the no-break flow are retained.

All **25 tests pass**, including two new UI cases verifying the language-specific board filename, all three glossary headings and placement before move examples. Final images were visually checked for board geometry, region labels and floor penalties. Native Chrome was not rechecked for this update; this evidence consists of image inspection and automated Streamlit UI tests.

---

# Verification update · 29 November 2026

Version `pilot-1.2.0` / `external-survey-no-break-2` / `stimuli-4-azul-walkthrough-draft`. The timed break is removed. Quick review is enabled by default in preview only; all trial/quiz items may be blank or partial. Missing items are not imputed, partial accuracy stays NULL, and skipped item codes are logged. Collection rejects quick review and strict preview can be restored with `PILOT_QUICK_REVIEW=false`.

The updated suite passes **23 tests** in 4.33 seconds, including both bilingual complete strict sessions, both all-blank quick-review game orders through debrief, immediate first-handoff to second-product transition, partial-answer accounting, invalid options and server rejection of quick review for collection records. Machine-readable results are in `test-results.xml`. The environment remains as recorded in `test-environment.json`.

Azul has five visual teaching cards including four newly generated before/after images. Generated outputs were visually checked for counts and transitions; the official English rules were rechecked for drafting, right-to-left placement, overflow, wall transfer timing and scoring. Captions flag simplified board fragments. Historical text-length matching is no longer claimed. Fresh native-Chrome inspection was attempted but timed out; browser screenshots below are historical, not evidence of this release. Automated Streamlit rendering and the generated images were checked.

---

## Historical verification · 24–25 November

The following records checks of the earlier build, including its now-removed break. Current behavior and test counts are described above.

# Verification of the pilot website

Verified 24–25 November 2026. This report evaluates website function and stimulus-material preparation, not the dissertation hypotheses or actual stimulus equivalence.

## Automated checks

Command: `.venv/bin/python -m pytest -q --junitxml=docs/test-results.xml`.

The suite contains 19 passing cases. The final isolated environment uses Python 3.11.5, Streamlit 1.55.0, pandas 2.3.3, SciPy 1.17.1 and pytest 8.4.2; the complete run passed in 2.98 seconds. Exact runtime metadata is in `test-environment.json`, with machine-readable results in `test-results.xml`. It covers concurrent balanced assignment, stable assignment/resume after reruns, both complete game orders (English and Simplified Chinese), missing required answers, correct and incorrect scoring, transactional saves, stale/double submissions, finalization, real server-side 90-second enforcement, withdrawal, excluded test records, empty/full CSV export, anonymous export fields, password-protected administration, HTTPS handoff fields, missing-image fallback, material-version mismatch protection, external questionnaire versioning, external CSV join/reverse coding, external descriptive diagnostics and live configuration refresh.

Both full Streamlit AppTest sessions submitted every trial and quiz item through the participant UI. They reached the debrief page in the two assigned orders. For automated speed only, the test fixture moves the filler entry timestamp back by 91 seconds. A separate test proves early continuation is rejected. Browser verification additionally exercised the actual elapsed-time gate.

## Browser and storage checks

- Launched the application on `http://localhost:8502` and inspected the participant pages in native Chrome.
- Completed a full manual Chinese session, Dragon Castle then Azul, including all six trial decisions, all ten comprehension questions, both preview questionnaire handoffs, the neutral break, final submission and debrief.
- Reconciled that manual session against SQLite: completed status, six trial rows and ten quiz rows, with all ten entered quiz answers scored correctly. This walkthrough was on stimulus version 2; the final version 3 replaces the remaining task schematics with the reviewed AI component images. Both final-version orders were then covered by the automated full-flow cases, and the final images were inspected in Chrome and on the hosted deployment.
- Exported the completed manual record into a nine-entry ZIP (eight normalized CSV tables plus manifest). Verified it contained the matching participant row and no resume credential hash. The private QA export is kept in ignored `exports/`, outside Git.
- Checked the participant interface at a desktop width and a responsive 400-pixel viewport. The final build was checked again at 400 pixels after the image and header changes; mobile text, controls and product imagery fit the viewport. Screenshots in the visual summary show the inspected views.
- Browser inspection found retained scroll position between stages and a header overlap. Stage transitions now reset to the heading, and content padding clears the Streamlit header.
- Configuration files are refreshed on reruns without replacing shared material references. A session stops if its assigned material version differs from the configured version, preventing silent mixing of revised stimuli.

## Hosted preview

Published a separate app at https://phd-board-game-pilot.streamlit.app using repository `DramondHuangZJ/Streamlit_Demo`, branch `pilot-study`, file `app.py`, Python 3.12, and explicit preview-mode configuration. The original demo deployments on `main` remain separate.

Observed the hosted bilingual welcome, Dragon Castle product page, AI component lesson and trial. Submitted trial responses and observed advancement into the quiz. This verifies deployed execution and incremental task saving. It does not claim a completed real questionnaire or durable Cloud data storage.

## Material checks

- Located and inspected primary publisher game pages and the official English rules.
- Checked the Dragon Castle consolidation illustration and numerical scoring, beginner setup, permitted picks, placement restrictions and countdown end condition.
- Checked Azul's original colored-wall rules, display drafting, line restrictions, isolated-tile scoring and round-end trigger.
- Each game has six rule sections, two worked examples, three trial decisions and five quiz items. English lesson bodies contain 261 and 269 words respectively.
- Inspected six AI images, each 1536×1024 pixels, against the publisher references and intended scenarios. Checked two-vs-three coin identity, four connected Merchant tiles, exactly two blue/one red/one yellow Azul tiles and one isolated raised wall tile. Files and hashes are listed in `asset-manifest.json`.
- Official rulebook figure captures are available separately as source references. Full source PDFs and original reference photographs are excluded from Git.

## Limits and delegated checks

The website contains no consent, eligibility, demographic or rating questionnaire. The user explicitly moved those to an external platform. Consequently, consent-decline/under-18 termination and all questionnaire validation must be tested on that platform. No website test is presented as proof of those external branches.

The two real questionnaire links, provider export and redirect flow have not been supplied. URL construction, matching keys and return mechanics are tested, but a real-provider end-to-end handoff remains a recruitment requirement. The current continuation is participant-reported, not a signed provider confirmation. Missing links can be bypassed only in preview/test sessions.

The site is not recruitment-ready: researcher/ethics details, translation review, material fidelity/usage review, price treatment, practical equivalence bounds and durable storage remain as listed in `RESEARCHER_CHECKLIST.md`. All preview records are test data and are excluded from analysis exports by default. No real participant data, payment identifiers, password or database file is published to GitHub.

## Deliverable audit

| Requested deliverable | Evidence |
| --- | --- |
| Working Streamlit application | `app.py`, `pilot/`, current local launch and public Cloud preview |
| Exact launch instructions | README.md with the current-machine interpreter, environment setup and command |
| Architecture | README.md plus DATA_DICTIONARY.md |
| Test results | Nineteen passing tests, both complete game orders, test-results.xml and test-environment.json |
| Screenshots or visual summary | VISUAL_SUMMARY.md with selected final screenshots and generated component images |
| Temporary placeholders | RESEARCHER_CHECKLIST.md: external links/version, researcher/ethics fields, price and material/translation approval |
| Research decisions before recruitment | RESEARCHER_CHECKLIST.md: screening/consent on the external platform, fieldwork approvals, scale/content fit, equivalence bounds, prior exposure/exclusion rules, survey-return reconciliation and persistent hosting |
| Real-game material discovery | MATERIALS.md, primary-source rule references in config/games.json, six AI component/product renderings and selected official figure captures |
| Local code and GitHub updates | Standalone local folder, tracked pilot-study branch, completed code updates pushed to origin |

The remaining pre-recruitment decisions are intentionally exposed rather than described as approved. They do not prevent using the preview, testing its tasks or configuring the future external questionnaire links.

## Color contrast

Configured text/background pairs were calculated using WCAG relative luminance. This verifies the specified palette rather than claiming a full accessibility audit.

- Body text: 14.41:1.
- Caption text: 6.13:1.
- Primary button: 6.98:1.
