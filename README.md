# Atlas du français oral

A static learning laboratory for advanced spoken French, with English, Italian and Spanish comparisons. No paid API or backend is required. Open [Atlas du français oral](https://akalaniz.github.io/atlas-francais-oral/), hosted on GitHub Pages.

## Current build

The supplied workbook has been inspected across all 15 worksheets. It produces 1,437 structured cards, of which 316 are reviewed and enabled for practice, plus an unchanged source library containing 1,722 candidates and 5,482 raw OneNote records. The Google workbook’s **Fr tab is imported** from the authorized XLSX export: 2,847 rows, contributing 2,845 canonical reference entries. Only Fr is included; its cell values are downloadable as CSV. The live site and its Fr source library were verified on 2026-12-05, including desktop/mobile browser QA against the public URL.

The owner explicitly requested publication of original notes, transcripts and spreadsheets, superseding the initial source-privacy restriction. Slang, profanity and explicit wording are preserved. The original workbook is downloadable under Corpus Search → Original source library. Unverified records remain outside the scored quiz bank. No learner progress, Netflix logs or credentials are included in the public build.

## Run locally

Install Python 3.12+ and Node.js 22+. From this folder:

```sh
python -m pip install -r requirements.txt
npm ci
python -m http.server 8765 --bind 127.0.0.1 --directory docs
```

Open `http://127.0.0.1:8765/`. Serve only `docs`, which is the complete deployment artifact. Double-clicking `index.html` cannot load its JSON modules. Application runtime has no external JavaScript dependencies; Playwright is only a development/test dependency.

## Use the laboratory

- Daily Review prioritizes due cards and mixes in a configurable share of new cards. Choose each skill separately; French recognition, listening, written production, oral production and pragmatics have independent schedules.
- Semantic Clusters explores intent and construction axes, including mapped but empty clusters. Population and mastery are separate; 10 reviewed cards is the operational “well-populated” threshold, not a claim of linguistic completeness.
- Quiz Laboratory offers recognition, production, cluster practice, pragmatic situations, listening, oral response, multilingual comparison, weighted exams and construction practice. Exams weight a selected cluster, tier, register and weak performance. Tiers are editorial teaching priorities, not measured usage frequencies.
- Free-text checks normalize case, Unicode composition and punctuation, while keeping meaningful accent differences. Exact reference match rates are not comprehensive measures of linguistic correctness. Natural paraphrases can be self-assessed. A few departure cards demonstrate explicitly reviewed alternative answers; never infer interchangeability from similar wording alone.
- Listening keeps written French hidden until requested. Revealing it first makes the attempt self-assessed. Install a French device voice if none is available. Voice quality varies by browser/OS; text practice remains available.
- Oral production supports manual ratings without a microphone. Optional transcription requires an explicit checkbox and may send audio to the browser provider. It never scores pronunciation.
- Netflix Tracker records time in separate viewing sessions, including sessions with zero discoveries. Add multiple expressions to one session. It measures expressions per hour and a pooled seven-session moving rate; novelty is exact-text novelty, not semantic novelty. Genre and viewing conditions affect comparisons.
- Prepare French Conversation exports 10–20 targets, equivalents, contexts, weak clusters and recent errors as JSON or Markdown. Upload manually to your French ChatGPT Project. The package includes the JSON assessment format for manual import.
- Settings exports/imports progress JSON. Import merges reviews and logs by stable IDs and retains current device preferences. Back up before changing sites, browsers or clearing local storage. Local preview and GitHub Pages have separate browser storage.

Keyboard: Alt+D dashboard; Alt+R daily practice; Alt+S search; Space reveals outside text fields; 1–4 rates a revealed answer. Themes and responsive layouts support desktop and mobile.

## Update the corpus

Keep original input workbooks unchanged. Private source staging and intermediate files are ignored by Git. The public source copies are intentional.

```sh
python scripts/ingest.py French_Huh_Corpus_V3_OneNote.xlsx --inspect-only
python scripts/ingest.py French_Huh_Corpus_V3_OneNote.xlsx
python scripts/build_corpus.py French_Huh_Corpus_V3_OneNote.xlsx
python scripts/validate.py
```

The build copies originals from the source manifest; the positional workbook argument is retained for the initial workflow. After cloning without private intermediates, the published original can rebuild them:

```sh
python scripts/ingest.py docs/sources/primary/French_Huh_Corpus_V3_OneNote.xlsx
python scripts/build_corpus.py docs/sources/primary/French_Huh_Corpus_V3_OneNote.xlsx
```

For another workbook, inspect first and use a stable namespace:

```sh
python scripts/ingest.py private_sources/google.xlsx --inspect-only
python scripts/ingest.py private_sources/google.xlsx --namespace google --mapping config/google-mapping.json
```

Do not guess a mapping before inspecting the actual headers. A mapping is an object keyed by source worksheet name, each containing `sheet` (one supported canonical worksheet) and `columns` (source header → canonical header). Supported layouts are 1000 Phrases, 250 Core Chunks, Semantic Clusters and OneNote Cards. A substantially different layout requires a reviewed adapter. The importer fails on unsupported layouts and missing required columns instead of fabricating data.

For example, an explicitly reviewed mapping for a hypothetical layout would be:

```json
{"Expressions":{"sheet":"Semantic Clusters","columns":{"Identifier":"Card ID","FR":"French","EN":"English baseline","Intent ID":"Cluster ID"}}}
```

IDs hash namespace, worksheet and source identifier, never row position. Retain those identifiers on edits and reordering. Changing namespace or source identifiers is a migration, not an ordinary update. Per-source snapshots allow reimports without removing other sources. Exact linguistic/pragmatic duplicates merge with aliases and full provenance; near duplicates never merge automatically. Similar French forms with different meanings remain distinct and are flagged for review. Near-duplicate detection uses a first-four-character block and similarity ≥0.88; it is a review aid, not exhaustive semantic matching.

Review `private_build/ingestion-report.json` and `private_build/master.json`. Candidate Index is a separate queue. Approve specific inspected cards with:

```sh
python scripts/review.py e-REPLACE_WITH_REAL_ID --reason "Reviewed French, translations, register and context"
```

Re-run ingestion, build and validation after approval. `config/approvals.json` binds approvals to content fingerprints; changes invalidate those approvals. Reviewed source seed labels are respected as supplied. `config/accepted-answers.json` similarly binds explicit alternatives to fingerprints. Missing equivalents stay null. The single C04-10 semantic card remains unreviewed because its supplied Italian equivalent warrants inspection.

Progress is separate from the corpus. Unknown historical IDs remain in backups; active dashboard statistics use current reviewed IDs. Export progress before identity migrations or duplicate consolidation, since historical aliases may require an explicit event-ID migration.

## Scheduling and statistics

The transparent SM-2-inspired variant uses quality 1/3/4/5 for Again/Hard/Good/Easy. Ease updates by `0.1 - (5-q)*(0.08+(5-q)*0.02)`, with floor 1.3. Successful intervals start at 1 and 6 days, then previous interval × updated ease, rounded. Hard multiplies by 0.6 with a one-day floor; Easy multiplies by 1.3 with a four-day minimum. Again resets repetitions and schedules tomorrow. “Mastered” requires three successful repetitions and an interval of at least 21 days with the latest rating Good or Easy. Overall mastery requires recognition, listening, written and oral production. Cluster views let you select the skill. Self-assessment changes scheduling but never invents an objective correct/incorrect result.

Immutable review events replay independently per expression and skill. State is versioned for future migrations. The reusable pure engine lives in `docs/js/engine.js`; French content and rendering are separate. Question objects use a type discriminator, leaving room for future numerical/derivation adapters; physics modules are not implemented.

## Tests and deployment

```sh
python scripts/validate.py
python -m unittest discover -s tests -p 'test_*.py'
npm test
npx playwright install chromium
python scripts/browser_ci.py
```

Browser QA uses a fresh profile, never your existing browser progress. `ATLAS_BROWSER` can select an installed Chromium executable. `ATLAS_URL` selects an already-running server when invoking `node tests/browser.mjs` directly. Automated speech tests simulate availability/errors; actual installed voice quality and microphone permissions still depend on the device.

Push the complete project (excluding ignored private/work folders) to the public GitHub repository's `main` branch. Pages is configured to use GitHub Actions. The included workflow validates JSON, runs ingestion/engine/browser tests and deploys **only `docs`**. No API secrets are needed for Pages. Check the Actions deployment after each update. The public address is https://akalaniz.github.io/atlas-francais-oral/.

Do not use a Pages theme/build step or publish the repository root. Keep project-relative asset URLs. GitHub Pages supports free hosting for public repositories within its service limits. Native speech features have no mandatory application API fees.

## Source refresh and hosting

Google-source import is complete for the requested Fr tab, using the supplied XLSX export. This is a snapshot, not automatic Google Sheets synchronization. GitHub publication is configured; updates pushed to main trigger validation and deployment. Practice progress remains in each browser and can be backed up through Settings.


## Refresh the Fr source

```sh
python scripts/ingest.py "private_sources/Italian Verbs.xlsx" --namespace google-fr --fr-tab
python scripts/build_corpus.py French_Huh_Corpus_V3_OneNote.xlsx
python scripts/validate.py
```

The Fr adapter checks the actual Sp/Pt/It/En headers, reads only Fr, preserves all cells in the source library and keeps new entries outside scored quizzes pending review. Do not use a generic mapping or publish the entire multi-tab workbook for this source.
