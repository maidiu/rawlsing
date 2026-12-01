# Browser commission — Latinobarómetro 2024 source and codebook reconciliation

Determine which official release, file representation and questionnaire the project SAV and hand-curated CSV each describe. The CSV may preserve an older representation or contain manual transcription, naming or binding errors. Establish which explanation fits each case. Return source evidence and a proposed patch where justified.

## Project originals and local custody

Both originals are in the Rawlsing project sources, under:
`/Users/matthewsmith/Desktop/Rawlsing/source_files/Rawlsing 35 waves of savs & dtas/`

- `Source savs & dtas/Latinobarometro 2024.sav` — SHA-256 `ff5cef18c87969026e7f993d09f10c38a547bf81d5d398784fb59b960b7b0a40`.
- `Codebooks/Latinobarometro 2024 codebook.csv` — SHA-256 `59b38a10a7b2cc40190060bf1650b9045fd713f0e18dee6a4204bcccfeef0183`.

Both hashes were checked directly against the project files. The SAV is the exact binary used for the included extract. Its suitability as the source for this CSV is the question under review. Use the included complete ReadStat metadata extract and the CSV comparison projection. The projection drops only the curated question_text column. The full original remains available by its project path for authorized local consultation; preserve all curated wording. If a source comparison needs that wording and the Browser has no project access, return the exact variable and official item for local verification. Keep the raw SAV and respondent records local; use metadata-only tools for any further native comparisons.

## Evidence and work

1. Use official Latinobarómetro release notes, questionnaire, documented dictionaries and any documented alternate exports to identify the release and representation of each artifact. Cite exact URLs, release/version, document pages/items and the evidence tying them to the artifacts. The provided JSON is the complete metadata-only extract: 332 variable names, labels and type/format entries, 316 label sets and bindings, encoding and missingness maps. Empty maps report what the extractor returned; they do not establish response semantics.
2. Account for all 195 CSV rows and all 332 SAV variables. Begin with 38 exact-name pairs, 157 CSV-only and 294 SAV-only under exact matching. No full code–label map is identical within those 38 pairs. The earlier metadata-only PASS checked correct transport from the staged extract, not source equivalence. Reuse the supplied anti-joins and hypotheses. Test Q/P prefixes, punctuation, flattened versus dot-suffixed batteries, recodes, routing, differing code frames and special states against official item-level evidence. Never join on labelsN or infer identity from spelling or position alone.
3. Distinguish verified equivalence or documented transformation, confirmed CSV defect, intentional enrichment or omission, different representation, and unresolved hold. Identify whether native-only variables are administrative, split battery items, derived, or materially omitted only where supported. Preserve legitimate supplemental options. Report which version lineage is demonstrated and whether an alternate exact dictionary is still needed. Where the source contradicts the CSV, record both, the evidence, and the smallest repair. Keep original question wording out of the repair target.
4. Return SOURCE_VERDICT.md, a CSV crosswalk with one disposition per original CSV row and native coverage including remaining native-only variables, and PROPOSED_PATCH.csv for demonstrable defects only. Include exact source citations, old/new codes or labels, evidence grades, and finite closure conditions for holds. Preserve original files. Leave archive integration and ODCRISJ schema decisions outside this commission.
