# Registry Changelog / Registry-Änderungsprotokoll

**Companion document:** [REGISTRY_GOVERNANCE.md](REGISTRY_GOVERNANCE.md) §3.3, §4, §6.4
**Covers:** `backend/sources/registries/registry.json`
**Status:** Active / Aktiv — created 2026-08-06

---

## Purpose / Zweck

This file is the authoritative **human-readable** history of every registry classification
decision. It is distinct from the git log, which is the authoritative machine-readable history.

`REGISTRY_GOVERNANCE.md` §3.3 requires that, before any registry change is committed, the
following is recorded here: **Date · Domain · Old classification · New classification ·
Rationale · Git commit hash.** The rationale must cite the specific §2.4 criterion met, with
named evidence — not political characterisation. §3.3 is explicit that *"the commit message
alone is not sufficient documentation"*, and §6.4 (Silent Reclassification) makes a registry
change without a corresponding entry here a governance violation regardless of the reason for
the change.

Diese Datei ist die maßgebliche **menschenlesbare** Geschichte jeder Registry-Klassifikations-
entscheidung. Sie unterscheidet sich vom Git-Log, das die maßgebliche maschinenlesbare
Geschichte ist. `REGISTRY_GOVERNANCE.md` §3.3 verlangt die Aufzeichnung jeder Änderung hier vor
dem Commit; §6.4 macht eine Registry-Änderung ohne entsprechenden Eintrag zu einem
Governance-Verstoß.

### Note on this file's own history

**This file did not exist until 2026-08-06.** Every registry change before that date was
therefore committed in technical violation of §6.4. §4.4 of the governance document anticipates
exactly this situation and prescribes the remedy: *"Where registry entries pre-date this
governance document and lack changelog entries, they are retroactively documented in a single
batch entry … with available rationale reconstructed from git history and available public
records."* The retroactive entry for `e6f02c6` below is the first application of §4.4. Earlier
commits remain undocumented here and should be reconstructed in a future §5 audit.

### Format

```
## YYYY-MM-DD — <domain or batch description>

| Field     | Value |
|-----------|-------|
| Domain    | example.com |
| Change    | [OLD_TIER / OLD_INDEPENDENCE] → [NEW_TIER / NEW_INDEPENDENCE] |
| Rationale | <Institutional justification citing §2.4 criterion and named evidence> |
| Commit    | abc1234 |
```

For new entries where no prior classification existed, the old classification is `— / —`.

---

## 2026-12-12 — Second review follow-ups: BelTA, Ukrinform compromised, unverifiable aliases removed, notes

Basis: Claude Code review of a319b77..d8e8231, findings 4, 5, 9, 10, 14 (Marc decisions 2026-12-12).

| Domain | Change | Rationale |
|---|---|---|
| belta.by | — / — → secondary / not independent | Republican Unitary Enterprise under the Administration of the President of Belarus; Director-General appointed by the President; state financing described as predominant (State Media Monitor, MJRC, 2026-09-04, updated 2026-09-11, label SC). Already in the compromised-institution registry; added to the rule-8 agencies (finding 4). §2.4 criteria 1 and 3. eng.belta.by is a subdomain (footer "© Belarusian Telegraph Agency", read 2026-12-12). |
| xinhua.net | removed (entry of a319b77); also removed from the compromised-institution registry | The only evidence for `same_institution_as: xinhuanet.com` was our own compromised-institution registry (circular, §3.5). Checked by Marc 2026-12-12: the domain does not resolve (DNS_PROBE_FINISHED_NXDOMAIN), so no source can carry it. |
| anadoluajansi.com.tr | removed (entry of a319b77) | Same circular evidence as xinhua.net. Checked by Marc 2026-12-12: the domain resolves but serves an invalid certificate (browser security warning), so ownership by Anadolu Agency is not documented. Also removed from the compromised-institution registry for the same reason (Marc 2026-12-12, review finding 6). |
| aa.com.tr | note rewritten (unchanged classification) | Treasury holds 47.75% with a statutory usufruct right; majority of income from the Directorate of Communications' budget (Constitutional Court 2020); management statement April 2026 (State Media Monitor, MJRC, 2026-10-13, updated 2026-10-25, label SC). §2.4 criteria 1, 2, 3. |
| bernama.com | note rewritten (unchanged classification) | Statutory agency in the Ministry of Communications portfolio; governing bodies appointed on government advice; operating grant about 46% of 2022 revenue (State Media Monitor, MJRC, 2026-08-12, updated 2026-08-14, label CaPu). §2.4 criterion 1. |
| ukrinform.ua | institution_type media; criteria named | Finding 10. Added to the compromised-institution registry together with ukrinform.net (decision 14: symmetry with the Russian state agencies). |
| dpa.de | duplicated sentence removed | Finding 10. |

| Field | Value |
|---|---|
| Commit | 2874a5a; edited in place by f5295b7 and PENDING_HASH |

---

## 2026-12-12 — Review follow-ups: field alignment for agencies, tass.ru compromised, dw.com field

Basis: Claude Code review of the wire-agency batch, findings 4, 8, 9, 10, 11 (Marc approval 2026-12-12). No change
of tier or independence.

| Domain | Change | Rationale |
|---|---|---|
| aa.com.tr, anadoluajansi.com.tr | institution_type government → media; category news_agency; `political_pressure_documented` removed | Anadolu is a state news agency (media), not a state institution in the sense of §3.6; the soft/hard field applies only to state institutions. Still not independent: never counts. |
| bernama.com, ukrinform.ua | category news_agency added | Alignment with the other agencies. |
| dw.com, aa.com.tr, anadoluajansi.com.tr, bernama.com, ukrinform.ua | leftover `counts_for_threshold` removed | The field is not read by any code and contradicted the notes ("never counts"). |
| ap.org | country US, region North America | Missing fields. |
| tass.com, dpa.de, ap.org | note: evidence for `same_institution_as` | tass.com: site name, imprint and link to tass.ru (read 2026-12-12); dpa.de: HTTP 302 to dpa.com/de; ap.org: not fetchable, confirmed by Marc 2026-12-12 as AP's official corporate site (finding 10: the previous evidence was our own code constant). |
| afp.com | note: "compensation only", subscriptions not disclosed, 2024 base figures | Finding 4. |
| tass.ru | added to the compromised-institution registry (independence_registry.py) | Finding 9: tass.com was listed, tass.ru was not. |

| Field | Value |
|---|---|
| Commit | b8bbc66 |

---

## 2026-12-12 — State agencies for rule 8 (RIA, Xinhua, Ukrinform, Anadolu, Bernama); corporate agency sites tertiary

Basis: Claude Code review of the wire-agency batch, finding 1 (symmetry): counting rule 8 covered only nine
agencies, so a "(TASS)" reprint never counted while "(Ukrinform)", "(AA)" or "(Xinhua)" reprints counted with the
outlet's classification. §3.6 requires parties to an armed conflict to be treated identically. Marc decision
2026-12-12: add RIA Novosti, Xinhua, Ukrinform, Anadolu and Bernama to `agencies.AGENCY_HOME_DOMAINS` and register
their home domains. Finding 15: pure corporate agency sites are tertiary after a per-site check (Marc 2026-12-12);
this does not affect reprints, which take only the agency's independence.

| Domain | Change | Rationale |
|---|---|---|
| xinhuanet.com | — / — → secondary / not independent | Ministerial-level public institution under the State Council; president appointed through the central cadre system; CCP mouthpiece by its own 2026 budget (State Media Monitor, MJRC, 2026-08-13, updated 2026-08-27, label CaPu). Already in the compromised-institution registry. §2.4 criteria 1 and 3. |
| xinhua.net | — / — → secondary / not independent, `same_institution_as: xinhuanet.com` | Listed together with xinhuanet.com as Xinhua in the compromised-institution registry (§3.5). |
| ria.ru | — / — → secondary / not independent | RIA Novosti is a service of Rossiya Segodnya, a Federal State Unitary Enterprise wholly owned by the Russian Federation; Director General appointed by the President (Decree No. 894, 2013); financed almost entirely by federal subsidies (State Media Monitor, MJRC, 2026-09-06, updated 2026-09-14, label SC). Russia is party to an ongoing armed conflict. Already in the compromised-institution registry. §2.4 criteria 1, 2, 3. |
| ukrinform.net | — / — → secondary / not independent, `same_institution_as: ukrinform.ua` | English edition of Ukrinform (ukrinform.net "Information on Agency", read 2026-12-12) (§3.5). |
| ukrinform.ua | secondary / not independent → unchanged, note added | The entry had no affiliation_note. Added: state organisation founded by the State Committee for Television and Radio Broadcasting, predominantly state-funded, no independent oversight body (State Media Monitor, MJRC, 2026-09-11, label SC); Ukraine is party to an ongoing armed conflict. §2.4 criteria 1 and 2. |
| anadoluajansi.com.tr | — / — → secondary / not independent (same fields as aa.com.tr), `same_institution_as: aa.com.tr` | Listed together with aa.com.tr as Anadolu Agency in the compromised-institution registry (§3.5). |
| dpa.com | secondary / independent → tertiary / independent | Corporate site (company, products, services for customers; no public news reporting), checked 2026-12-12. |
| dpa.de | secondary / independent → tertiary / independent | Redirects to dpa.com/de (HTTP 302, checked 2026-12-12); this also documents the `same_institution_as: dpa.com` link (review finding 10). |
| ap.org | secondary / independent → tertiary / independent | Corporate site of the Associated Press; AP's news is published on apnews.com. Note: the site could not be fetched automatically on 2026-12-12 (blocked); confirmed by Marc 2026-12-12 as AP's official corporate site (edited in place by d8e8231). |
| keystone-sda.ch | secondary / independent → tertiary / independent | Mainly corporate: licensed content and commissioned work; the "Aktuelles" section carries company news and photo roundups, no public news reporting (checked 2026-12-12). |

Affected judgments (§3.2 Q4): replay of c5dd6e8 against this commit on both exports of 2026-11-30: 0 changed results.

Not changed: apa.at stays secondary (its homepage carries a public news feed, checked 2026-12-12); bernama.com was
already registered. Not registered: news.cn (only tertiary evidence that it is Xinhua's current address).

| Field | Value |
|---|---|
| Commit | a319b77 |

---

## 2026-12-12 — dw.com reclassified, afp.com re-checked (§2.4 criterion 2 consistency)

Basis: consistency check raised while classifying EFE (Marc 2026-12-12): EFE was classified not independent
for >50% state funding, while dw.com (100% federal funding) was registered as independent. Marc decided both
cases individually (§3.4: individual justification per reclassified entry).

| Domain | Change | Rationale |
|---|---|---|
| dw.com | secondary / independent → secondary / not independent | Public-law broadcasting institution of the Federal Republic (Deutsche-Welle-Gesetz §1), financed by an annual federal grant fixed in the federal budget law (DWG §45) — essentially 100% direct state funding: §2.4 criterion 2. Statutory distance from the state (DWG §§9(5), 61, 62; IFCN signatory) is documented in the note but does not remove the structural dependency; same basis as france24.com and rfi.fr. Source: DWG on gesetze-im-internet.de, last amended by Art. 15 G v. 6.5.2024. Decision Marc 2026-12-12. Non-state not-independent: never counts (§3.6). Affected judgments (§3.2 Q4, tools/impact_replay.py, 2026-12-12): 4 measurable live judgments count one independent source fewer; one of them (2d390162) no longer meets the VERIFIED threshold but does not carry a VERIFIED label; 5 judgments of the pre-migration export (export_nb2.jsonl, 2026-11-30) count one fewer, no label change. 7 further judgments in the production export (gf_impact_export.jsonl, 2026-11-30) cite dw.com but cannot be measured (supports_claim NULL). Stored judgments are not changed retroactively; the result page shows the current registry classification (api._apply_live_registry). |
| afp.com | secondary / independent → unchanged (note updated) | Autonomous body under the 1957 AFP statute law. 2025 actuals (AFP results, CB News 2026-04-19): state compensation for public-interest missions EUR 120m of EUR 320.3m operating revenue = 37.5% (compensation only; computed). Subscriptions of French authorities are booked in commercial revenue, amount not disclosed for 2025; the 2025 finance bill planned about EUR 18m (French Senate, 2024-11-21), about 43% of all state sources (computed). 2024: about 36.8% (computed from the CB News figures); Marc's check 36.4%. Below 50% either way; no §2.4 criterion met. Note expanded with these facts (corrected 2026-12-12 in follow-up commits). |

| Field | Value |
|---|---|
| Commit | 536d2a9 (dw.com, afp.com); afp.com note corrected in 212fd04 and c5dd6e8 |

---

## 2026-12-12 — Wire agencies: +9 entries (dpa, Keystone-SDA, APA, ANSA, EFE, TASS, ap.org)

Basis: counting rule 8 (Marc decision 2026-12-01): a reprint of a wire-agency report counts for the agency,
with the agency's registry classification; while an agency is not registered, the outlet's classification
applies. Before this change only AP (apnews.com), AFP and Reuters were registered, so a TASS reprint in an
independent outlet still counted as independent. All agencies of `agencies.AGENCY_HOME_DOMAINS` are now
registered on all their home domains (test `tests/test_agency_registry.py`). Classifications researched by
Claude with dated sources and approved by Marc on 2026-12-12 (Keystone-SDA shareholders and EFE checked by
Marc himself). Tier for all: secondary (journalism). `institution_type`: media; `category`: news_agency.

| Domain | Change | Rationale |
|---|---|---|
| dpa.com | — / — → secondary / independent | GmbH of about 170 German media companies; statutes cap a single shareholder at 1.5%, broadcasters together at 25%; government project funding 2021–2024 0.35% of turnover (dpa.com "Eigentümer & Leitung" and "Independence", no page date, read 2026-12-12). No §2.4 criterion met. |
| dpa.de | — / — → secondary / independent, `same_institution_as: dpa.com` | Further domain of the same institution (`AGENCY_HOME_DOMAINS`, §3.5). |
| keystone-sda.ch | — / — → secondary / independent | Shareholders APA 30.00%, TX Group 20.56%, NZZ 7.98%, SRG SSR 7.00%, Media Suisse 6.84%, others 27.62% (checked by Marc 2026-12-12; same as SRF 2018-05-08). Federal support at most CHF 4m/year (Art. 68a RTVG / 44a RTVV; BAKOM status 2026-01-01), about 11% of 2021 turnover (Federal Council report 2023-06-02; share computed). No §2.4 criterion met. |
| apa.at | — / — → secondary / independent | Cooperative of ten Austrian daily newspapers and the ORF; no state shareholding or funding stated (apa.at "About APA", no page date). No §2.4 criterion met. |
| ansa.it | — / — → secondary / independent | Cooperative of Italian publishers (ANSA Corporate "I Soci", modified 2026-07-27: 32 publishers; Professione Reporter 2026-11-17: 26). Government services contract about EUR 6.35m/year vs. 2025 turnover EUR 63.4m, about 10% (Professione Reporter 2026-11-17; Il Post 2024-06-23; share computed). No §2.4 criterion met. |
| efe.com | — / — → secondary / not independent | 100% state-owned via SEPI (Ministry of Finance); government proposes the president, board of ministry / PM office / SEPI officials; public-service compensation about 64.9% of 2025 net turnover (State Media Monitor, MJRC, 2026-09-29; state ownership also Tribunal de Cuentas No. 978, 2013). §2.4 criteria 1 and 2. MJRC labels EFE ISFM (editorially independent, no state-directed line found); the classification rests on structure, not content. Non-state not-independent: never counts (§3.6). |
| tass.ru | — / — → secondary / not independent | Federal State Unitary Enterprise founded and wholly owned by the Government of the Russian Federation; government appoints the Director General; funded mainly by federal subsidies whose main line funds coverage of state policy (State Media Monitor, MJRC, 2026-09-08, label State-Controlled). Russia is a party to an ongoing armed conflict; tass.com already in the compromised-institution registry. §2.4 criteria 1, 2, 3. Never counts (§3.6). |
| tass.com | — / — → secondary / not independent, `same_institution_as: tass.ru` | English site of the same institution (`AGENCY_HOME_DOMAINS`, §3.5). |
| ap.org | — / — → secondary / independent, `same_institution_as: apnews.com` | Corporate site of the Associated Press, same institution as apnews.com (`AGENCY_HOME_DOMAINS`, §3.5); review 9 finding 7. |

Consistency note (Marc 2026-12-12): Deutsche Welle (dw.com, 100% federal funding) and AFP (afp.com) are
registered as independent although §2.4 criterion 2 may apply; both are to be reviewed by the same standard
in the next registry batch. Unchanged until then. **Superseded:** dw.com reclassified and afp.com re-checked on 2026-12-12 (entry "dw.com reclassified, afp.com re-checked", commit 536d2a9).

| Field | Value |
|---|---|
| Commit | c4bebbc |

---

## 2026-11-30 — State sources follow-up (Claude Code review): FBI, DOJ, Vatican hard

Basis: Claude Code review of the state-sources batch — fbi.gov and justice.gov were marked soft although the
compromised-institution registry (`backend/sources/independence_registry.py`) documents political pressure on both;
vaticanstate.va is an absolute monarchy. Marc decision 2026-11-30: all three hard. Rule added: every registry state
entry matched by the compromised-institution registry is hard (enforced by a test).

| Field     | Value |
|-----------|-------|
| Scope     | 3 entries soft → hard (`political_pressure_documented` false → true), notes extended. |
| Commit    | `02e7a0d` |

| Domain | Change | Rationale |
|---|---|---|
| `fbi.gov` | soft → **hard** | Listed in the compromised-institution registry (documented political pressure, §2.4 criterion 3). |
| `justice.gov` | soft → **hard** | Listed in the compromised-institution registry (documented political pressure, §2.4 criterion 3). |
| `vaticanstate.va` | soft → **hard** | Absolute monarchy (§3.6), identical to gov.sa / uae.gov.ae. |

Also fixed in code (no registry data change): the compromised-institution registry matched URL substrings, so
`breitbart.com` matched the RT pattern `rt.com` and received the Russian-state-media note and a relevance cap.
Matching is now by host.

---

## 2026-11-30 — State sources: parliaments not independent, soft/hard field, Hungary, intelligence, promotional bodies

Basis: Marc's decisions of 2026-11-30 after the Claude Code investigation of how official sources should count
(option e1: at most ONE "soft" state source may count toward a rating threshold, only alongside ≥2 independent
sources; "hard" state sources never count; all parliaments not independent; Israel and Ukraine hard; Hungary soft
after the government change; intelligence / strategic communication hard; promotional bodies never count).
Governance: new REGISTRY_GOVERNANCE.md §3.6 (v1.2), including the review duty on every change of government.

| Field     | Value |
|-----------|-------|
| Scope     | 21 reclassifications (parliaments I → NI), new field `political_pressure_documented` on 212 state entries (173 soft / 39 hard), 6 Hungarian notes updated, 4 institution_type changes, 5 intelligence notes. Entries 894 (unchanged). |
| Commit    | `c88f9be` |

**Q3 (symmetry):** every rule below is applied by institution type and documented condition, never by country preference;
the same parliament rule applies to every legislature, the same conflict rule to every party to an armed conflict.
**Q4 (affected judgments):** measured with `tools/impact_replay.py` before deploy, together with the code change that reads the field.
**Effect until the code change is deployed:** parliaments no longer count as independent (they still count toward the ≥3
minimum as not-independent sources under the current code). The soft/hard field is read only by the follow-up code change.

### 1. Parliaments: Independent → Not Independent

Rule: a parliament's website carries both procedural records (adopted acts, votes, membership) and the positions of the
governing majority; the registry assigns one classification per domain and cannot separate them. Official ≠ independent.

| Domain | Change | Rationale |
|---|---|---|
| `bundestag.de` | Primary / Independent → **Primary / Not Independent (soft)** | Deutscher Bundestag (DE). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `parlament.ch` | Primary / Independent → **Primary / Not Independent (soft)** | Swiss Parliament (Parlament.ch) (CH). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `europarl.europa.eu` | Primary / Independent → **Primary / Not Independent (soft)** | European Parliament (EU). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `congress.gov` | Primary / Independent → **Primary / Not Independent (soft)** | Congress.gov — US Congressional Records (None). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `parliament.uk` | Primary / Independent → **Primary / Not Independent (soft)** | UK Parliament (GB). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `assemblee-nationale.fr` | Primary / Independent → **Primary / Not Independent (soft)** | Assemblée nationale (FR). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `eduskunta.fi` | Primary / Independent → **Primary / Not Independent (soft)** | Eduskunta — Finnish Parliament (FI). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `ft.dk` | Primary / Independent → **Primary / Not Independent (soft)** | Folketing — Danish Parliament (DK). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `riksdagen.se` | Primary / Independent → **Primary / Not Independent (soft)** | Riksdagen — Swedish Parliament (SE). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `tweedekamer.nl` | Primary / Independent → **Primary / Not Independent (soft)** | Tweede Kamer — Dutch House of Representatives (NL). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `sejm.gov.pl` | Primary / Independent → **Primary / Not Independent (soft)** | Sejm Rzeczypospolitej Polskiej — Polish Sejm (PL). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `psp.cz` | Primary / Independent → **Primary / Not Independent (soft)** | PSP — Poslanecká sněmovna (Czech Chamber of Deputies) (CZ). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `cdep.ro` | Primary / Independent → **Primary / Not Independent (soft)** | Camera Deputaților — Romanian Chamber of Deputies (RO). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `congreso.es` | Primary / Independent → **Primary / Not Independent (soft)** | Congreso de los Diputados — Spanish Congress of Deputies (ES). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `parlamento.it` | Primary / Independent → **Primary / Not Independent (soft)** | Parlamento Italiano (IT). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `parlamento.pt` | Primary / Independent → **Primary / Not Independent (soft)** | Assembleia da República — Portuguese Parliament (PT). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `hellenicparliament.gr` | Primary / Independent → **Primary / Not Independent (soft)** | Hellenic Parliament (Βουλή των Ελλήνων) (GR). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `shugiin.go.jp` | Primary / Independent → **Primary / Not Independent (soft)** | House of Representatives Japan (衆議院) (JP). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `assembly.go.kr` | Primary / Independent → **Primary / Not Independent (soft)** | National Assembly of the Republic of Korea (대한민국 국회) (KR). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `parlament.hu` | Primary / Independent → **Primary / Not Independent (soft)** | Országgyűlés — Hungarian National Assembly (HU). Legislature; site mixes procedural records with governing-majority positions, not separable per domain. |
| `rada.gov.ua` | Primary / Independent → **Primary / Not Independent (hard)** | Verkhovna Rada — Ukrainian Parliament (UA). Party to an ongoing armed conflict → hard (Marc decision 2026-11-30: Israel and Ukraine both hard, symmetric with Russia). |

### 2. Hungary — government change

| Domain | Change | Rationale |
|---|---|---|
| `asz.hu` | Not Independent (documented political pressure) → **Not Independent (soft)** | Government change 9 May 2026 (Péter Magyar sworn in; Al Jazeera, Euronews 2026-05-09). Note updated; institution-by-institution review in the next audit. |
| `kormany.hu` | Not Independent (documented political pressure) → **Not Independent (soft)** | Government change 9 May 2026 (Péter Magyar sworn in; Al Jazeera, Euronews 2026-05-09). Note updated; institution-by-institution review in the next audit. |
| `ksh.hu` | Not Independent (documented political pressure) → **Not Independent (soft)** | Government change 9 May 2026 (Péter Magyar sworn in; Al Jazeera, Euronews 2026-05-09). Note updated; institution-by-institution review in the next audit. |
| `mnb.hu` | Not Independent (documented political pressure) → **Not Independent (soft)** | Government change 9 May 2026 (Péter Magyar sworn in; Al Jazeera, Euronews 2026-05-09). Note updated; institution-by-institution review in the next audit. |
| `valasztas.hu` | Not Independent (documented political pressure) → **Not Independent (soft)** | Government change 9 May 2026 (Péter Magyar sworn in; Al Jazeera, Euronews 2026-05-09). Note updated; institution-by-institution review in the next audit. |
| `portal.ksh.hu` | Not Independent (documented political pressure) → **Not Independent (soft)** | Government change 9 May 2026 (Péter Magyar sworn in; Al Jazeera, Euronews 2026-05-09). Note updated; institution-by-institution review in the next audit. |

### 3. Intelligence / strategic communication — hard

| Domain | Change | Rationale |
|---|---|---|
| `cia.gov` | Not Independent → **Not Independent (hard)** | Intelligence / strategic communication: influence operations are part of the mandate. |
| `verfassungsschutz.de` | Not Independent → **Not Independent (hard)** | Intelligence / strategic communication: influence operations are part of the mandate. |
| `stratcomcoe.org` | Not Independent → **Not Independent (hard)** | Intelligence / strategic communication: influence operations are part of the mandate. |
| `baks.bund.de` | Not Independent → **Not Independent (hard)** | Intelligence / strategic communication: influence operations are part of the mandate. |
| `zms.bundeswehr.de` | Not Independent → **Not Independent (hard)** | Intelligence / strategic communication: influence operations are part of the mandate. |

### 4. Promotional / interest-representation bodies — not state sources

| Domain | Change | Rationale |
|---|---|---|
| `myswitzerland.com` | institution_type `government` → **`other`** (not a state source) | Promotional / interest-representation body, not an information authority. Never counts. |
| `houseofswitzerland.org` | institution_type `government` → **`other`** (not a state source) | Promotional / interest-representation body, not an information authority. Never counts. |
| `wko.at` | institution_type `government` → **`other`** (not a state source) | Promotional / interest-representation body, not an information authority. Never counts. |
| `csr-in-deutschland.de` | institution_type `government` → **`other`** (not a state source) | Promotional / interest-representation body, not an information authority. Never counts. |

### 5. New field `political_pressure_documented` (§3.5 / §3.6)

**Hard (true) — never counts (39):**

| Domain | Country | Type | Basis |
|---|---|---|---|
| `uae.gov.ae` | AE | primary, no type | absolute monarchy |
| `court.gov.cn` | CN | court | state-controlled |
| `gov.cn` | CN | government | state-controlled |
| `npc.gov.cn` | CN | parliament | state-controlled |
| `pbc.gov.cn` | CN | central_bank | state-controlled |
| `stats.gov.cn` | CN | statistics_agency | state-controlled |
| `baks.bund.de` | DE | primary, no type | intelligence / strategic communication |
| `verfassungsschutz.de` | DE | primary, no type | intelligence / strategic communication |
| `zms.bundeswehr.de` | DE | government | intelligence / strategic communication |
| `boi.org.il` | IL | central_bank | party to armed conflict |
| `cbs.gov.il` | IL | statistics_agency | party to armed conflict |
| `gov.il` | IL | government | party to armed conflict |
| `knesset.gov.il` | IL | parliament | party to armed conflict |
| `stratcomcoe.org` | INT | primary, no type | intelligence / strategic communication |
| `trybunal.gov.pl` | PL | court | documented political pressure (note) |
| `cbr.ru` | RU | central_bank | state-controlled; party to armed conflict |
| `cikrf.ru` | RU | election_authority | state-controlled; party to armed conflict |
| `duma.gov.ru` | RU | parliament | state-controlled; party to armed conflict |
| `government.ru` | RU | government | state-controlled; party to armed conflict |
| `kremlin.ru` | RU | government | state-controlled; party to armed conflict |
| `ksrf.ru` | RU | court | state-controlled; party to armed conflict |
| `rosstat.gov.ru` | RU | statistics_agency | state-controlled; party to armed conflict |
| `gov.sa` | SA | primary, no type | absolute monarchy |
| `aa.com.tr` | TR | government | documented political pressure |
| `anayasa.gov.tr` | TR | court | documented political pressure |
| `tbmm.gov.tr` | TR | primary, no type | documented political pressure |
| `tcmb.gov.tr` | TR | central_bank | documented political pressure |
| `tubitak.gov.tr` | TR | primary, no type | documented political pressure |
| `tuik.gov.tr` | TR | statistics_agency | documented political pressure |
| `turkstat.gov.tr` | TR | primary, no type | documented political pressure |
| `ysk.gov.tr` | TR | election_authority | documented political pressure |
| `bank.gov.ua` | UA | central_bank | party to armed conflict |
| `ccu.gov.ua` | UA | court | party to armed conflict |
| `cvk.gov.ua` | UA | election_authority | party to armed conflict |
| `kmu.gov.ua` | UA | government | party to armed conflict |
| `rada.gov.ua` | UA | parliament | party to armed conflict |
| `stat.gov.ua` | UA | primary, no type | party to armed conflict |
| `ukrstat.gov.ua` | UA | statistics_agency | party to armed conflict |
| `cia.gov` | US | government | intelligence / strategic communication |

**Soft (false) — at most one counts, only alongside ≥2 independent sources (173):**

| Domain | Country | Type | Basis |
|---|---|---|---|
| `congress.gov` | ? | parliament | no documented political pressure |
| `state.gov` | ? | primary, no type | no documented political pressure |
| `ams.at` | AT | government | no documented political pressure |
| `bmeia.gv.at` | AT | government | no documented political pressure |
| `bmi.gv.at` | AT | election_authority | no documented political pressure |
| `bmluk.gv.at` | AT | government | no documented political pressure |
| `bmwet.gv.at` | AT | government | no documented political pressure |
| `oenb.at` | AT | central_bank | no documented political pressure |
| `oesterreich.gv.at` | AT | government | no documented political pressure |
| `parlament.gv.at` | AT | parliament | no documented political pressure |
| `rechnungshof.gv.at` | AT | audit_office | no documented political pressure |
| `vfgh.gv.at` | AT | court | no documented political pressure |
| `vorarlberg.at` | AT | government | no documented political pressure |
| `belgium.be` | BE | government | no documented political pressure |
| `const-court.be` | BE | court | no documented political pressure |
| `dekamer.be` | BE | parliament | no documented political pressure |
| `lachambre.be` | BE | parliament | no documented political pressure |
| `myria.be` | BE | government | no documented political pressure |
| `nbb.be` | BE | central_bank | no documented political pressure |
| `admin.ch` | CH | primary, no type | no documented political pressure |
| `bern.ch` | CH | government | no documented political pressure |
| `bk.admin.ch` | CH | primary, no type | no documented political pressure |
| `ch-info.swiss` | CH | government | no documented political pressure |
| `ch.ch` | CH | government | no documented political pressure |
| `dievolkswirtschaft.ch` | CH | government | no documented political pressure |
| `glarus-sued.ch` | CH | government | no documented political pressure |
| `nationalmuseum.ch` | CH | government | no documented political pressure |
| `opendata.swiss` | CH | primary, no type | no documented political pressure |
| `parlament.ch` | CH | parliament | no documented political pressure |
| `regiosuisse.ch` | CH | government | no documented political pressure |
| `seco.admin.ch` | CH | primary, no type | no documented political pressure |
| `cnb.cz` | CZ | central_bank | no documented political pressure |
| `nku.cz` | CZ | audit_office | no documented political pressure |
| `psp.cz` | CZ | parliament | no documented political pressure |
| `senat.cz` | CZ | parliament | no documented political pressure |
| `usoud.cz` | CZ | court | no documented political pressure |
| `auswaertiges-amt.de` | DE | government | no documented political pressure |
| `bka.de` | DE | primary, no type | no documented political pressure |
| `bmz.de` | DE | government | no documented political pressure |
| `brandenburg.de` | DE | government | no documented political pressure |
| `bund.de` | DE | government | no documented political pressure |
| `bundesbank.de` | DE | central_bank | no documented political pressure |
| `bundesfinanzministerium.de` | DE | government | no documented political pressure |
| `bundeskanzler.de` | DE | government | no documented political pressure |
| `bundesnetzagentur.de` | DE | government | no documented political pressure |
| `bundesregierung.de` | DE | primary, no type | no documented political pressure |
| `bundestag.de` | DE | parliament | no documented political pressure |
| `bundesumweltministerium.de` | DE | government | no documented political pressure |
| `bverwg.de` | DE | court | no documented political pressure |
| `frankfurt.de` | DE | government | no documented political pressure |
| `mb.niedersachsen.de` | DE | government | no documented political pressure |
| `nrw.de` | DE | government | no documented political pressure |
| `rki.de` | DE | primary, no type | no documented political pressure |
| `sachsen-anhalt.de` | DE | government | no documented political pressure |
| `umweltbundesamt.de` | DE | primary, no type | no documented political pressure |
| `domstol.dk` | DK | court | no documented political pressure |
| `ft.dk` | DK | parliament | no documented political pressure |
| `nationalbanken.dk` | DK | central_bank | no documented political pressure |
| `rigsrevisionen.dk` | DK | audit_office | no documented political pressure |
| `stm.dk` | DK | government | no documented political pressure |
| `bde.es` | ES | central_bank | no documented political pressure |
| `congreso.es` | ES | parliament | no documented political pressure |
| `lamoncloa.gob.es` | ES | government | no documented political pressure |
| `senado.es` | ES | parliament | no documented political pressure |
| `tcu.es` | ES | audit_office | no documented political pressure |
| `consilium.europa.eu` | EU | primary, no type | no documented political pressure |
| `ec.europa.eu` | EU | primary, no type | no documented political pressure |
| `eeas.europa.eu` | EU | primary, no type | no documented political pressure |
| `europa.eu` | EU | government | no documented political pressure |
| `europarl.europa.eu` | EU | parliament | no documented political pressure |
| `eurostat.ec.europa.eu` | EU | primary, no type | no documented political pressure |
| `eduskunta.fi` | FI | parliament | no documented political pressure |
| `finland.fi` | FI | government | no documented political pressure |
| `korkeinoikeus.fi` | FI | court | no documented political pressure |
| `suomenpankki.fi` | FI | central_bank | no documented political pressure |
| `vaalit.fi` | FI | election_authority | no documented political pressure |
| `valtioneuvosto.fi` | FI | government | no documented political pressure |
| `vtv.fi` | FI | audit_office | no documented political pressure |
| `ambafrance.org` | FR | government | no documented political pressure |
| `assemblee-nationale.fr` | FR | parliament | no documented political pressure |
| `gouv.fr` | FR | government | no documented political pressure |
| `gov.uk` | GB | primary, no type | no documented political pressure |
| `parliament.uk` | GB | parliament | no documented political pressure |
| `bankofgreece.gr` | GR | central_bank | no documented political pressure |
| `gov.gr` | GR | government | no documented political pressure |
| `hellenicparliament.gr` | GR | parliament | no documented political pressure |
| `ypes.gr` | GR | election_authority | no documented political pressure |
| `asz.hu` | HU | audit_office | government change 2026 (HU) |
| `kormany.hu` | HU | government | government change 2026 (HU) |
| `ksh.hu` | HU | statistics_agency | government change 2026 (HU) |
| `mnb.hu` | HU | central_bank | government change 2026 (HU) |
| `parlament.hu` | HU | parliament | no documented political pressure |
| `portal.ksh.hu` | HU | primary, no type | government change 2026 (HU) |
| `valasztas.hu` | HU | election_authority | government change 2026 (HU) |
| `ipcc.ch` | INT | government | no documented political pressure |
| `norden.org` | INT | government | no documented political pressure |
| `ohchr.org` | INT | primary, no type | no documented political pressure |
| `press.un.org` | INT | primary, no type | no documented political pressure |
| `un.org` | INT | government | no documented political pressure |
| `unfccc.int` | INT | government | no documented political pressure |
| `unicef.org` | INT | government | no documented political pressure |
| `unric.org` | INT | government | no documented political pressure |
| `who.int` | INT | government | no documented political pressure |
| `worldbank.org` | INT | government | no documented political pressure |
| `bancaditalia.it` | IT | central_bank | no documented political pressure |
| `camera.it` | IT | parliament | no documented political pressure |
| `corteconti.it` | IT | audit_office | no documented political pressure |
| `governo.it` | IT | government | no documented political pressure |
| `interno.gov.it` | IT | election_authority | no documented political pressure |
| `parlamento.it` | IT | parliament | no documented political pressure |
| `senato.it` | IT | parliament | no documented political pressure |
| `boj.or.jp` | JP | central_bank | no documented political pressure |
| `courts.go.jp` | JP | court | no documented political pressure |
| `kantei.go.jp` | JP | government | no documented political pressure |
| `sangiin.go.jp` | JP | parliament | no documented political pressure |
| `shugiin.go.jp` | JP | parliament | no documented political pressure |
| `soumu.go.jp` | JP | election_authority | no documented political pressure |
| `assembly.go.kr` | KR | parliament | no documented political pressure |
| `bok.or.kr` | KR | central_bank | no documented political pressure |
| `korea.kr` | KR | government | no documented political pressure |
| `nec.go.kr` | KR | election_authority | no documented political pressure |
| `statistiques.public.lu` | LU | primary, no type | no documented political pressure |
| `adviesraadmigratie.nl` | NL | government | no documented political pressure |
| `dnb.nl` | NL | central_bank | no documented political pressure |
| `eerstekamer.nl` | NL | parliament | no documented political pressure |
| `government.nl` | NL | government | no documented political pressure |
| `hogeraad.nl` | NL | court | no documented political pressure |
| `kiesraad.nl` | NL | election_authority | no documented political pressure |
| `rekenkamer.nl` | NL | audit_office | no documented political pressure |
| `rijksoverheid.nl` | NL | government | no documented political pressure |
| `tweedekamer.nl` | NL | parliament | no documented political pressure |
| `govt.nz` | NZ | government | no documented political pressure |
| `gov.pl` | PL | government | no documented political pressure |
| `nbp.pl` | PL | central_bank | no documented political pressure |
| `nik.gov.pl` | PL | audit_office | no documented political pressure |
| `pkw.gov.pl` | PL | election_authority | no documented political pressure |
| `sejm.gov.pl` | PL | parliament | no documented political pressure |
| `senat.gov.pl` | PL | parliament | no documented political pressure |
| `bportugal.pt` | PT | central_bank | no documented political pressure |
| `cne.pt` | PT | election_authority | no documented political pressure |
| `parlamento.pt` | PT | parliament | no documented political pressure |
| `portugal.gov.pt` | PT | government | no documented political pressure |
| `tcontas.pt` | PT | audit_office | no documented political pressure |
| `tribunalconstitucional.pt` | PT | court | no documented political pressure |
| `bnr.ro` | RO | central_bank | no documented political pressure |
| `ccr.ro` | RO | court | no documented political pressure |
| `cdep.ro` | RO | parliament | no documented political pressure |
| `gov.ro` | RO | government | no documented political pressure |
| `roaep.ro` | RO | election_authority | no documented political pressure |
| `senat.ro` | RO | parliament | no documented political pressure |
| `domstol.se` | SE | court | no documented political pressure |
| `regeringen.se` | SE | government | no documented political pressure |
| `riksbank.se` | SE | central_bank | no documented political pressure |
| `riksdagen.se` | SE | parliament | no documented political pressure |
| `riksrevisionen.se` | SE | audit_office | no documented political pressure |
| `val.se` | SE | election_authority | no documented political pressure |
| `climate.gov` | US | government | no documented political pressure |
| `delaware.gov` | US | government | no documented political pressure |
| `dhs.gov` | US | government | no documented political pressure |
| `epa.gov` | US | government | no documented political pressure |
| `fbi.gov` | US | government | no documented political pressure |
| `house.gov` | US | parliament | no documented political pressure |
| `justice.gov` | US | government | no documented political pressure |
| `loc.gov` | US | government | no documented political pressure |
| `nasa.gov` | US | government | no documented political pressure |
| `newyorkfed.org` | US | central_bank | no documented political pressure |
| `nih.gov` | US | government | no documented political pressure |
| `nps.gov` | US | government | no documented political pressure |
| `ojp.gov` | US | government | no documented political pressure |
| `senate.gov` | US | parliament | no documented political pressure |
| `tsa.gov` | US | government | no documented political pressure |
| `whitehouse.gov` | US | government | no documented political pressure |
| `vaticanstate.va` | VA | government | no documented political pressure |

---

## 2026-11-30 — Institution slots: new optional field `same_institution_as` (19 entries)

Basis: Marc's decision of 2026-11-30 ("option C — the registry defines institutions"), following the
TLD fix `ffb4319` and the Claude Code review of it (asymmetry finding: after the TLD fix, institutions
under public suffixes such as go.jp counted separately, while ECB / CJEU / European Parliament under
`europa.eu` and BFS / SECO under `admin.ch` still shared one dedup slot).

| Field     | Value |
|-----------|-------|
| Scope     | No tier or independence change. New optional schema field `same_institution_as` on 19 entries; dedup/grouping key changed from registrable domain to institution slot (`evaluator.institution_slot`). |
| Commit    | `c22de8e` |

### 1. Rule (code, not data)

The dedup / tertiary-skip / UI-grouping key of a source is its **institution slot**: the most specific
registry entry that matches the host and is not broader than its registrable domain; otherwise the
registrable domain. Consequences, identical for every country:
- separately registered institutions under one umbrella domain count separately (e.g. `ecb.europa.eu`,
  `curia.europa.eu`, `bfs.admin.ch`, `seco.admin.ch`, `echr.coe.int`, `rosstat.gov.ru`, `duma.gov.ru`);
- unregistered subdomains fall back to the umbrella (`www.admin.ch`, `fedlex.admin.ch` → `admin.ch`);
- portal entries that are themselves public suffixes (`gov.uk`, `gouv.fr`, …) never re-merge what the
  TLD fix split (`cabinetoffice.gov.uk` stays its own slot).
Tier and independence still come from each entry; a non-independent institution (e.g. Commission, EEAS)
still cannot satisfy the independence condition — it only counts toward the ≥3 minimum, as before.
Blacklists and unregistered-source tracking keep using the registrable domain.

### 2. `same_institution_as` — one institution, several registry domains

| Domain | same_institution_as | Rationale |
|---|---|---|
| `portal.ksh.hu` | `ksh.hu` | Both entries are the Hungarian Central Statistical Office (KSH). |
| `stats.oecd.org` | `oecd.org` | OECD statistics portal of the OECD. |
| `press.un.org` | `un.org` | UN Secretariat press service (entry note: part of the UN Secretariat). |
| `openknowledge.worldbank.org` | `worldbank.org` | World Bank's own publication repository. |
| `lemo.dhm.de` | `dhm.de` | Entry note: LeMO is a joint online portal of DHM and Haus der Geschichte, hosted on dhm.de; it has no institutional identity of its own, so it takes the DHM slot (host institution). |
| `pubmed.ncbi.nlm.nih.gov` | `ncbi.nlm.nih.gov` | PubMed is an NCBI database (both entries named "PubMed / NCBI" resp. "PubMed / NLM"). |
| `eurostat.ec.europa.eu` | `ec.europa.eu` | Entry note: Eurostat is a Directorate-General of the European Commission. Judgement call, approved by Marc 2026-11-30. |
| `bundesgericht.ch` | `bger.ch` | Both domains are the Swiss Federal Supreme Court. |
| `turkstat.gov.tr` | `tuik.gov.tr` | Both domains are TÜİK (Turkish Statistical Institute). |
| `ukrstat.gov.ua` | `stat.gov.ua` | Both domains are the State Statistics Service of Ukraine (Derzhstat). |
| `bbc.co.uk` | `bbc.com` | BBC. |
| `iea.blob.core.windows.net` | `iea.org` | Entry name: IEA report storage (Azure). |
| `the-independent.com` | `independent.co.uk` | US edition of The Independent (verified 2026-11-30, Batch G). |
| `msnbc.com` | `ms.now` | Same outlet under a new name (entry notes, NewscastStudio 2025-11-15). |
| `unric.org` | `un.org` | Entry note: UN regional information centre, structurally part of the UN Secretariat — same basis as `press.un.org`. Added after Claude Code review 2026-11-30. |
| `hanisauland.de` | `bpb.de` | Entry name: "HanisauLand (bpb)" — the bpb's children's site. Added after review. |
| `amnesty-todesstrafe.de` | `amnesty.de` | Entry name: coordination group of Amnesty International Deutschland. Added after review. |
| `euvsdisinfo.eu` | `eeas.europa.eu` | Entry note: service of the EEAS East StratCom Task Force. Added after review. |
| `nordicstatistics.org` | `norden.org` | Entry name: "Nordic Statistics (Norden.org)" — statistics service of the Nordic Council of Ministers. Added after review. |

Effect: before this change, each pair could count as two independent sources for the same institution
(pre-existing double counting); now each pair shares one slot. The registry was searched for further
same-institution pairs (review 2026-11-30); all candidates found are either linked above or listed in §3 below.

**§3.2 Q4 (affected judgments):** captured by the pre-deploy impact measurement on the production DB
(rating changes caused by the dedup key change are a superset of the judgments citing these 19 domains).
**§3.4:** no new entries and no reclassification — the audit duty for >10-domain expansions does not apply (see
REGISTRY_GOVERNANCE.md §3.5). **§3.2 Q3:** the field is applied by the
same criterion — "same institution" — regardless of country or orientation.

### 3. Reviewed and deliberately NOT merged (to be reviewed case by case in the next batch)

`zdf.de` / `zdfheute.de`, `deutschlandfunk.de` / `deutschlandfunkkultur.de`, `politico.com` / `politico.eu`,
national Amnesty sections (`amnesty.org`, `.de`, `.ch`, `.at`, `.nl`) — separate newsrooms or separate legal
entities possible; no decision yet.

---

## 2026-11-30 — Registry Batch G: +6 entries, 1 reclassification, 1 blacklist addition

Basis: open domains from `tools/registry_unknown_sources.py` on the production DB (2026-11-30: 26 unregistered,
15 already blacklisted, 2 data artefacts `[` `{`, 9 open = the 23.11. "no evidence yet" list), web research
2026-11-30, and Marc's decisions of 2026-11-23 and 2026-11-30.

| Field     | Value |
|-----------|-------|
| Scope     | 6 new entries (888 → **894**), 1 reclassification, blacklist +1 (new category) |
| Commit    | `506e0ee` |

### 1. New entries

| Domain | Change | institution_type | Rationale |
|---|---|---|---|
| `vorarlberg.at` | — / — → Primary / Not Independent | government | **§2.4 criterion 1** (state government of Vorarlberg). Decided 2026-11-23 (Batch E+F open item i). |
| `hlz.hessen.de` | — / — → Secondary / Independent | government | No §2.4 criterion documented: supervision by the State Chancellery, but controlled by a cross-party Kuratorium of Landtag members — same model as `bpb.de` (S/I). Source: Wikipedia "Hessische Landeszentrale für politische Bildung" (2026-11-30). **§3.2 Q3:** identical for every Landeszentrale with the same structure. |
| `rnz.co.nz` | — / — → Secondary / Independent | media | No §2.4 criterion documented: Crown-owned and Crown-funded (criterion 2 would apply on funding alone), but editorial independence is statutorily protected (s. 8 Radio New Zealand Act 1995, RNZ Charter); State Media Monitor 2026: "Independent State-Funded and State-Managed". Classified like `bbc.co.uk` / `srf.ch` (same public-broadcaster treatment). |
| `vaterland.li` | — / — → Secondary / Not Independent | media | Official newspaper of the Patriotic Union (VU); publisher Vaduzer Medienhaus AG "has remained close to the Patriotic Union" (Wikipedia, 2026-11-30). §2.4 does not name party organs explicitly; classified per the registry rule for party publications (Batch 2026-07-02: party/ideology-bound publications → S/NI, symmetric: fair.org, wsws.org, israelnetz). **§3.2 Q3:** an organ of any other party would be classified identically. |
| `news18.com` | — / — → Secondary / Not Independent | media | **§2.4 criterion 4** (commercial conflict of interest): majority-owned (56.89 %) by Reliance Industries, with documented editorial interference after the 2014 takeover (resignation of the CNN-IBN editor-in-chief citing management interference; coverage of Reliance critics curtailed). Source: Wikipedia "Network18 Group" (2026-11-30). **§3.2 Q3:** any outlet with the same owner-interference record would be classified identically. |
| `the-independent.com` | — / — → Secondary / Independent | media | US edition of The Independent; same publisher as `independent.co.uk` (S/I). Verified 2026-11-30 by fetching the site (og:site_name "The Independent", assets served from independent.co.uk). |

### 2. Reclassification — `geschichtewiki.wien.gv.at` (case (b))

| Field     | Value |
|-----------|-------|
| Change    | Primary / Not Independent → **Tertiary / neutral** |
| Rationale | Wiki of the City of Vienna with user contributions; the Rule-11 logic for Wikipedia applies (open contribution, no editorial attribution per article). Marc decision 2026-11-23 (Batch E+F open item ii). `affiliation_note` removed (no longer NI). |

### 3. Blacklist — new category `_DOCUMENTED_DISINFORMATION_BLACKLIST` (`backend/sources/evaluator.py`)

| Domain | Change | Rationale |
|---|---|---|
| `aninews.in` | added | ANI amplified a network of fake news websites and quoted experts and think tanks that did not exist (EU DisinfoLab "Indian Chronicles" 2020 and follow-up 2023, reported by OCCRP). Criterion of the new category: independently documented, systematic **fabrication of sources** — not political orientation. Marc decision 2026-11-30 (blacklist rather than S/NI or tertiary). |

### 4. Reviewed and deliberately not registered

`geschichte-schweiz.ch`, `loiavocat.fr` (no imprint/operator found — remain unregistered, i.e. treated as tertiary / not yet reviewed);
`bundeswehr.de`, `niedersachsen.de`, `wien.gv.at`, `stlouisfed.org` (umbrella domains of registered subdomains, never a hit — decision 13, no umbrella domains).

---

## 2026-11-23 — Registry Batch E+F: +111 entries, blacklist changes, msnbc.com fact correction

Basis: `docs/registry_review/Registry_Batch_E_Review.md` (§6 overrides §3/§4),
`docs/registry_review/Registry_Batch_F_Review.md` (✅ rows only), implementation plan
`registry_batch_ef_plan.md`, and Marc's decisions of 2026-11-23 (numbered as in the plan, §5).
Collision rule: (a) same facts → keep existing; (b) changed facts → correct with date and evidence.

| Field     | Value |
|-----------|-------|
| Scope     | 111 new entries (777 → **888**), 1 fact correction (`msnbc.com`), 4 note extensions (CH Media), blacklist: +3 / −1 |
| Commit    | `4436d44` (filled in 2026-11-30) |

### 1. Fact correction — `msnbc.com` (case (b), NOT a reclassification)

| Field     | Value |
|-----------|-------|
| Domain    | `msnbc.com` |
| Change    | Secondary / Not Independent → Secondary / Not Independent (**unchanged**) |
| Type      | (b) fact correction: ownership clause in `affiliation_note` and `independence_note` |
| Old       | *"Owned by NBCUniversal/Comcast."* / *"Owned by NBCUniversal (Comcast)."* |
| New       | Ownership by NBCUniversal/Comcast ended with the Comcast cable-network spin-off: separated from NBC News on 2025-10-06, rebranded **MS NOW** (`ms.now`) on **2025-11-15**, now part of **Versant**. |
| Evidence  | NewscastStudio, 2025-11-15 (*"On Nov. 15, 2025, MSNBC rebranded as MS NOW"*; separation from NBC News 2025-10-06; Versant). |
| Rationale | Fact about ownership, not a §2.4 re-assessment. tier and is_independent unchanged; the rest of both notes is untouched. Legacy debt in the entry (dead `category` field, two overlapping note fields, no country/region) deliberately left as is, to keep this change a pure fact correction. |

### 2. Note extensions — CH Media cross-notes (case (b), classifications unchanged)

`tagblatt.ch` joins as fifth CH-Media title (decision 7). The `independence_note` enumeration of
the four existing titles was extended to name it (alphabetical, self excluded):
`aargauerzeitung.ch`, `luzernerzeitung.ch`, `schweizheute.ch`, `watson.ch`. **No tier or
independence value changed.** Evidence for tagblatt.ch's CH-Media ownership: Batch E §3.2 note
(St. Galler Tagblatt, CH-Media group, Wanner). Reminder: `independence_note` is not read by the
pipeline (see the 2026-08-06 entry below).

### 3. Blacklist changes — `backend/sources/evaluator.py`

| Domain | Change | Rationale |
|---|---|---|
| `windows.net` | **removed** from `_USER_CONTENT_BLACKLIST` | The blacklist matches on `extract_domain()`, so it silently dropped every IEA report hosted on `iea.blob.core.windows.net` (Batch E §6.1). Removal verified with the real lookup before adding the subdomain entry: `lookup_source_all_registries("https://iea.blob.core.windows.net/…")` → `iea.blob.core.windows.net`, `evaluate_source()` → primary / independent. Every **other** Azure container now falls back to the unregistered default (tertiary / neutral, `counts_for_threshold: false`) instead of being dropped. |
| `ithy.com` | added to `_USER_CONTENT_BLACKLIST` | AI-generated answer aggregator, no human author (Batch E §6.3). Not assessable for independence or tier. Precedent `blogspan.net`. |
| `beyondtmrw.org` | added to `_USER_CONTENT_BLACKLIST` | About page: articles *"researched and drafted with AI tools"*, *"No human reads each piece before it goes live"* (ZYNK PTY LTD; Batch F §2). |
| `wordpress.com` | added to `_USER_CONTENT_BLACKLIST` | Blog-hosting platform with arbitrary user blogs on subdomains (Batch F §2), analogous to `blogspan.net`. Note: `blogspot.com`, `medium.com`, `substack.com` are not listed; consistency left for a future review. |

Not changed: `github.com` stays blacklisted (decision 1; Batch E §3.5 proposal dropped).
`mattioli1885journals.com` is **not** blacklisted (decision 17) but registered, see below.

### 4. Decision 13 — no umbrella domains

Government portals that host many distinct institutions were **not** registered at the root;
only the subdomain that actually occurred was registered:

| Planned root | Registered instead | Reason |
|---|---|---|
| `niedersachsen.de` | `mb.niedersachsen.de` | subdomain hit |
| `bundeswehr.de` | `zms.bundeswehr.de` | subdomain hit |
| `wien.gv.at` | `geschichtewiki.wien.gv.at` | subdomain hit |
| `hessen.de` | — (nothing) | hit was `hlz.hessen.de` (Landeszentrale); skipped in this batch by decision |
| `vorarlberg.at` | — (nothing) | Land portal = umbrella; hit URL not available locally, so root vs. subdomain could not be established. Skipped; reappears in the next unknown-sources run |

All other government domains in the batch are single-institution sites (a ministry, agency,
embassy network, municipality or project portal), whose subdomains belong to the same institution.

### 5. New entries (111)

Old classification for all: `— / —`. Every Not Independent entry names its §2.4 criterion and
evidence; the same text is in the entry's `affiliation_note`.

| Domain | Change | institution_type | Source | Rationale / NI criterion |
|---|---|---|---|---|
| `lpb-bw.de` | — / — → Secondary / Independent | government | E §2 | Classified per review; see note in entry. |
| `hanisauland.de` | — / — → Secondary / Independent | government | E §2 | Classified per review; see note in entry. |
| `hdg.de` | — / — → Secondary / Independent | other | E §2 | Classified per review; see note in entry. |
| `irishstar.com` | — / — → Tertiary / Neutral | media | E §2 | Classified per review; see note in entry. |
| `unfccc.int` | — / — → Primary / Not Independent | government | E §2 | **§2.4 criterion 1**: UN treaty secretariat; member states direct mandates and outputs. Standing UN rule (`docs/registry_review/Registry_Review_301_Domains.md:26`, *"nie 'independent'"*), identical to `un.org`, `who.int`, `ipcc.ch`. |
| `dgvn.de` | — / — → Secondary / Not Independent | ngo | E §2 | **§2.4 criterion 2** (>50% state funding): Bundestag lobby register R001926, FY2025 — Federal Foreign Office institutional grant EUR 1.34–1.35m + BMZ EUR 0.21–0.22m vs membership fees EUR 0.13–0.14m. Plus programmatic pro-UN mission (stated in note, not a criterion). |
| `ms.now` | — / — → Secondary / Not Independent | media | E §2 | **Successor domain, no new §2.4 finding.** Same outlet as `msnbc.com` under a new name (NewscastStudio, 2025-11-15); classification inherited unchanged. `msnbc.com`'s own NI basis predates this changelog and is not reconstructed here. |
| `zms.bundeswehr.de` | — / — → Primary / Not Independent | government | E §2 + decision 13 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. ZMSBw = research centre of the Bundeswehr (MoD); site self-identifies as *Zentrum für Militärgeschichte und Sozialwissenschaften der Bundeswehr* (fetched 2026-11-23). |
| `bmz.de` | — / — → Primary / Not Independent | government | E §2 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Federal ministry. |
| `history.com` | — / — → Tertiary / Neutral | media | E §2 | Classified per review; see note in entry. |
| `ebsco.com` | — / — → Tertiary / Neutral | aggregator | E §2 | Classified per review; see note in entry. |
| `yahoo.com` | — / — → Tertiary / Neutral | aggregator | E §2 | Classified per review; see note in entry. |
| `auswaertiges-amt.de` | — / — → Primary / Not Independent | government | E §3.1 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Federal ministry. |
| `bundesumweltministerium.de` | — / — → Primary / Not Independent | government | E §3.1 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Federal ministry (supervising ministry of `umweltbundesamt.de`). |
| `bundeskanzler.de` | — / — → Primary / Not Independent | government | E §3.1 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Federal Chancellery web presence (cf. `bundesregierung.de`). |
| `geschichtewiki.wien.gv.at` | — / — → Primary / Not Independent | government | E §3.1 + decision 13 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Page footer: *"Ein Service der Stadt Wien"* (fetched 2026-11-23). |
| `bmwet.gv.at` | — / — → Primary / Not Independent | government | E §3.1 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Federal ministry (precedent: `*.gv.at` siblings, all primary/NI). |
| `bmeia.gv.at` | — / — → Primary / Not Independent | government | E §3.1 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Federal ministry. |
| `bmluk.gv.at` | — / — → Primary / Not Independent | government | E §3.1 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Federal ministry. |
| `ambafrance.org` | — / — → Primary / Not Independent | government | E §3.1 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. French embassy network (foreign service). |
| `datenschutz.de` | — / — → Secondary / Independent | government | E §6.5 + decision 23.11. | Classified per review; see note in entry. |
| `theatlantic.com` | — / — → Secondary / Independent | media | E §3.2 | Classified per review convention. |
| `newyorker.com` | — / — → Secondary / Independent | media | E §3.2 | Classified per review convention. |
| `independent.co.uk` | — / — → Secondary / Independent | media | E §3.2 | Classified per review convention. |
| `stern.de` | — / — → Secondary / Independent | media | E §3.2 | Classified per review convention. |
| `forbes.com` | — / — → Secondary / Independent | media | E §3.2 | Classified per review; see note in entry. |
| `fortune.com` | — / — → Secondary / Independent | media | E §3.2 | Classified per review convention. |
| `inquirer.com` | — / — → Secondary / Independent | media | E §3.2 | Classified per review convention. |
| `sun-sentinel.com` | — / — → Secondary / Independent | media | E §3.2 | Classified per review convention. |
| `tagblatt.ch` | — / — → Secondary / Independent | media | E §3.2 + decision 7 | Classified per review; see note in entry. |
| `statnews.com` | — / — → Secondary / Independent | media | E §3.2 | Classified per review convention. |
| `dailymail.com` | — / — → Tertiary / Neutral | media | E §3.3 | Classified per review convention. |
| `dailystar.co.uk` | — / — → Tertiary / Neutral | media | E §3.3 | Classified per review; see note in entry. |
| `theblast.com` | — / — → Tertiary / Neutral | media | E §3.3 | Classified per review convention. |
| `indiatimes.com` | — / — → Tertiary / Neutral | media | E §3.3 | Classified per review convention. |
| `onthisday.com` | — / — → Tertiary / Neutral | aggregator | E §3.4 | Classified per review convention. |
| `newworldencyclopedia.org` | — / — → Tertiary / Neutral | aggregator | E §3.4 | Classified per review convention. |
| `dewiki.de` | — / — → Tertiary / Neutral | aggregator | E §6.2 | Classified per review; see note in entry. |
| `lexicanum.de` | — / — → Tertiary / Neutral | aggregator | E §3.4 | Classified per review; see note in entry. |
| `lingoda.com` | — / — → Tertiary / Not Independent | company | E §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `advisori.de` | — / — → Tertiary / Not Independent | company | E §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `morningstar.de` | — / — → Tertiary / Neutral | media | E §3.5 + decision 10 | Classified per review convention. |
| `swissdaytours.com` | — / — → Tertiary / Not Independent | company | E §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `myswitzerland.com` | — / — → Tertiary / Not Independent | government | E §6.4 | **§2.4 criterion 4** (closest match; commercial/promotional interest): Switzerland Tourism, public-law corporation (HR Zürich CH-020.8.900.013-0) whose mandate is national tourism marketing; content is promotional (E §6.4). |
| `baublatt.ch` | — / — → Tertiary / Not Independent | company | E §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `cstoredive.com` | — / — → Tertiary / Not Independent | company | E §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `prpg.digital` | — / — → Tertiary / Not Independent | company | E §6.2 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `healthdigest.com` | — / — → Tertiary / Not Independent | company | E §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `thedrive.com` | — / — → Tertiary / Not Independent | company | E §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `cornell.edu` | — / — → Secondary / Independent | academic | E §3.6 | Classified per review convention. |
| `mattioli1885journals.com` | — / — → Tertiary / Neutral | academic | E §6.3 + decision 17 | Classified per review; see note in entry. |
| `planet-wissen.de` | — / — → Secondary / Independent | media | E §6.2 | Classified per review; see note in entry. |
| `myclimate.org` | — / — → Secondary / Not Independent | ngo | E §3.7 | **§2.4 criterion 4** (commercial conflict of interest): sells carbon-offset services while advocating on climate policy. |
| `amnesty-todesstrafe.de` | — / — → Secondary / Independent | ngo | E §6.1 | Classified per review; see note in entry. |
| `progress.org.uk` | — / — → Secondary / Independent | ngo | E §6.1 | Classified per review; see note in entry. |
| `demokratiezentrum.org` | — / — → Secondary / Independent | ngo | E §3.7 | Classified per review convention. |
| `easyvote.ch` | — / — → Secondary / Independent | ngo | E §6.4 | Classified per review; see note in entry. |
| `chstiftung.ch` | — / — → Secondary / Not Independent | ngo | E §6.2 + decision 16 | **§2.4 criterion 2** (>50% state funding) **and criterion 1** (governance by government members): annual report 2025 — cantonal contributions CHF 5,097,615 of CHF 6,447,457 revenue = 79.1% (83.7% incl. SECO); foundation council = one government member per canton. |
| `amendmentsproject.org` | — / — → Secondary / Independent | academic | E §6.2 | Classified per review; see note in entry. |
| `treffpunkteuropa.de` | — / — → Tertiary / Not Independent | ngo | E §3.7 | ⚠️ **No numbered §2.4 criterion documented.** Classification rests on the Batch E §3.7 advocacy convention (programmatic advocacy line → NI; precedent `amadeu-antonio-stiftung.de`): magazine of the Junge Europäische Föderalisten (JEF), a pro-European advocacy organisation. Funding not examined. |
| `stiftung-berliner-mauer.de` | — / — → Secondary / Independent | other | E §6.2 | Classified per review; see note in entry. |
| `nationalww2museum.org` | — / — → Tertiary / Neutral | other | E §6.4 | Classified per review; see note in entry. |
| `snopes.com` | — / — → Secondary / Independent | media | E §3.9 | Classified per review convention. |
| `schweiz.blog` | — / — → Tertiary / Neutral | media | E §6.2 | Classified per review convention. |
| `politicalwire.com` | — / — → Tertiary / Neutral | media | E §6.2 | Classified per review; see note in entry. |
| `2mecs.de` | — / — → Tertiary / Neutral | other | E §6.2 | Classified per review convention. |
| `sajr.co.za` | — / — → Secondary / Independent | media | E §6.2 | Classified per review convention. |
| `winfuture.de` | — / — → Secondary / Independent | media | E §6.2 | Classified per review convention. |
| `atlantablackstar.com` | — / — → Secondary / Independent | media | E §6.2 | Classified per review convention. |
| `glarus-sued.ch` | — / — → Primary / Not Independent | government | E §6.4 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Official municipal site (checked by hand, Marc, 2026-11-23). |
| `schienenverkehr-schweiz.ch` | — / — → Tertiary / Neutral | other | E §4a + decision 18 | Classified per review; see note in entry. |
| `iea.blob.core.windows.net` | — / — → Primary / Independent | — | E §6.1 + decision 23.11. | Classified per review; see note in entry. |
| `csr-in-deutschland.de` | — / — → Primary / Not Independent | government | F §1 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. Imprint: *"© 2026 Bundesministerium für Arbeit und Soziales"* (F §1). |
| `theemancipator.org` | — / — → Secondary / Independent | media | F §1 | Classified per review; see note in entry. |
| `frontiersin.org` | — / — → Secondary / Independent | academic | F §1 | Classified per review convention. |
| `ntd.com` | — / — → Secondary / Not Independent | media | F §1 + decision 16 | **Media-group dependency:** same group as The Epoch Times (Epoch Media Group) with shared leadership (NBC News investigation, August 2019); About page calls The Epoch Times its *"sister media"*. ⚠️ None of the four §2.4 criteria matches verbatim; recorded as decided 2026-11-23 (decision 16). **§3.2 question 3:** a media outlet sharing ownership and leadership with any other outlet is assessed identically regardless of political direction. |
| `zukunft-braucht-erinnerung.de` | — / — → Tertiary / Neutral | other | F §1 | Classified per review convention. |
| `democracydocket.com` | — / — → Secondary / Not Independent | media | F §1 + decision 16 | **§2.4 criterion 4** (documented financial relationship with an actor that has a material stake in the claims covered): founder and publisher Marc Elias is a paid legal adviser to the Democratic National Committee (Bloomberg Law, 2026-08-04). **§3.2 question 3:** an equivalent outlet published by a paid adviser to the RNC would be classified identically. |
| `nps.gov` | — / — → Primary / Not Independent | government | F §3.1 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. US federal agency (Department of the Interior). |
| `mb.niedersachsen.de` | — / — → Primary / Not Independent | government | F §3.1 + decision 13 | **§2.4 criterion 1** (direct government oversight): the site is operated by a government body itself. State ministry; page title *"Nds. Ministerium für Bundes- und Europaangelegenheiten und Regionale Entwicklung"* (fetched 2026-11-23). |
| `armywarcollege.edu` | — / — → Secondary / Not Independent | academic | F §3.1 + decision 11 | **§2.4 criterion 1**: government-operated military college (US Army). Classified identically to the precedent `westpoint.edu` (secondary / NI / academic), decision 11. |
| `slate.com` | — / — → Secondary / Independent | media | F §3.2 | Classified per review convention. |
| `livemint.com` | — / — → Secondary / Independent | media | F §3.2 | Classified per review convention. |
| `finews.ch` | — / — → Secondary / Independent | media | F §3.2 | Classified per review convention. |
| `commercialappeal.com` | — / — → Secondary / Independent | media | F §3.2 | Classified per review convention. |
| `abc7ny.com` | — / — → Secondary / Independent | media | F §3.2 | Classified per review convention. |
| `fox5dc.com` | — / — → Secondary / Independent | media | F §3.2 | Classified per review convention. |
| `wjcl.com` | — / — → Secondary / Independent | media | F §3.2 | Classified per review convention. |
| `rfi.fr` | — / — → Secondary / Not Independent | media | F §3.3 | **§2.4 criterion 2**: part of France Médias Monde, the state-controlled company that also owns `france24.com`, whose entry documents 100% state appropriations. Same parent, same classification. |
| `mcgill.ca` | — / — → Secondary / Independent | academic | F §3.4 | Classified per review convention. |
| `vcu.edu` | — / — → Secondary / Independent | academic | F §3.4 | Classified per review convention. |
| `plos.org` | — / — → Secondary / Independent | academic | F §3.4 | Classified per review convention. |
| `poynter.org` | — / — → Secondary / Independent | academic | F §3.7 | Classified per review; see note in entry. |
| `taylorwessing.com` | — / — → Tertiary / Not Independent | company | F §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `twobirds.com` | — / — → Tertiary / Not Independent | company | F §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `osborneclarke.com` | — / — → Tertiary / Not Independent | company | F §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `legaltegrity.com` | — / — → Tertiary / Not Independent | company | F §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `eclear.com` | — / — → Tertiary / Not Independent | company | F §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `vattenfall.de` | — / — → Tertiary / Not Independent | company | F §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `unioncitizenship.com` | — / — → Tertiary / Not Independent | company | F §3.5 | **§2.4 criterion 4** (commercial interest): corporate source, registry convention *"Corporate source; not editorially independent."* (precedent `ubs.com`). |
| `unilad.com` | — / — → Tertiary / Neutral | media | F §3.6 | Classified per review convention. |
| `fiveable.me` | — / — → Tertiary / Neutral | other | F §3.6 | Classified per review convention. |
| `military.com` | — / — → Tertiary / Neutral | media | F §3.7 | Classified per review; see note in entry. |
| `normandy1944.info` | — / — → Tertiary / Neutral | other | F §3.6 | Classified per review convention. |
| `iamexpat.ch` | — / — → Tertiary / Neutral | media | F §3.6 | Classified per review convention. |
| `frontaliereticino.ch` | — / — → Tertiary / Neutral | media | F §3.6 | Classified per review convention. |
| `travelnews.ch` | — / — → Tertiary / Neutral | media | F §3.6 | Classified per review convention. |
| `moneycab.com` | — / — → Secondary / Independent | media | F §3.7 | Classified per review convention. |
| `vermoegenmagazin.de` | — / — → Tertiary / Neutral | media | F §3.6 | Classified per review convention. |
| `anwalt.org` | — / — → Tertiary / Neutral | other | F §3.6 | Classified per review convention. |
| `gfmag.com` | — / — → Secondary / Independent | media | F §3.7 | Classified per review; see note in entry. |

**Open governance items from this batch:**

- ⚠️ **§3.4 audit due by 2026-12-23** (111 domains > 10). The audit for `e6f02c6` (due 2026-08-01) is still outstanding.
- ⚠️ **Not Independent without a verbatim §2.4 criterion:** `ntd.com` (media-group dependency) and `treffpunkteuropa.de` (advocacy convention). Flagged for the next governance review.
- `geschichtewiki.wien.gv.at` is a wiki (with public contributions) registered with the planned `wien.gv.at` classification (primary). Its tier should be reviewed.
- `dailymail.co.uk` is **not** registered. HTTP check 2026-11-23: `https://www.dailymail.co.uk/` 301-redirects to `https://www.dailymail.com/home/index.html` (title *"UK Home | Daily Mail Online"*), so it is the same outlet. Unregistered URLs default to tertiary / neutral, which already equals the `dailymail.com` classification.
- Registry-wide side effect of the `windows.net` change: `extract_domain()` still reduces all Azure containers to `windows.net`, so for domain dedup in the rating, all Azure-hosted sources in one judgment count as one domain.

---

## 2026-08-06 — Fact corrections and one reclassification (3 domains)

Basis: the collision rule in force since 2026-08-06 — **(a)** same facts → keep the existing
entry; **(b)** changed or incorrect facts → the entry *must* be corrected, documented with date
and evidence. Cases 1 and 2 below are (b) fact corrections with no classification change.
Case 3 is **not** a fact correction but a genuine reclassification, and carries the individual
justification §3.3 requires.

No Batch-E candidate domains were added in this commit; the 79 proposals from
`registry_batch_e_duplicates.md` remain unapproved.

### 1. luzernerzeitung.ch — missing owner-concentration note

| Field     | Value |
|-----------|-------|
| Domain    | `luzernerzeitung.ch` |
| Change    | Secondary / Independent → Secondary / Independent (**unchanged**) |
| Type      | (b) fact correction — note added, classification untouched |
| Rationale | Ownership fact, not a judgement change. The entry is named *"Luzerner Zeitung (CH Media)"* but was the only one of the four registered CH-Media titles without the owner-concentration note the other three received in commit `e6f02c6` (2026-07-02). Evidence: the entry's own `name` field records the CH-Media affiliation; the note wording is copied verbatim from the `aargauerzeitung.ch` sibling. This is **not** a §2.4 finding — CH Media is a private publisher and the title remains editorially independent. The note exists so that citing several CH-Media titles is not mistaken for independent corroboration, per the Symmetry and Transparency Principles. |
| Commit    | `e40f115` |

Concurrent housekeeping in the same commit: the enumerated title list inside all four CH-Media
notes was extended so each entry names the other three (alphabetical, self excluded). Previously
the lists named only two of three siblings and omitted `luzernerzeitung.ch` entirely. Affected:
`aargauerzeitung.ch`, `schweizheute.ch`, `watson.ch`. **No tier or independence value changed on
any of them.**

⚠️ Known limitation, recorded deliberately: all four CH-Media notes live in the
`independence_note` field, which `apply_registry_override()` does **not** read
(`backend/sources/registries/__init__.py:140-143` copies only `affiliation_note`). These notes
are therefore documentation for reviewers and do not reach a judgment at runtime. Moving them to
`affiliation_note` would be a behaviour change and was left out of scope; it should be decided
separately for the whole class of independent-but-owner-concentrated sources.

### 2. gouv.fr — incomplete Stufe-1 note

| Field     | Value |
|-----------|-------|
| Domain    | `gouv.fr` |
| Change    | Primary / Not Independent → Primary / Not Independent (**unchanged**) |
| Type      | (b) fact correction — note completed, classification untouched |
| Old value | `"Official government institution of France."` |
| New value | `"Official government institution of France. Not editorially independent."` |
| Rationale | §2.4 criterion 1 (direct government oversight / ministerial control) — already the basis of the existing Not Independent classification, which is not being changed. The note was missing the second sentence of the standard Stufe-1 template documented in `docs/registry_review/Registry_Batch_D_Staatsquellen.md:11` and carried by 71 other entries (e.g. `gov.pl`, `bmi.gv.at`). Evidence: the template itself and the 71 conforming entries. A drafting omission, corrected for consistency. |
| Commit    | `e40f115` |

### 3. ipcc.ch — RECLASSIFICATION (individual justification per §3.3)

| Field     | Value |
|-----------|-------|
| Domain    | `ipcc.ch` |
| Change    | **Primary / Neutral → Primary / Not Independent** |
| Type      | Reclassification — not a fact correction |
| Commit    | `e40f115` |

**Old entry:**
```json
    {
      "name": "Intergovernmental Panel on Climate Change (IPCC)",
      "domain": "ipcc.ch",
      "tier": "primary",
      "is_independent": "neutral",
      "institution_type": "government",
      "country": "INT",
      "region": "INT"
    },
```

**New entry:**
```json
    {
      "name": "Intergovernmental Panel on Climate Change (IPCC)",
      "domain": "ipcc.ch",
      "tier": "primary",
      "is_independent": false,
      "institution_type": "government",
      "affiliation_note": "Intergovernmental body of the United Nations (WMO/UNEP); member states exercise political direction over the IPCC's mandate, work programme, and the line-by-line government approval of Summary for Policymakers texts. Structurally identical to un.org and who.int, both classified primary / not independent. The underlying assessment chapters are authored by scientists under scholarly standards and remain authoritative primary sources for the state of climate research; the approved policymaker summaries are negotiated documents. Reclassified 2026-08-06 from neutral to not independent to remove an unexplained exception to the standing UN rule (see REGISTRY_CHANGELOG.md).",
      "country": "INT",
      "region": "INT"
    },
```

**Rationale — §2.4 criterion 1 (direct government oversight / ministerial control).**
The IPCC is an intergovernmental body established by the WMO and UNEP. Member-state governments
exercise political direction over its mandate and work programme, and the Summary for
Policymakers is subject to line-by-line government approval before publication. This is the same
structural relationship as `un.org` (*"member states exercise political direction over mandates
and outputs"*) and `who.int` (*"UN specialized agency; member states exercise political direction
over mandates and health policy"*), both classified `primary / not independent`.

**Named evidence for the rule being applied:** `docs/registry_review/Registry_Review_301_Domains.md:26`
states the standing convention verbatim — *"Konsistent zur UN-Regel: nie 'independent'."* The
same document (line 32) proposed `ipcc.ch` as `P/N`, which is where the outlier originated. The
Neutral classification was never justified in the registry: the entry carried no note at all.

**§3.2 question 3 (direction test) — answered affirmatively.** The change moves in the same
direction irrespective of political association: it applies the identical criterion already
applied to `un.org`, `who.int`, `nato.int`, and `press.un.org`. An intergovernmental body whose
outputs are government-approved is classified Not Independent regardless of the policy area or
of whether GradedFacts agrees with its conclusions. `REGISTRY_GOVERNANCE.md` §6.1 is explicit
that a source may not retain Independent (or here, the more permissive Neutral) status because
its conclusions are considered correct. The scientific quality of the assessment reports is not
in question and is stated in the note — Not Independent describes the institutional
relationship, not the accuracy of the output (§2.3).

**§3.2 question 4 (scope) — answered; no retrospective note warranted.**
Neutral and Not Independent differ materially in the pipeline: a Neutral source is *"treated as
independent for threshold purposes"* (§2.2), whereas Not Independent is algorithmically
downgraded from Primary to Secondary (§1). Existing judgments citing `ipcc.ch` could therefore
have counted it toward an independence requirement it no longer satisfies.

A database check against production on 2026-08-06 found **0 active VERIFIED or DEBUNKED
judgments citing `ipcc.ch`**. No judgment's rating threshold depended on the old Neutral
classification, so the reclassification has no retroactive effect. **No scope review and no
retroactive note are required.** Recorded here as the answer to §3.2 question 4.

---

## 2026-07-02 — Registry batch review: +61 sources (retroactive entry per §4.4)

⚠️ **Reconstructed after the fact on 2026-08-06.** This batch was committed on 2026-07-02, before
`REGISTRY_CHANGELOG.md` existed. The entry below is reconstructed from the git commit and diff,
per `REGISTRY_GOVERNANCE.md` §4.4. It is **not** contemporaneous documentation, and the
per-domain rationales that §3.3 requires were never recorded — only the aggregate description
below can be reconstructed. This is a documented gap, not a complete record.

| Field     | Value |
|-----------|-------|
| Domain    | 61 domains (see commit diff) |
| Change    | `— / —` → various (new entries only) |
| Commit    | `e6f02c6` |

**Reconstructed scope, from the commit message and diff:**

- **+61 new source entries**, taking the registry from 716 to **777** entries. The diff against
  `registry.json` shows 614 insertions and 1 deletion; the single deleted line is the final line
  of the previously-last entry, re-emitted with a trailing comma to open the append. **No
  existing entry was modified or reclassified in that commit.**
- **CH-Media owner-concentration notes** added to `watson.ch`, `aargauerzeitung.ch`, and
  `schweizheute.ch`, recording sole Wanner ownership since 2026-04-01. (`luzernerzeitung.ch` was
  missed; corrected above on 2026-08-06.)
- **Blacklist additions** in `backend/sources/evaluator.py` (5 lines): `t.co`,
  `quora.com`, `blogspan.net`, `michael-mannheimer.net`, `michael-donth.de`.
- **5 conflicts resolved keep-existing** — five proposed domains already existed in the registry;
  the proposals were dropped and the existing classifications left untouched. The individual
  domains were not recorded and are no longer recoverable from the diff.
- 764 tests green at time of commit.

**Outstanding governance obligations from this batch:**

- ⚠️ **§3.4 audit overdue.** A batch expansion of more than 10 domains requires a §5 audit within
  30 days. The deadline was **2026-08-01**; no audit has been produced. `registry_audit.txt` at
  the project root reports `Total sources: 274` and pre-dates the 2.0.0 unified-registry merge,
  so it does not cover this batch.
- ⚠️ Per-domain rationales for the 61 additions were never recorded and cannot be reconstructed
  from the diff alone.

---

*GradedFacts — Registry integrity is a precondition for analytical integrity.*
