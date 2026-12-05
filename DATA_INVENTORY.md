# Source inventory and mapping

The original local workbook was read with openpyxl without modification. All worksheet cells are retained in the authorized public source library. The requested Google workbook Fr tab was subsequently imported from the supplied XLSX export; see the Fr report below.

Source SHA-256: `7d77dc8af7066f81bbc8fec7fd23070a98f512ce875f125a767922b605615686`

| Worksheet | Rows including headers | Columns | Mapping |
|---|---:|---:|---|
| Read Me | 45 | 8 | Preserved reference / metadata; not automatically a quiz bank |
| 1000 Phrases | 1001 | 9 | French phrase → french; Natural English → english; Core chunk → core_chunk |
| 250 Core Chunks | 251 | 9 | Core chunk → french/core_chunk; Natural English → english; Example fields preserved |
| Your 5 Examples | 8 | 8 | Preserved reference / metadata; not automatically a quiz bank |
| Sampling Biases | 13 | 4 | Preserved reference / metadata; not automatically a quiz bank |
| Semantic Clusters | 74 | 12 | French; English baseline; Italian; Spanish; Cluster ID; social/pragmatic fields |
| Pragmatics Lab | 7 | 5 | Six reviewed scenario-specific cards and pragmatic exercises |
| Coverage Map | 47 | 5 | Preserved reference / metadata; not automatically a quiz bank |
| V2 Study Guide | 13 | 2 | Preserved reference / metadata; not automatically a quiz bank |
| V3 Start Here | 16 | 2 | Preserved reference / metadata; not automatically a quiz bank |
| OneNote Cards | 109 | 14 | Four language fields; intent; pragmatics; reviewed source seed status |
| Candidate Index | 1723 | 7 | Preserved reference / metadata; not automatically a quiz bank |
| Source Inventory | 52 | 5 | Preserved reference / metadata; not automatically a quiz bank |
| Raw OneNote | 5483 | 4 | Preserved reference / metadata; not automatically a quiz bank |
| Seed Coverage | 57 | 3 | Preserved reference / metadata; not automatically a quiz bank |

## Actual source headers

**Read Me**: French “Huh?” Corpus — Volume 1

**1000 Phrases**: ID, Core chunk, French phrase, Natural English, Literal cue, Category, Register, Learning tier, Example #

**250 Core Chunks**: ID, Core chunk, Natural English, Literal cue, Category, Register, Learning tier, Example, Example translation

**Your 5 Examples**: #, What you heard/wrote, Recommended French, Natural English, What is happening, Register, Core chunk, Note

**Sampling Biases**: ID, Bias / confound, Working hypothesis, Correction

**Semantic Clusters**: Card ID, Cluster ID, Communicative intent, French, English baseline, Italian, Spanish, Register, Pragmatic force, Social situation, Recognition, Oral recall

**Pragmatics Lab**: French cue, English cue, Scenario, Likely force, Response / alternative

**Coverage Map**: Cluster ID, Communicative intent, Development status, Cards in new bank, Purpose

**V2 Study Guide**: Topic, Method

**V3 Start Here**: Item, Interpretation

**OneNote Cards**: Card ID, Intent cluster, French, English, Italian, Spanish, Register, Pragmatics, Source ID, Original source record, Review state, Recognition, Oral recall, V2 comparison

**Candidate Index**: Candidate ID, Original annotated record, Source IDs, Occurrences, Source type, Extraction cue, Review state

**Source Inventory**: Document ID, File name, Source type, Text records, Embedded media

**Raw OneNote**: Source ID, Document ID, Source type, Original text

**Seed Coverage**: Intent cluster, Curated cards, Next action

## Reconciliation

- Structured input cards: 1437; canonical cards: 1437; reviewed: 316; unreviewed: 1121.
- Exact duplicate merges: 0; near-duplicate candidate pairs: 5; translation/context review flags: 17; rejected structured rows: 0.
- Candidate queue: 1722; raw OneNote records: 5482.
- The 316 practice cards comprise 108 source-reviewed OneNote seeds, 72 semantic cards, 130 construction/example cards and six pragmatic scenarios.
- Italian and Spanish remain null when absent. No missing translations were invented.
- Near duplicates and translation differences are flagged, not automatically discarded. A translation difference can be a valid contextual variant.
- Detailed private reports retain source rows, fingerprints, all review flags and provenance. Public sources retain the originals, including explicit language.
- The supplied workbook reports 31 embedded media items in its upstream Word sources; those media are not transcribed or reconstructed here.

## Validation evidence

Six Python ingestion tests and twelve JavaScript engine/speech tests pass. Browser QA passes all twelve routes at desktop and mobile widths, progress persistence/export/import, production scoring, assisted listening, manual oral assessment/consent, Netflix zero-discovery sessions, raw explicit-word search, themes, conversation export and mobile navigation. Speech availability and error tests use mocks; actual voice quality and microphone hardware are not certified.

The public GitHub Pages site and its Fr source library were verified on 2026-12-05. The full browser QA suite also passed against the public URL.


## Google workbook: Fr only (2026-12-05)

Imported the user-supplied XLSX export using only the exact tab `Fr`. Other worksheet contents were not ingested or published. The source file remains unchanged.

- Source SHA-256: `5914f4af5b827334526e262a0bef40afa2f351fabdd2afe99a977b5e364c0e8d`.
- 2,847 populated source rows, excluding row 1.
- Mapping: A = original French text; B = Spanish; C = Portuguese; D = Italian; E = English; F = additional notes. The numeric A1 value is not a French expression.
- 44 rows have no separate English translation; embedded glosses remain in the original French cell. Nothing was invented to fill gaps.
- 19 rows contain additional column-F notes, retained in provenance and the source library.
- Combined structured input: 4284; combined canonical entries: 4282; exact duplicate rows merged: 2.
- Combined near-duplicate pairs flagged: 7; translation/context review flags: 17; rejected rows: 0.
- Existing 316 reviewed quiz cards retained. New verb/synonym records remain unreviewed because the source includes ambiguous equivalents and apparent translation errors. All are searchable under Corpus Search → Original sources → google-fr / Fr.
- The public download `Fr - source values.csv` preserves the selected sheet's cell values, including original wording, annotations and blanks. It is a values-only extract; the original XLSX formatting remains in the supplied local file.
- Fr has no source-ID column: IDs derive from row content and survive reordering. Edited rows receive a new identity; existing quiz IDs and browser progress are unchanged.

Verification: original hash unchanged; only Fr in the imported source snapshot; public CSV matches every source data cell; six Python ingestion tests; twelve engine/speech tests; full local and live-site browser QA. Published at https://akalaniz.github.io/atlas-francais-oral/.
