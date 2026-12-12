# Registry-Übersicht / Registry overview

Generated from `backend/sources/registries/registry.json` (commit `2874a5a`, Review follow-ups: agency false positives, consensus quality, BelTA, governance v1.3) — **907 entries**. Do not edit by hand; regenerate with `tools/registry_overview.py`.

Columns: domain · independence (I = independent, NI = not independent, neutral) · institution_type · name. For NI entries the `affiliation_note` is shown below the row.

**Blacklisted domains:** none of the registry entries is blacklisted — checked at generation time with the real `is_*_url()` predicates (all 5 blacklists) and enforced by `tests/test_evaluator.py::TestBlacklistsNeverOverlapRegistry`. The blacklists themselves are listed separately in the appendix, each marked BLACKLISTED; they are not registry entries.


## Primary (322) — I 106 · NI 215 · neutral 1

| domain | I/NI/neutral | institution_type | name |
|---|---|---|---|
| `abs.gov.au` | I | — | Australian Bureau of Statistics (ABS) |
| `acleddata.com` | I | academic | ACLED |
| `admin.ch` | NI | — | Swiss Federal Administration (admin.ch) |
| | ↳ *note:* admin.ch is the official web portal of the Swiss federal administration and serves as an umbrella domain for all federal departments and agencies. Content is produced directly by Federal Council departments and reflects current government policy. Individual agencies hosted under admin.ch — such as the Federal Statistical Office (bfs.admin.ch) and the Federal Chancellery (bk.admin.ch) — may have differing independence assessments; those are registered separately. The admin.ch root domain itself is not independent of the executive. | | |
| `aka.fi` | I | — | Academy of Finland (Suomen Akatemia) |
| `ambafrance.org` | NI | government | Ambassades de France (French embassy network) |
| | ↳ *note:* Official government institution of France. Not editorially independent. | | |
| `ams.at` | NI | government | Arbeitsmarktservice Österreich |
| | ↳ *note:* Austrian Public Employment Service; official labour-market data. Not independent for claims concerning its own performance, policy role, or government labour-market policy. | | |
| `anayasa.gov.tr` | NI | court | Anayasa Mahkemesi (Constitutional Court of Turkey) |
| | ↳ *note:* Official government institution of Turkey. Not editorially independent. Institutional independence subject to documented political pressure. Primary source for its own rulings and publications, not automatically for contested factual claims. | | |
| `archives.gov` | I | — | U.S. National Archives and Records Administration (NARA) |
| `arolsen-archives.org` | I | — | Arolsen Archives — International Center on Nazi Persecution |
| `assemblee-nationale.fr` | NI | parliament | Assemblée nationale |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `assembly.go.kr` | NI | parliament | National Assembly of the Republic of Korea (대한민국 국회) |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `asz.hu` | NI | audit_office | Állami Számvevőszék (State Audit Office of Hungary) |
| | ↳ *note:* Official government institution of Hungary. Not editorially independent. Government change: Péter Magyar was sworn in as Prime Minister on 9 May 2026, ending the Orbán government (Al Jazeera / Euronews, 2026-05-09). The pre-2026 'documented political pressure' classification was lifted on 2026-11-30 (Marc decision, REGISTRY_GOVERNANCE §3.6); soft state source pending an institution-by-institution review. | | |
| `auswaertiges-amt.de` | NI | government | Auswärtiges Amt (German Federal Foreign Office) |
| | ↳ *note:* Official government institution of Germany. Not editorially independent. | | |
| `avcr.cz` | I | — | AV ČR — Akademie věd České republiky (Czech Academy of Sciences) |
| `baks.bund.de` | NI | — | Bundesakademie für Sicherheitspolitik (BAKS) |
| | ↳ *note:* BAKS (Bundesakademie für Sicherheitspolitik) is a federal government training academy under the German Federal Ministry of Defence. Its publications and analyses reflect official German government security policy positions and are not editorially independent. Hard state source (intelligence / strategic communication: influence operations are part of the mandate) — never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `bancaditalia.it` | NI | central_bank | Banca d'Italia (Bank of Italy) |
| | ↳ *note:* Official government institution of Italy. Not editorially independent. | | |
| `bank.gov.ua` | NI | central_bank | Національний банк України (National Bank of Ukraine) |
| | ↳ *note:* Official government institution of Ukraine. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. | | |
| `bankofgreece.gr` | NI | central_bank | Bank of Greece (Τράπεζα της Ελλάδος) |
| | ↳ *note:* Official government institution of Greece. Not editorially independent. | | |
| `bde.es` | NI | central_bank | Banco de España (Bank of Spain) |
| | ↳ *note:* Official government institution of Spain. Not editorially independent. | | |
| `bea.gov` | I | — | Bureau of Economic Analysis |
| `belgium.be` | NI | government | Belgium.be — Belgian Federal Government Portal |
| | ↳ *note:* Official government institution of Belgium. Not editorially independent. | | |
| `bern.ch` | NI | government | City of Bern |
| | ↳ *note:* Official government institution of Switzerland. | | |
| `bfs.admin.ch` | I | — | Federal Statistical Office (BFS / OFS / UST) |
| `bger.ch` | I | — | Swiss Federal Supreme Court (Bundesgericht / Tribunal fédéral) |
| `bk.admin.ch` | NI | — | Federal Chancellery (Bundeskanzlei / Chancellerie fédérale) |
| | ↳ *note:* The Federal Chancellery is the general staff of the Federal Council (Switzerland's seven-member executive). It coordinates official government communications and publishes federal legislation via the Federal Gazette (Bundesblatt). Content reflects current Federal Council positions and policy communications. Reliable as an authoritative record of official federal decisions and legislation; not independent of the executive. | | |
| `bka.de` | NI | — | Bundeskriminalamt (BKA) — German Federal Criminal Police Office |
| | ↳ *note:* The Bundeskriminalamt is the German federal criminal investigation agency, operating under the authority of the Federal Ministry of the Interior (BMI). As a federal law enforcement body under direct ministerial supervision, it is not institutionally independent of the executive branch. Its annual crime statistics (Polizeiliche Kriminalstatistik, PKS) and situation reports are primary official records produced by career officials following established statistical methodology, but classification decisions, data collection scope, and public communication reflect the policy priorities of the federal interior ministry. Reliable as an authoritative primary source for official German federal crime data and police statistics; not independent of executive direction. | | |
| `bls.gov` | I | — | Bureau of Labor Statistics |
| `bmeia.gv.at` | NI | government | Bundesministerium für europäische und internationale Angelegenheiten (BMEIA) |
| | ↳ *note:* Official government institution of Austria. Not editorially independent. | | |
| `bmi.gv.at` | NI | election_authority | Bundesministerium für Inneres (Austrian Federal Ministry of Interior — Elections) |
| | ↳ *note:* Official government institution of Austria. Not editorially independent. | | |
| `bmluk.gv.at` | NI | government | Bundesministerium (BMLUK) |
| | ↳ *note:* Official government institution of Austria. Not editorially independent. | | |
| `bmwet.gv.at` | NI | government | Bundesministerium für Wirtschaft, Energie und Tourismus (BMWET) |
| | ↳ *note:* Official government institution of Austria. Not editorially independent. | | |
| `bmz.de` | NI | government | Bundesministerium für wirtschaftliche Zusammenarbeit und Entwicklung (BMZ) |
| | ↳ *note:* Official government institution of Germany. Not editorially independent. | | |
| `bnr.ro` | NI | central_bank | Banca Națională a României (National Bank of Romania) |
| | ↳ *note:* Official government institution of Romania. Not editorially independent. | | |
| `boi.org.il` | NI | central_bank | בנק ישראל (Bank of Israel) |
| | ↳ *note:* Official government institution of Israel. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. | | |
| `boj.or.jp` | NI | central_bank | 日本銀行 (Bank of Japan) |
| | ↳ *note:* Official government institution of Japan. Not editorially independent. | | |
| `bok.or.kr` | NI | central_bank | 한국은행 (Bank of Korea) |
| | ↳ *note:* Official government institution of South Korea. Not editorially independent. | | |
| `bportugal.pt` | NI | central_bank | Banco de Portugal |
| | ↳ *note:* Official government institution of Portugal. Not editorially independent. | | |
| `brandenburg.de` | NI | government | State of Brandenburg |
| | ↳ *note:* Official government institution of Germany. | | |
| `bund.de` | NI | government | German Federal Government Portal (Bund.de) |
| | ↳ *note:* Official government institution of Germany. | | |
| `bundesarchiv.de` | I | — | Bundesarchiv (German Federal Archives) |
| `bundesbank.de` | NI | central_bank | Deutsche Bundesbank |
| | ↳ *note:* Official government institution of Germany. | | |
| `bundesfinanzministerium.de` | NI | government | Bundesfinanzministerium (Federal Ministry of Finance) |
| | ↳ *note:* Official government institution of Germany. | | |
| `bundesgericht.ch` | I | — | Swiss Federal Supreme Court — bundesgericht.ch |
| `bundeskanzler.de` | NI | government | Bundeskanzler (German Federal Chancellor) |
| | ↳ *note:* Official government institution of Germany. Not editorially independent. | | |
| `bundesnetzagentur.de` | NI | government | Bundesnetzagentur (Federal Network Agency) |
| | ↳ *note:* Official government institution of Germany. | | |
| `bundesregierung.de` | NI | — | Bundesregierung (German Federal Government) |
| | ↳ *note:* bundesregierung.de is the official website of the German Federal Government (Bundesregierung), operated by the Federal Press Office (Bundespresseamt). Content is produced directly by the Federal Government and its departments and reflects current government policy, press releases, and official statements. Reliable as an authoritative primary source for official German federal government positions, policy announcements, and decisions; not independent of the executive, as content is editorial communications of the governing coalition. | | |
| `bundestag.de` | NI | parliament | Deutscher Bundestag |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `bundesumweltministerium.de` | NI | government | Bundesumweltministerium (BMUV) |
| | ↳ *note:* Official government institution of Germany. Not editorially independent. | | |
| `bundesverfassungsgericht.de` | I | — | Bundesverfassungsgericht (Federal Constitutional Court) |
| `bverwg.de` | NI | court | Bundesverwaltungsgericht (Federal Administrative Court) |
| | ↳ *note:* Official government institution of Germany. | | |
| `c-span.org` | I | — | C-SPAN |
| `camera.it` | NI | parliament | Camera dei Deputati (Italian Chamber of Deputies) |
| | ↳ *note:* Official government institution of Italy. Not editorially independent. | | |
| `cbo.gov` | I | — | Congressional Budget Office |
| `cbr.ru` | NI | central_bank | Банк России (Bank of Russia) |
| | ↳ *note:* Official government institution of Russia. State-controlled; party to an ongoing armed conflict; data reliability independently disputed. | | |
| `cbs.gov.il` | NI | statistics_agency | הלשכה המרכזית לסטטיסטיקה (Central Bureau of Statistics of Israel) |
| | ↳ *note:* Official government institution of Israel. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. | | |
| `cbs.nl` | I | — | Statistics Netherlands (CBS — Centraal Bureau voor de Statistiek) |
| `ccr.ro` | NI | court | Curtea Constituțională a României (Constitutional Court of Romania) |
| | ↳ *note:* Official government institution of Romania. Not editorially independent. | | |
| `ccu.gov.ua` | NI | court | Конституційний Суд України (Constitutional Court of Ukraine) |
| | ↳ *note:* Official government institution of Ukraine. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. Primary source for its own rulings and publications, not automatically for contested factual claims. | | |
| `cdep.ro` | NI | parliament | Camera Deputaților — Romanian Chamber of Deputies |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `census.gov` | I | — | US Census Bureau |
| `ch-info.swiss` | NI | government | Switzerland Info Portal (ch-info.swiss) |
| | ↳ *note:* Official government institution of Switzerland. | | |
| `ch.ch` | NI | government | Swiss Federal Portal (ch.ch) |
| | ↳ *note:* Official government institution of Switzerland. | | |
| `cia.gov` | NI | government | Central Intelligence Agency (CIA) |
| | ↳ *note:* Official government institution of the United States. Hard state source (intelligence / strategic communication: influence operations are part of the mandate) — never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `cikrf.ru` | NI | election_authority | Центральная избирательная комиссия РФ (Central Election Commission of Russia) |
| | ↳ *note:* Official government institution of Russia. State-controlled; party to an ongoing armed conflict; data reliability independently disputed. | | |
| `climate.gov` | NI | government | NOAA Climate.gov |
| | ↳ *note:* Official government institution of the United States. | | |
| `cnb.cz` | NI | central_bank | Česká národní banka (Czech National Bank) |
| | ↳ *note:* Official government institution of Czech Republic. Not editorially independent. | | |
| `cne.pt` | NI | election_authority | Comissão Nacional de Eleições (Portuguese National Electoral Commission) |
| | ↳ *note:* Official government institution of Portugal. Not editorially independent. | | |
| `cnr.it` | I | — | CNR — Consiglio Nazionale delle Ricerche |
| `cnrs.fr` | I | — | CNRS — Centre National de la Recherche Scientifique |
| `coe.int` | I | — | Council of Europe |
| `congreso.es` | NI | parliament | Congreso de los Diputados — Spanish Congress of Deputies |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `congress.gov` | NI | parliament | Congress.gov — US Congressional Records |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `conseil-constitutionnel.fr` | I | — | Conseil constitutionnel |
| `consilium.europa.eu` | NI | — | Council of the European Union (consilium.europa.eu) |
| | ↳ *note:* The Council of the European Union (Council of the EU) is one of the two main legislative bodies of the EU, representing the governments of EU member states. It is a directly political institution: its content represents the negotiated positions of member-state governments and the EU executive machinery. Not independent of EU policy direction — its conclusions, regulations, and directives are the product of member-state government negotiations. Reliable as an authoritative primary source for official EU Council decisions, adopted legislation, Council conclusions, and treaty amendments; not independent of the executive and legislative interests of EU member-state governments. | | |
| `const-court.be` | NI | court | Grondwettelijk Hof / Cour constitutionnelle (Belgian Constitutional Court) |
| | ↳ *note:* Official government institution of Belgium. Not editorially independent. | | |
| `corteconti.it` | NI | audit_office | Corte dei Conti (Italian Court of Auditors) |
| | ↳ *note:* Official government institution of Italy. Not editorially independent. | | |
| `cortecostituzionale.it` | I | — | Corte Costituzionale — Italian Constitutional Court |
| `courdecassation.fr` | I | — | Cour de cassation (French Court of Cassation) |
| `court.gov.cn` | NI | court | 中华人民共和国最高人民法院 (Supreme People's Court of China) |
| | ↳ *note:* Official government institution of China. State-controlled; data reliability independently disputed. Primary source for its own rulings and publications, not automatically for contested factual claims. | | |
| `courts.go.jp` | NI | court | 裁判所 (Courts of Japan) |
| | ↳ *note:* Official government institution of Japan. Not editorially independent. | | |
| `csic.es` | I | — | CSIC — Consejo Superior de Investigaciones Científicas |
| `cso.ie` | I | — | Central Statistics Office Ireland (CSO) |
| `csr-in-deutschland.de` | NI | other | CSR in Deutschland (BMAS) |
| | ↳ *note:* Official government institution of Germany. Not editorially independent. Promotional or interest-representation body, not an information authority: never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `ctbto.org` | I | — | CTBTO — Comprehensive Nuclear-Test-Ban Treaty Organization |
| `curia.europa.eu` | I | — | Court of Justice of the EU (CJEU / EuGH) and General Court (EuG) |
| `cvk.gov.ua` | NI | election_authority | Центральна виборча комісія (Central Election Commission of Ukraine) |
| | ↳ *note:* Official government institution of Ukraine. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. | | |
| `czso.cz` | I | — | Czech Statistical Office (CZSO — Český statistický úřad) |
| `dekamer.be` | NI | parliament | De Kamer (Belgian Chamber of Representatives, Dutch) |
| | ↳ *note:* Official government institution of Belgium. Not editorially independent. | | |
| `delaware.gov` | NI | government | State of Delaware |
| | ↳ *note:* Official government institution of the United States. | | |
| `destatis.de` | I | — | Statistisches Bundesamt (Destatis) |
| `dff.dk` | I | — | DFF — Danmarks Frie Forskningsfond (Independent Research Fund Denmark) |
| `dfg.de` | I | — | Deutsche Forschungsgemeinschaft (DFG) |
| `dhs.gov` | NI | government | U.S. Department of Homeland Security |
| | ↳ *note:* Official government institution of the United States. | | |
| `dievolkswirtschaft.ch` | NI | government | Die Volkswirtschaft (SECO) |
| | ↳ *note:* Swiss State Secretariat for Economic Affairs (SECO) publication; government-published economic journal. | | |
| `dnb.nl` | NI | central_bank | De Nederlandsche Bank (Dutch Central Bank) |
| | ↳ *note:* Official government institution of Netherlands. Not editorially independent. | | |
| `domstol.dk` | NI | court | Danmarks Domstole (Danish Courts) |
| | ↳ *note:* Official government institution of Denmark. Not editorially independent. | | |
| `domstol.se` | NI | court | Sveriges Domstolar (Swedish Courts) |
| | ↳ *note:* Official government institution of Sweden. Not editorially independent. | | |
| `dst.dk` | I | — | Statistics Denmark (Danmarks Statistik) |
| `duma.gov.ru` | NI | parliament | Государственная Дума (State Duma of the Russian Federation) |
| | ↳ *note:* Official government institution of Russia. State-controlled; party to an ongoing armed conflict; data reliability independently disputed. | | |
| `ec.europa.eu` | NI | — | European Commission |
| | ↳ *note:* The European Commission is the EU's political executive body. Commissioners are nominated by member state governments and subject to a political program (agenda) voted by the European Parliament. Press releases, policy proposals, and communications represent the current Commission's political priorities and are not independent analysis. Reliable as the primary source for the authentic text of EU regulations, directives, and decisions; not reliable for independent assessment of those measures. | | |
| `ecb.europa.eu` | I | — | European Central Bank (ECB) |
| `echr.coe.int` | I | — | European Court of Human Rights (ECHR / EGMR) |
| `eduskunta.fi` | NI | parliament | Eduskunta — Finnish Parliament |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `eeas.europa.eu` | NI | — | European External Action Service (EEAS) |
| | ↳ *note:* The EEAS is the EU's diplomatic service. It operates under the direct political authority of the High Representative of the Union for Foreign Affairs and Security Policy, who simultaneously serves as a Vice-President of the European Commission. EEAS publications represent official EU foreign policy positions, not independent analysis of international events. | | |
| `eerstekamer.nl` | NI | parliament | Eerste Kamer (Dutch Senate) |
| | ↳ *note:* Official government institution of Netherlands. Not editorially independent. | | |
| `eia.gov` | I | — | U.S. Energy Information Administration (EIA) |
| `einsteinfoundation.de` | NI | other | Einstein Foundation Berlin |
| | ↳ *note:* Publicly funded science-promotion foundation; primary source for its own programs, funding decisions and institutional statements, not independent for assessments of its own activity or funded projects. | | |
| `elidek.gr` | I | — | ELIDEK — Hellenic Foundation for Research and Innovation |
| `epa.gov` | NI | government | US Environmental Protection Agency |
| | ↳ *note:* US federal environmental agency; primary source for EPA actions, regulatory documents, enforcement and datasets. Not independent for claims concerning US government policy, EPA decisions, or politically contested regulation. | | |
| `europa.eu` | NI | government | European Union Official Portal |
| | ↳ *note:* Official institution of the European Union. | | |
| `europarl.europa.eu` | NI | parliament | European Parliament |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `eurostat.ec.europa.eu` | NI | — | Eurostat — Statistical Office of the European Union |
| | ↳ *note:* Eurostat is a Directorate-General of the European Commission and thus structurally part of the EU executive. While it follows the European Statistics Code of Practice and professional statistical standards, it operates under the authority of the European Commission and its statistical outputs can, in principle, be influenced by EU institutional priorities. Comparable to a national statistical office embedded within a government ministry rather than an arm's-length agency. Reliable as an authoritative record of official EU-wide statistics; not fully independent of EU policy direction. | | |
| `fao.org` | I | — | FAO — Food and Agriculture Organization of the United Nations |
| `fbi.gov` | NI | government | Federal Bureau of Investigation (FBI) |
| | ↳ *note:* Official government institution of the United States. Hard state source: listed in the compromised-institution registry (documented political pressure) — never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `fct.pt` | I | — | FCT — Fundação para a Ciência e a Tecnologia |
| `federalregister.gov` | I | — | Federal Register |
| `federalreserve.gov` | I | — | Federal Reserve |
| `finland.fi` | NI | government | Finnish Government Portal (finland.fi) |
| | ↳ *note:* Official government institution of Finland. | | |
| `frankfurt.de` | NI | government | City of Frankfurt am Main |
| | ↳ *note:* Official government institution of Germany. | | |
| `fred.stlouisfed.org` | I | — | Federal Reserve Economic Data (FRED) |
| `ft.dk` | NI | parliament | Folketing — Danish Parliament |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `gao.gov` | I | — | Government Accountability Office |
| `ghi-dc.org` | I | — | German Historical Institute Washington DC (GHI) |
| `glarus-sued.ch` | NI | government | Gemeinde Glarus Süd |
| | ↳ *note:* Official government institution of Switzerland. Not editorially independent. | | |
| `gouv.fr` | NI | government | French Government Portal (gouv.fr) |
| | ↳ *note:* Official government institution of France. Not editorially independent. | | |
| `gov.cn` | NI | government | 中华人民共和国中央人民政府 (Central People's Government of China) |
| | ↳ *note:* Official government institution of China. State-controlled; data reliability independently disputed. | | |
| `gov.gr` | NI | government | gov.gr — Greek Government Portal |
| | ↳ *note:* Official government institution of Greece. Not editorially independent. | | |
| `gov.il` | NI | government | gov.il — Israeli Government Portal |
| | ↳ *note:* Official government institution of Israel. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. | | |
| `gov.pl` | NI | government | gov.pl — Polish Government Portal |
| | ↳ *note:* Official government institution of Poland. Not editorially independent. | | |
| `gov.ro` | NI | government | Guvernul României — Romanian Government Portal |
| | ↳ *note:* Official government institution of Romania. Not editorially independent. | | |
| `gov.sa` | NI | — | Saudi Arabia Government Portal |
| | ↳ *note:* gov.sa is the official portal of the Government of the Kingdom of Saudi Arabia, operated under the authority of the Saudi state. Saudi Arabia is an absolute monarchy with no elected parliament, no independent press, and no formal separation between government authority and the state's editorial control over official communications. Official statistics and policy data published on this portal are primary official records of the Saudi government but are not independent of political direction from the ruling Royal Family and government ministries. Data on politically sensitive topics — including oil production figures, human rights, demographic data, and official financial flows — should be cross-referenced with international sources (OPEC, IMF, UN bodies) where available. | | |
| `gov.uk` | NI | — | Gov.uk |
| | ↳ *note:* Gov.uk is the official UK government website, publishing policy documents, guidance, and official statistics across all departments. Content represents current government policy and communications and is not independent of the executive. Useful as an authoritative primary source for official government decisions, legislation, and announcements; not a source of independent analysis. | | |
| `government.nl` | NI | government | Dutch Government Portal (government.nl) |
| | ↳ *note:* Official government institution of the Netherlands. | | |
| `government.ru` | NI | government | Правительство Российской Федерации (Government of Russia) |
| | ↳ *note:* Official government institution of Russia. State-controlled; party to an ongoing armed conflict; data reliability independently disputed. | | |
| `governo.it` | NI | government | Governo Italiano — Italian Government Portal |
| | ↳ *note:* Official government institution of Italy. Not editorially independent. | | |
| `govt.nz` | NI | government | New Zealand Government Portal (govt.nz) |
| | ↳ *note:* Official government institution of New Zealand. | | |
| `gwu.edu` | I | — | George Washington University / National Security Archive |
| `hellenicparliament.gr` | NI | parliament | Hellenic Parliament (Βουλή των Ελλήνων) |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `hogeraad.nl` | NI | court | Hoge Raad der Nederlanden (Supreme Court of the Netherlands) |
| | ↳ *note:* Official government institution of Netherlands. Not editorially independent. | | |
| `house.gov` | NI | parliament | U.S. House of Representatives |
| | ↳ *note:* Official government institution of the United States. | | |
| `houseofswitzerland.org` | NI | other | House of Switzerland (Presence Switzerland / EDA) |
| | ↳ *note:* Official government institution of Switzerland. Promotional or interest-representation body, not an information authority: never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `iaea.org` | I | — | IAEA — International Atomic Energy Agency |
| `ibge.gov.br` | I | — | IBGE — Instituto Brasileiro de Geografia e Estatística |
| `icc-cpi.int` | I | — | International Criminal Court (ICC) |
| `icrc.org` | I | — | International Committee of the Red Cross (ICRC) |
| `iea.blob.core.windows.net` | I | — | International Energy Agency (IEA) — report storage (Azure) |
| `iea.org` | I | — | International Energy Agency (IEA) |
| `ilo.org` | I | — | ILO — International Labour Organization |
| `indec.gob.ar` | I | — | INDEC — Instituto Nacional de Estadística y Censos (Argentina) |
| `ine.es` | I | — | INE — Instituto Nacional de Estadística (Spain) |
| `ine.pt` | I | — | INE Portugal — Instituto Nacional de Estatística |
| `insee.fr` | I | — | INSEE (Institut national de la statistique et des études économiques) |
| `insse.ro` | I | — | National Institute of Statistics Romania (INSSE — Institutul Național de Statistică) |
| `interno.gov.it` | NI | election_authority | Ministero dell'Interno (Italian Ministry of the Interior — Elections) |
| | ↳ *note:* Official government institution of Italy. Not editorially independent. | | |
| `ipcc.ch` | NI | government | Intergovernmental Panel on Climate Change (IPCC) |
| | ↳ *note:* Intergovernmental body of the United Nations (WMO/UNEP); member states exercise political direction over the IPCC's mandate, work programme, and the line-by-line government approval of Summary for Policymakers texts. Structurally identical to un.org and who.int, both classified primary / not independent. The underlying assessment chapters are authored by scientists under scholarly standards and remain authoritative primary sources for the state of climate research; the approved policymaker summaries are negotiated documents. Reclassified 2026-08-06 from neutral to not independent to remove an unexplained exception to the standing UN rule (see REGISTRY_CHANGELOG.md). | | |
| `istat.it` | I | — | ISTAT — National Institute of Statistics, Italy (Istituto nazionale di statistica) |
| `iwm.org.uk` | I | — | Imperial War Museum (IWM) |
| `jfklibrary.org` | neutral | academic | John F. Kennedy Presidential Library |
| `jsps.go.jp` | I | — | JSPS — Japan Society for the Promotion of Science (日本学術振興会) |
| `justice.gov` | NI | government | U.S. Department of Justice |
| | ↳ *note:* Official government institution of the United States. Hard state source: listed in the compromised-institution registry (documented political pressure) — never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `kantei.go.jp` | NI | government | 首相官邸 (Prime Minister's Office of Japan) |
| | ↳ *note:* Official government institution of Japan. Not editorially independent. | | |
| `kiesraad.nl` | NI | election_authority | Kiesraad (Dutch Electoral Council) |
| | ↳ *note:* Official government institution of Netherlands. Not editorially independent. | | |
| `kmu.gov.ua` | NI | government | Кабінет Міністрів України (Cabinet of Ministers of Ukraine) |
| | ↳ *note:* Official government institution of Ukraine. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. | | |
| `knaw.nl` | I | — | KNAW — Koninklijke Nederlandse Akademie van Wetenschappen |
| `knesset.gov.il` | NI | parliament | הכנסת (Knesset — Israeli Parliament) |
| | ↳ *note:* Official government institution of Israel. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. | | |
| `korea.kr` | NI | government | 대한민국 정책브리핑 (Korean Government Policy Briefing Portal) |
| | ↳ *note:* Official government institution of South Korea. Not editorially independent. | | |
| `korkeinoikeus.fi` | NI | court | Korkein oikeus (Supreme Court of Finland) |
| | ↳ *note:* Official government institution of Finland. Not editorially independent. | | |
| `kormany.hu` | NI | government | Kormány.hu — Hungarian Government Portal |
| | ↳ *note:* Official government institution of Hungary. Not editorially independent. Government change: Péter Magyar was sworn in as Prime Minister on 9 May 2026, ending the Orbán government (Al Jazeera / Euronews, 2026-05-09). The pre-2026 'documented political pressure' classification was lifted on 2026-11-30 (Marc decision, REGISTRY_GOVERNANCE §3.6); soft state source pending an institution-by-institution review. | | |
| `kostat.go.kr` | I | statistics_agency | Statistics Korea (통계청) |
| `kremlin.ru` | NI | government | Kremlin — Russian Presidential Administration |
| | ↳ *note:* Official Russian presidential administration. State-controlled; party to an ongoing armed conflict; primary source only for official Russian statements, not for contested facts. | | |
| `ksh.hu` | NI | statistics_agency | Központi Statisztikai Hivatal (Hungarian Central Statistical Office) |
| | ↳ *note:* Official government institution of Hungary. Not editorially independent. Government change: Péter Magyar was sworn in as Prime Minister on 9 May 2026, ending the Orbán government (Al Jazeera / Euronews, 2026-05-09). The pre-2026 'documented political pressure' classification was lifted on 2026-11-30 (Marc decision, REGISTRY_GOVERNANCE §3.6); soft state source pending an institution-by-institution review. | | |
| `ksrf.ru` | NI | court | Конституционный Суд РФ (Constitutional Court of Russia) |
| | ↳ *note:* Official government institution of Russia. State-controlled; party to an ongoing armed conflict; data reliability independently disputed. Primary source for its own rulings and publications, not automatically for contested factual claims. | | |
| `kva.se` | I | — | KVA — Kungliga Vetenskapsakademien (Royal Swedish Academy of Sciences) |
| `lachambre.be` | NI | parliament | La Chambre (Belgian Chamber of Representatives, French) |
| | ↳ *note:* Official government institution of Belgium. Not editorially independent. | | |
| `lamoncloa.gob.es` | NI | government | La Moncloa — Spanish Government Portal |
| | ↳ *note:* Official government institution of Spain. Not editorially independent. | | |
| `loc.gov` | NI | government | Library of Congress |
| | ↳ *note:* Official government institution of the United States. | | |
| `mb.niedersachsen.de` | NI | government | Niedersächsisches Ministerium für Bundes- und Europaangelegenheiten und Regionale Entwicklung |
| | ↳ *note:* Official government institution of Germany. Not editorially independent. | | |
| `mit.edu` | I | — | MIT — Massachusetts Institute of Technology |
| `mnb.hu` | NI | central_bank | Magyar Nemzeti Bank (Hungarian National Bank) |
| | ↳ *note:* Official government institution of Hungary. Not editorially independent. Government change: Péter Magyar was sworn in as Prime Minister on 9 May 2026, ending the Orbán government (Al Jazeera / Euronews, 2026-05-09). The pre-2026 'documented political pressure' classification was lifted on 2026-11-30 (Marc decision, REGISTRY_GOVERNANCE §3.6); soft state source pending an institution-by-institution review. | | |
| `mta.hu` | I | — | MTA — Magyar Tudományos Akadémia (Hungarian Academy of Sciences) |
| `nas.gov.ua` | I | — | National Academy of Sciences of Ukraine (NAN Ukrainy) |
| `nasa.gov` | NI | government | NASA — National Aeronautics and Space Administration |
| | ↳ *note:* Official government institution of the United States. | | |
| `nationalarchives.gov.uk` | I | — | The National Archives (UK) |
| `nationalbanken.dk` | NI | central_bank | Danmarks Nationalbank (Danish Central Bank) |
| | ↳ *note:* Official government institution of Denmark. Not editorially independent. | | |
| `nationalmuseum.ch` | NI | government | Schweizerisches Nationalmuseum |
| | ↳ *note:* Swiss National Museum; federal cultural institution, not editorially independent. | | |
| `nbb.be` | NI | central_bank | Nationale Bank van België / Banque Nationale de Belgique |
| | ↳ *note:* Official government institution of Belgium. Not editorially independent. | | |
| `nbp.pl` | NI | central_bank | Narodowy Bank Polski (National Bank of Poland) |
| | ↳ *note:* Official government institution of Poland. Not editorially independent. | | |
| `ndl.go.jp` | I | — | National Diet Library Japan (国立国会図書館) |
| `nec.go.kr` | NI | election_authority | 중앙선거관리위원회 (National Election Commission of Korea) |
| | ↳ *note:* Official government institution of South Korea. Not editorially independent. | | |
| `newyorkfed.org` | NI | central_bank | Federal Reserve Bank of New York |
| | ↳ *note:* Official government institution of the United States. | | |
| `nih.gov` | NI | government | National Institutes of Health (NIH) |
| | ↳ *note:* Official government institution of the United States. | | |
| `nik.gov.pl` | NI | audit_office | Najwyższa Izba Kontroli (Supreme Audit Office of Poland) |
| | ↳ *note:* Official government institution of Poland. Not editorially independent. | | |
| `nku.cz` | NI | audit_office | Nejvyšší kontrolní úřad (Supreme Audit Office of the Czech Republic) |
| | ↳ *note:* Official government institution of Czech Republic. Not editorially independent. | | |
| `norden.org` | NI | government | Nordic Council of Ministers (Norden.org) |
| | ↳ *note:* Official institution of the Nordic Council of Ministers. | | |
| `npc.gov.cn` | NI | parliament | 全国人民代表大会 (National People's Congress of China) |
| | ↳ *note:* Official government institution of China. State-controlled; data reliability independently disputed. | | |
| `nps.gov` | NI | government | National Park Service |
| | ↳ *note:* Official government institution of the United States. Not editorially independent. | | |
| `nrf.re.kr` | I | — | NRF — National Research Foundation of Korea (한국연구재단) |
| `nrw.de` | NI | government | State of North Rhine-Westphalia |
| | ↳ *note:* Official government institution of Germany. | | |
| `oecd.org` | I | — | OECD — Organisation for Economic Co-operation and Development |
| `oenb.at` | NI | central_bank | Oesterreichische Nationalbank (Austrian National Bank) |
| | ↳ *note:* Official government institution of Austria. Not editorially independent. | | |
| `oesterreich.gv.at` | NI | government | oesterreich.gv.at — Austrian Government Portal |
| | ↳ *note:* Official government institution of Austria. Not editorially independent. | | |
| `ohchr.org` | NI | — | OHCHR — Office of the UN High Commissioner for Human Rights |
| | ↳ *note:* The Office of the High Commissioner for Human Rights is part of the UN Secretariat and thus structurally subordinate to the UN Secretary-General. While it operates with significant professional independence in practice, it is not fully independent of UN political processes. The High Commissioner is appointed by the Secretary-General with confirmation by the General Assembly, creating exposure to member-state political pressure. OHCHR investigations and reports follow professional standards and have demonstrated a willingness to criticise powerful member states, but its structural embeddedness in the UN political system means it cannot be classified as fully independent. Its reports are authoritative primary sources for UN human rights findings but should be read with awareness of the political constraints under which the office operates. | | |
| `ojp.gov` | NI | government | Office of Justice Programs (OJP) |
| | ↳ *note:* Official government institution of the United States. | | |
| `ombudsman.europa.eu` | I | — | European Ombudsman |
| `ons.gov.uk` | I | — | Office for National Statistics (ONS) |
| `opcw.org` | I | — | OPCW — Organisation for the Prohibition of Chemical Weapons |
| `opendata.swiss` | NI | — | opendata.swiss (Swiss Government Open Data Portal) |
| | ↳ *note:* opendata.swiss is the official central open government data portal of the Swiss Confederation, operated by the Federal Archives (Bundesarchiv) on behalf of all Swiss federal agencies, cantons, and communes. Content is produced directly by federal and cantonal government bodies and reflects official government datasets. Reliable as an authoritative primary source for official Swiss government data; not independent of the executive, as all datasets originate from government institutions with a stake in the information they publish. | | |
| `osce.org` | I | — | OSCE — Organization for Security and Co-operation in Europe |
| `pacer.gov` | I | — | PACER — Public Access to Court Electronic Records |
| `pan.pl` | I | — | PAN — Polska Akademia Nauk |
| `parlament.ch` | NI | parliament | Swiss Parliament (Parlament.ch) |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `parlament.gv.at` | NI | parliament | Österreichisches Parlament |
| | ↳ *note:* Official government institution of Austria. Not editorially independent. | | |
| `parlament.hu` | NI | parliament | Országgyűlés — Hungarian National Assembly |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `parlamento.it` | NI | parliament | Parlamento Italiano |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `parlamento.pt` | NI | parliament | Assembleia da República — Portuguese Parliament |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `parliament.uk` | NI | parliament | UK Parliament |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `pbc.gov.cn` | NI | central_bank | 中国人民银行 (People's Bank of China) |
| | ↳ *note:* Official government institution of China. State-controlled; data reliability independently disputed. | | |
| `pkw.gov.pl` | NI | election_authority | Państwowa Komisja Wyborcza (Polish National Electoral Commission) |
| | ↳ *note:* Official government institution of Poland. Not editorially independent. | | |
| `portal.ksh.hu` | NI | — | Hungarian Central Statistical Office (KSH — Központi Statisztikai Hivatal) |
| | ↳ *note:* The Hungarian Central Statistical Office (KSH) has faced documented concerns about restricted institutional independence under the Orbán government. While KSH continues to produce official statistics that largely conform to Eurostat methodological standards, political influence on institutional appointments and methodological choices has been documented by independent researchers and EU bodies. Its data should be cross-referenced with Eurostat harmonised figures where available, particularly on politically sensitive indicators such as migration, poverty, and fiscal data. Government change: Péter Magyar was sworn in as Prime Minister on 9 May 2026, ending the Orbán government (Al Jazeera / Euronews, 2026-05-09). The pre-2026 'documented political pressure' classification was lifted on 2026-11-30 (Marc decision, REGISTRY_GOVERNANCE §3.6); soft state source pending an institution-by-institution review. | | |
| `portugal.gov.pt` | NI | government | República Portuguesa — Portuguese Government Portal |
| | ↳ *note:* Official government institution of Portugal. Not editorially independent. | | |
| `press.un.org` | NI | — | UN Press (United Nations Department of Global Communications) |
| | ↳ *note:* UN Press is the official communications service of the United Nations Secretariat, operated by the Department of Global Communications. It publishes official UN press releases, summaries of Security Council and General Assembly meetings, resolutions as adopted, and statements by the Secretary-General and senior UN officials. As part of the UN Secretariat, it is structurally subordinate to the Secretary-General and is not editorially independent of the UN's political leadership. It is nonetheless the authoritative primary source for official UN resolutions, meeting records, and institutional statements — content that should be read as representing the formal position of the UN system rather than as independent analysis. | | |
| `psp.cz` | NI | parliament | PSP — Poslanecká sněmovna (Czech Chamber of Deputies) |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `publications.europa.eu` | I | — | EU Publications Office |
| `rada.gov.ua` | NI | parliament | Verkhovna Rada — Ukrainian Parliament |
| | ↳ *note:* Parliament (legislature) of Ukraine. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. Hard state source: never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `rechnungshof.gv.at` | NI | audit_office | Rechnungshof (Austrian Court of Audit) |
| | ↳ *note:* Official government institution of Austria. Not editorially independent. | | |
| `rechtspraak.nl` | I | — | Rechtspraak — Dutch Courts (De Rechtspraak) |
| `regeringen.se` | NI | government | Regeringen — Swedish Government Portal |
| | ↳ *note:* Official government institution of Sweden. Not editorially independent. | | |
| `regiosuisse.ch` | NI | government | Regiosuisse (Swiss Regional Policy, SECO) |
| | ↳ *note:* Swiss regional development programme (SECO / Federal Department of Economic Affairs); government institution. | | |
| `rekenkamer.nl` | NI | audit_office | Algemene Rekenkamer (Dutch Court of Audit) |
| | ↳ *note:* Official government institution of Netherlands. Not editorially independent. | | |
| `rigsrevisionen.dk` | NI | audit_office | Rigsrevisionen (National Audit Office of Denmark) |
| | ↳ *note:* Official government institution of Denmark. Not editorially independent. | | |
| `rijksoverheid.nl` | NI | government | Rijksoverheid — Dutch Government Portal |
| | ↳ *note:* Official government institution of Netherlands. Not editorially independent. | | |
| `riksbank.se` | NI | central_bank | Sveriges Riksbank (Swedish Central Bank) |
| | ↳ *note:* Official government institution of Sweden. Not editorially independent. | | |
| `riksdagen.se` | NI | parliament | Riksdagen — Swedish Parliament |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `riksrevisionen.se` | NI | audit_office | Riksrevisionen (Swedish National Audit Office) |
| | ↳ *note:* Official government institution of Sweden. Not editorially independent. | | |
| `riss.ru` | NI | think_tank | Russian Institute for Strategic Studies (RISS / РИСИ) |
| | ↳ *note:* RISI is directly subordinate to the Russian Presidential Administration; its director is appointed by presidential decree. State-controlled; party to an ongoing armed conflict; outputs reflect official Russian state positioning, not independent policy analysis. | | |
| `rki.de` | NI | — | Robert Koch Institut (RKI) |
| | ↳ *note:* Federal agency under the German Federal Ministry of Health (BMG). Employs career scientists and follows established epidemiological methodology. Internal communications released via transparency lawsuit (2024) documented instances of external political pressure on public pandemic communications during 2020–2022. Reliable as a primary source for epidemiological surveillance data, disease statistics, and laboratory reference data; independence of public communications from the executive is not fully established. | | |
| `roaep.ro` | NI | election_authority | Autoritatea Electorală Permanentă (Romanian Permanent Electoral Authority) |
| | ↳ *note:* Official government institution of Romania. Not editorially independent. | | |
| `rosstat.gov.ru` | NI | statistics_agency | Rosstat — Federal State Statistics Service of Russia |
| | ↳ *note:* Official government institution of Russia. State-controlled; party to an ongoing armed conflict; data reliability independently disputed. | | |
| `sachsen-anhalt.de` | NI | government | State of Saxony-Anhalt |
| | ↳ *note:* Official government institution of Germany. | | |
| `sangiin.go.jp` | NI | parliament | 参議院 (House of Councillors of Japan) |
| | ↳ *note:* Official government institution of Japan. Not editorially independent. | | |
| `sbb.ch` | NI | company | Schweizerische Bundesbahnen |
| | ↳ *note:* Swiss national railway company. Primary source for its own operations/documents; not independent for claims concerning the SBB itself. | | |
| `scb.se` | I | — | Statistics Sweden (SCB — Statistiska centralbyrån) |
| `sec.gov` | I | — | SEC EDGAR |
| `seco.admin.ch` | NI | — | SECO — Staatssekretariat für Wirtschaft (Swiss State Secretariat for Economic Affairs) |
| | ↳ *note:* SECO (Staatssekretariat für Wirtschaft) is Switzerland's State Secretariat for Economic Affairs, a federal government agency within the Federal Department of Economic Affairs, Education and Research (EAER/WBF). It is responsible for Swiss economic policy, labour market regulation, export promotion, trade policy, and bilateral economic agreements. As a federal government agency, SECO is not independent of the Federal Council's political direction; its statistics, reports, and official communications represent official Swiss government positions on economic matters. Its data on Swiss export controls, sanctions implementation, and economic indicators are authoritative primary sources for Swiss federal economic policy. | | |
| `sejm.gov.pl` | NI | parliament | Sejm Rzeczypospolitej Polskiej — Polish Sejm |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `senado.es` | NI | parliament | Senado de España (Spanish Senate) |
| | ↳ *note:* Official government institution of Spain. Not editorially independent. | | |
| `senat.cz` | NI | parliament | Senát Parlamentu České republiky (Czech Senate) |
| | ↳ *note:* Official government institution of Czech Republic. Not editorially independent. | | |
| `senat.gov.pl` | NI | parliament | Senat Rzeczypospolitej Polskiej (Polish Senate) |
| | ↳ *note:* Official government institution of Poland. Not editorially independent. | | |
| `senat.ro` | NI | parliament | Senatul României (Romanian Senate) |
| | ↳ *note:* Official government institution of Romania. Not editorially independent. | | |
| `senate.gov` | NI | parliament | U.S. Senate |
| | ↳ *note:* Official government institution of the United States. | | |
| `senato.it` | NI | parliament | Senato della Repubblica (Italian Senate) |
| | ↳ *note:* Official government institution of Italy. Not editorially independent. | | |
| `shugiin.go.jp` | NI | parliament | House of Representatives Japan (衆議院) |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `snb.ch` | I | — | SNB — Schweizerische Nationalbank (Swiss National Bank) |
| `soumu.go.jp` | NI | election_authority | 総務省 (Ministry of Internal Affairs and Communications of Japan — Elections) |
| | ↳ *note:* Official government institution of Japan. Not editorially independent. | | |
| `ssb.no` | I | — | Statistics Norway (SSB — Statistisk sentralbyrå) |
| `stat.ee` | I | — | Statistics Estonia (Statistikaamet) |
| `stat.fi` | I | — | Statistics Finland |
| `stat.go.jp` | I | — | Statistics Bureau of Japan (統計局) |
| `stat.gov.lv` | I | — | Central Statistical Bureau of Latvia (CSB — Centrālā statistikas pārvalde) |
| `stat.gov.pl` | I | — | Statistics Poland (GUS — Główny Urząd Statystyczny) |
| `stat.gov.ua` | NI | — | State Statistics Service of Ukraine (Derzhstat) |
| | ↳ *note:* The State Statistics Service of Ukraine is Ukraine's national statistical agency, operating under the Cabinet of Ministers. Under normal conditions it follows international statistical standards and its data are broadly reliable for official Ukrainian statistics. Since February 2022, Ukraine has been under martial law and wartime conditions, with full statistical data collection disrupted in occupied territories and conflict zones. Wartime government control over information — including statistical publication — means that population, casualty, displacement, and economic data since 2022 require cross-referencing with international sources (UNHCR, OCHA, World Bank, IMF). The Ukrainian government has a direct strategic interest in how certain wartime data (casualties, territorial control, economic damage) are presented. Reliable as an official source for pre-war statistics and for sectors where wartime distortion is less likely. | | |
| `stat.si` | I | — | Statistical Office of Slovenia — SURS (Statistični urad Republike Slovenije) |
| `statbel.fgov.be` | I | — | Statbel — Belgian Statistical Office (Statistics Belgium) |
| `statcan.gc.ca` | I | — | Statistics Canada (Statistique Canada) |
| `state.gov` | NI | — | US Department of State |
| | ↳ *note:* US Department of State is a cabinet-level executive agency under the direct authority of the President of the United States. The Secretary of State is a presidential appointee serving at the President's pleasure. Foreign policy positions, official statements, and treaty interpretations reflect the current administration's political direction. Factual records (treaties, diplomatic communications, official government positions) are primary sources, but their framing and selection reflect executive branch interests. | | |
| `statice.is` | I | — | Statistics Iceland (Hagstofa Íslands) |
| `statistics.gr` | I | — | Hellenic Statistical Authority — ELSTAT (Ελληνική Στατιστική Αρχή) |
| `statistik.at` | I | — | Statistics Austria (Statistik Austria) |
| `statistiques.public.lu` | NI | — | STATEC — Luxembourg National Statistics (Service central de la statistique et des études économiques) |
| | ↳ *note:* STATEC (Service central de la statistique et des études économiques) is a department within the Luxembourg Ministry of the Economy, not a structurally independent statistical authority. Unlike arm's-length national statistical institutes, STATEC sits inside a government ministry, which limits its formal independence from government policy direction. Its statistical outputs are professionally produced and aligned with Eurostat standards, but the ministry-embedded structure means it lacks the institutional autonomy of an independent statistical office. | | |
| `stats.gov.cn` | NI | statistics_agency | 国家统计局 (National Bureau of Statistics of China) |
| | ↳ *note:* Official government institution of China. State-controlled; data reliability independently disputed. | | |
| `stats.govt.nz` | I | — | Statistics New Zealand (Stats NZ — Tatauranga Aotearoa) |
| `stats.oecd.org` | I | — | OECD Statistics (stats.oecd.org) |
| `stm.dk` | NI | government | Statsministeriet (Danish Prime Minister's Office) |
| | ↳ *note:* Official government institution of Denmark. Not editorially independent. | | |
| `stratcomcoe.org` | NI | — | NATO Strategic Communications Centre of Excellence (StratCom CoE) |
| | ↳ *note:* NATO-accredited Centre of Excellence, governed by a steering committee of NATO member-state representatives. Effectively functions as a NATO body: outputs reflect alliance-consensus positions and are not independent of the political interests of NATO member states. Same classification basis as nato.int. Hard state source (intelligence / strategic communication: influence operations are part of the mandate) — never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `suomenpankki.fi` | NI | central_bank | Suomen Pankki / Finlands Bank (Bank of Finland) |
| | ↳ *note:* Official government institution of Finland. Not editorially independent. | | |
| `supremecourt.gov` | I | — | US Supreme Court |
| `supremecourt.uk` | I | — | UK Supreme Court |
| `susr.sk` | I | — | Statistical Office of Slovakia (ŠÚSR — Štatistický úrad Slovenskej republiky) |
| `tbmm.gov.tr` | NI | — | TBMM — Türkiye Büyük Millet Meclisi (Grand National Assembly of Turkey) |
| | ↳ *note:* The Grand National Assembly of Turkey is Turkey's unicameral parliament. Under the 2017 constitutional amendments that took effect in 2018, Turkey shifted to a presidential system that substantially weakened parliamentary independence — executive decrees now have legislative force, the President can dissolve parliament, and the ruling AKP/MHP coalition has used parliamentary mechanisms to persecute opposition figures (stripping HDP deputies of immunity, prosecuting elected mayors). The parliament under the Erdoğan presidential system is not institutionally independent of the executive in the sense relevant for GradedFacts assessment. Its official legislative records are primary authoritative sources for Turkish law as formally adopted, but the political context of that legislation is part of its evaluation. | | |
| `tcmb.gov.tr` | NI | central_bank | Türkiye Cumhuriyet Merkez Bankası (Central Bank of the Republic of Turkey) |
| | ↳ *note:* Official government institution of Turkey. Not editorially independent. Institutional independence subject to documented political pressure. | | |
| `tcontas.pt` | NI | audit_office | Tribunal de Contas (Portuguese Court of Auditors) |
| | ↳ *note:* Official government institution of Portugal. Not editorially independent. | | |
| `tcu.es` | NI | audit_office | Tribunal de Cuentas (Spanish Court of Auditors) |
| | ↳ *note:* Official government institution of Spain. Not editorially independent. | | |
| `tribunalconstitucional.es` | I | — | Tribunal Constitucional — Spanish Constitutional Court |
| `tribunalconstitucional.pt` | NI | court | Tribunal Constitucional (Portuguese Constitutional Court) |
| | ↳ *note:* Official government institution of Portugal. Not editorially independent. | | |
| `trybunal.gov.pl` | NI | court | Trybunał Konstytucyjny (Polish Constitutional Tribunal) |
| | ↳ *note:* Official government institution of Poland. Not editorially independent. Institutional independence subject to documented political pressure. Primary source for its own rulings and publications, not automatically for contested factual claims. | | |
| `tsa.gov` | NI | government | Transportation Security Administration (TSA) |
| | ↳ *note:* Official government institution of the United States. | | |
| `tubitak.gov.tr` | NI | — | TÜBİTAK — Türkiye Bilimsel ve Teknolojik Araştırma Kurumu |
| | ↳ *note:* TÜBİTAK is Turkey's national research funding and science agency, operating under the Presidency of Turkey. Under the Erdoğan government, TÜBİTAK's independence was severely compromised following the 2016 coup attempt: hundreds of scientists were dismissed under emergency decrees, politically affiliated appointments replaced independent academic leadership, and research priority decisions have been documented as reflecting government ideological preferences. Academic freedom organisations have documented the erosion of TÜBİTAK's operational independence. Its grant data and official science statistics are primary official records, but its scientific advisory outputs and research direction cannot be treated as independent of government. | | |
| `tuik.gov.tr` | NI | statistics_agency | TÜİK — Türkiye İstatistik Kurumu (Turkish Statistical Institute) |
| | ↳ *note:* Official government institution of Turkey. Not editorially independent. Institutional independence subject to documented political pressure. | | |
| `turkstat.gov.tr` | NI | — | TÜİK — Türkiye İstatistik Kurumu (Turkish Statistical Institute) |
| | ↳ *note:* TÜİK (Turkish Statistical Institute) is Turkey's national statistical agency, operating under the Presidency of the Republic of Turkey. Under the Erdoğan government, TÜİK's institutional independence has been severely compromised: methodology changes to the consumer price index (CPI) in 2016 resulted in official inflation figures dramatically diverging from independent estimates (e.g. from the ENAG research group), generating widespread academic and market criticism. The appointment of politically affiliated individuals to key positions and documented instances of methodology revision producing politically convenient outputs mean TÜİK data — particularly on inflation, unemployment, and economic growth — cannot be treated as independent primary statistics. Cross-referencing with IMF Article IV assessments, independent Turkish economists, and international market data is recommended. | | |
| `tweedekamer.nl` | NI | parliament | Tweede Kamer — Dutch House of Representatives |
| | ↳ *note:* Parliament (legislature). Its site carries both procedural records (adopted acts, votes, membership) and the positions of the governing majority, which the registry cannot separate by page; therefore not independent (official ≠ independent, REGISTRY_GOVERNANCE §3.6). Soft state source: counts at most once toward a rating threshold, and only alongside ≥2 independent sources. | | |
| `uae.gov.ae` | NI | — | UAE Government Portal |
| | ↳ *note:* uae.gov.ae is the official portal of the Government of the United Arab Emirates, operated by the UAE federal government under the authority of the Cabinet and the Federal National Council. The UAE is an absolute monarchy (federal constitutional monarchy) in which political authority is concentrated in the ruling families of the seven emirates, with no democratic accountability and no separation of editorial control between the government and its public communications. Official statistics, policy announcements, and government data published on this portal are primary official records of the UAE government but are not independent of the political direction of the ruling authorities. No opposition political activity or independent media criticism of the ruling families is permitted in the UAE. | | |
| `ucsb.edu` | I | academic | American Presidency Project (UC Santa Barbara) |
| `uefiscdi.gov.ro` | I | — | UEFISCDI — Executive Agency for Higher Education, Research, Development and Innovation Funding |
| `ukrstat.gov.ua` | NI | statistics_agency | Державна служба статистики України (State Statistics Service of Ukraine) |
| | ↳ *note:* Official government institution of Ukraine. Party to an ongoing armed conflict; statements on conflict events require independent corroboration. | | |
| `umweltbundesamt.de` | NI | — | Umweltbundesamt (UBA) — German Federal Environment Agency |
| | ↳ *note:* The Umweltbundesamt is the German federal agency for environmental protection, operating under the authority of the Federal Ministry for the Environment (BMUV). It employs career scientists and follows established environmental monitoring and assessment methodology, and its emissions, air quality, and climate data are authoritative official records. However, as a federal agency under direct ministerial supervision, its public communications and policy recommendations reflect the priorities of the supervising ministry. Reliable as a primary source for official German environmental statistics, emissions inventories, and monitoring data; not fully independent of the executive. | | |
| `un.org` | NI | government | United Nations |
| | ↳ *note:* Official United Nations institution; member states exercise political direction over mandates and outputs. | | |
| `unesco.org` | I | — | UNESCO — United Nations Educational, Scientific and Cultural Organization |
| `unfccc.int` | NI | government | UNFCCC Secretariat (United Nations Framework Convention on Climate Change) |
| | ↳ *note:* UN treaty secretariat (UNFCCC); member states exercise political direction over mandates and outputs. | | |
| `unhcr.org` | I | — | UNHCR — UN Refugee Agency |
| `unicef.org` | NI | government | UNICEF — United Nations Children's Fund |
| | ↳ *note:* UN agency; member states exercise political direction over mandates and funding. | | |
| `unric.org` | NI | government | United Nations Regional Information Centre (UNRIC) |
| | ↳ *note:* UN regional information centre, structurally part of the UN Secretariat. Same classification basis as un.org: member states exercise political direction over UN mandates and outputs. | | |
| `ushmm.org` | I | — | United States Holocaust Memorial Museum (USHMM) |
| `usoud.cz` | NI | court | Ústavní soud (Constitutional Court of the Czech Republic) |
| | ↳ *note:* Official government institution of Czech Republic. Not editorially independent. | | |
| `vaalit.fi` | NI | election_authority | Vaalit.fi — Finnish Election Authority (Ministry of Justice) |
| | ↳ *note:* Official government institution of Finland. Not editorially independent. | | |
| `val.se` | NI | election_authority | Valmyndigheten (Swedish Election Authority) |
| | ↳ *note:* Official government institution of Sweden. Not editorially independent. | | |
| `valasztas.hu` | NI | election_authority | Nemzeti Választási Iroda (Hungarian National Election Office) |
| | ↳ *note:* Official government institution of Hungary. Not editorially independent. Government change: Péter Magyar was sworn in as Prime Minister on 9 May 2026, ending the Orbán government (Al Jazeera / Euronews, 2026-05-09). The pre-2026 'documented political pressure' classification was lifted on 2026-11-30 (Marc decision, REGISTRY_GOVERNANCE §3.6); soft state source pending an institution-by-institution review. | | |
| `valtioneuvosto.fi` | NI | government | Valtioneuvosto (Finnish Government) |
| | ↳ *note:* Official government institution of Finland. Not editorially independent. | | |
| `vaticanstate.va` | NI | government | Vatican State (Holy See) |
| | ↳ *note:* Official government institution of the Holy See (Vatican City State). Hard state source: absolute monarchy — never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `vda.lrv.lt` | I | — | Statistics Lithuania — Official Statistics Portal (Oficialiosios statistikos portalas) |
| `verfassungsschutz.de` | NI | — | Bundesamt für Verfassungsschutz (BfV) |
| | ↳ *note:* The Bundesamt für Verfassungsschutz (BfV) is Germany's domestic intelligence agency, operating under the authority of the Federal Ministry of the Interior and Community (BMI). It is a federal government agency with no institutional independence from the executive; its threat assessments, surveillance classifications, and annual Verfassungsschutzbericht (report on the protection of the constitution) reflect the priorities and judgments of the supervising ministry and the federal government. BfV assessments of extremist organisations, surveillance targets, and security threats carry significant legal and political weight in Germany and are authoritative primary records of the government's official positions — but they are not independent evaluations and may reflect political considerations in classification decisions. Hard state source (intelligence / strategic communication: influence operations are part of the mandate) — never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `vfgh.gv.at` | NI | court | Verfassungsgerichtshof (Austrian Constitutional Court) |
| | ↳ *note:* Official government institution of Austria. Not editorially independent. | | |
| `vorarlberg.at` | NI | government | Land Vorarlberg (Amt der Vorarlberger Landesregierung) |
| | ↳ *note:* Official government institution of Austria (state government of Vorarlberg). Not editorially independent. | | |
| `vtv.fi` | NI | audit_office | Valtiontalouden tarkastusvirasto (National Audit Office of Finland) |
| | ↳ *note:* Official government institution of Finland. Not editorially independent. | | |
| `wfp.org` | I | — | WFP — World Food Programme |
| `whitehouse.gov` | NI | government | The White House |
| | ↳ *note:* Official government institution of the United States. | | |
| `who.int` | NI | government | World Health Organization (WHO) |
| | ↳ *note:* UN specialized agency; member states exercise political direction over mandates and health policy. | | |
| `wko.at` | NI | other | Wirtschaftskammer Österreich (WKO) |
| | ↳ *note:* Austrian chamber of commerce — statutory interest representation, not a government authority. Promotional or interest-representation body, not an information authority: never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `worldbank.org` | NI | government | World Bank |
| | ↳ *note:* International financial institution; major shareholder governments exercise political influence over policy and lending decisions. | | |
| `yadvashem.org` | I | — | Yad Vashem — World Holocaust Remembrance Center |
| `ypes.gr` | NI | election_authority | Υπουργείο Εσωτερικών (Greek Ministry of Interior — Elections) |
| | ↳ *note:* Official government institution of Greece. Not editorially independent. | | |
| `ysk.gov.tr` | NI | election_authority | Yüksek Seçim Kurulu (Supreme Electoral Council of Turkey) |
| | ↳ *note:* Official government institution of Turkey. Not editorially independent. Institutional independence subject to documented political pressure. | | |
| `zms.bundeswehr.de` | NI | government | Zentrum für Militärgeschichte und Sozialwissenschaften der Bundeswehr (ZMSBw) |
| | ↳ *note:* Official government institution of Germany. Not editorially independent. Hard state source (intelligence / strategic communication: influence operations are part of the mandate) — never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |

## Secondary (390) — I 285 · NI 57 · neutral 48

| domain | I/NI/neutral | institution_type | name |
|---|---|---|---|
| `aa.com.tr` | NI | media | Anadolu Agency |
| | ↳ *note:* Turkish state news agency: joint-stock company in which the Ministry of Treasury and Finance holds 47.75% (AA itself 50.07%) with a statutory usufruct right of the Treasury; in 2020 the Constitutional Court found that the large majority of its income comes from an allocation in the Directorate of Communications' budget; in April 2026 its general manager said AA is part of a communication strategy set by the Directorate (State Media Monitor, MJRC, 2026-10-13, updated 2026-10-25, label State-Controlled). Also listed in the compromised-institution registry. §2.4 criteria 1, 2, 3. Not-independent non-state source: never counts toward a rating threshold (§3.6). | | |
| `aargauerzeitung.ch` | I | media | Aargauer Zeitung |
| `abc7ny.com` | I | media | ABC7 New York |
| `abcnews.com` | I | media | ABC News |
| `abendblatt.de` | I | media | Hamburger Abendblatt |
| `aceproject.org` | neutral | ngo | ACE Electoral Knowledge Network |
| `aclu.org` | neutral | ngo | American Civil Liberties Union (ACLU) |
| `adalah.org` | I | ngo | Adalah — The Legal Center for Arab Minority Rights in Israel |
| `adviesraadmigratie.nl` | NI | government | Adviesraad Migratie (NL) |
| | ↳ *note:* Dutch Advisory Council on Migration; government-appointed advisory body, not editorially independent. | | |
| `aeaweb.org` | I | academic | American Economic Association (AEA) |
| `aerztederwelt.org` | I | ngo | Ärzte der Welt (Doctors of the World Germany) |
| `afp.com` | I | media | Agence France-Presse (AFP) |
| `agora-energiewende.de` | I | — | Agora Energiewende |
| `aip.org` | I | academic | American Institute of Physics |
| `ajpmonline.org` | I | academic | American Journal of Public Health (AJPH) |
| `al-haq.org` | I | ngo | Al-Haq |
| `alarabiya.net` | NI | — | Al Arabiya |
| | ↳ *note:* Al Arabiya is a major Arabic-language satellite news channel headquartered in Dubai Media City, UAE, owned by MBC Group, which is closely connected to the Saudi Royal Family. Al Arabiya was established in 2003 as a direct counterweight to Al Jazeera, representing Saudi and Gulf Cooperation Council interests. It is not editorially independent of Saudi political direction: its coverage of Saudi policy, the Gulf rivalry with Qatar, the Yemen conflict, and Iran systematically reflects Saudi government positions. Reliable as a primary source for understanding official Saudi and UAE perspectives on regional events; not independent for assessing events where Saudi or UAE interests are directly involved. | | |
| `aljazeera.com` | NI | — | Al Jazeera |
| | ↳ *note:* Al Jazeera is a major international news network headquartered in Doha, Qatar, and fully funded by the Qatari state through the Al Jazeera Media Network, which is owned by the Qatar government. While Al Jazeera English has established a reputation for quality international journalism and employs professional journalists, it is structurally not independent of the Qatari state: its budget, senior appointments, and ultimately its editorial priorities are subject to the direction of the Qatari ruling family. Coverage of Qatar's interests, the Gulf Cooperation Council's internal politics, and topics relevant to Qatari foreign policy (Hamas, Muslim Brotherhood, Turkey) has documented systematic bias. Al Jazeera's journalism on non-Qatar-relevant topics is generally of broadcast-quality standard, but its coverage of Gulf politics, Qatari interests, and issues where Qatar has a geopolitical stake must be cross-referenced with independent sources. | | |
| `alliancesud.ch` | neutral | ngo | Alliance Sud |
| `amadeu-antonio-stiftung.de` | NI | ngo | Amadeu Antonio Stiftung |
| | ↳ *note:* Advocacy foundation against right-wing extremism, largely publicly funded; party in the contested discourse on AfD/extremism claims. Not-independent is not a quality judgment (its research may be excellent) — it means it does not count as an independent threshold source on those claims, symmetric to how a mirrored right-leaning advocacy foundation would be treated. | | |
| `amendmentsproject.org` | I | academic | The Amendments Project (Harvard) |
| `amnesty-todesstrafe.de` | I | ngo | Amnesty International Deutschland — Koordinationsgruppe gegen die Todesstrafe |
| `amnesty.at` | I | ngo | Amnesty International Austria |
| `amnesty.ch` | I | ngo | Amnesty International Switzerland |
| `amnesty.de` | I | — | Amnesty International Deutschland |
| `amnesty.nl` | I | ngo | Amnesty International Netherlands |
| `amnesty.org` | I | — | Amnesty International |
| `ansa.it` | I | media | ANSA - Agenzia Nazionale Stampa Associata |
| `apa.at` | I | media | APA - Austria Presse Agentur |
| `apnews.com` | I | — | Associated Press |
| `ard.de` | I | — | ARD |
| `armywarcollege.edu` | NI | academic | U.S. Army War College |
| | ↳ *note:* US Army War College; government-operated institution, not editorially independent. | | |
| `arxiv.org` | I | — | arXiv (Cornell University) |
| `asahi.com` | I | — | Asahi Shimbun (朝日新聞) |
| `atlantablackstar.com` | I | media | Atlanta Black Star |
| `atlanticcouncil.org` | NI | think_tank | Atlantic Council |
| | ↳ *note:* US think tank funded substantially by NATO, NATO member governments, defence contractors, and foreign governments with direct stakes in the conflicts and policy debates it covers; outputs reflect a programmatic Atlanticist/NATO-aligned line. | | |
| `atlatszo.hu` | I | media | Átlátszó |
| `axios.com` | I | — | Axios |
| `bbc.co.uk` | I | — | BBC (UK) |
| `bbc.com` | I | — | BBC News |
| `belta.by` | NI | media | BelTA - Belarusian Telegraph Agency |
| | ↳ *note:* Republican Unitary Enterprise subordinate to the Administration of the President of Belarus; the President appoints the Director-General; republican-budget subsidies plus commercial revenue, state financing described as predominant; no independent supervisory or oversight body (State Media Monitor, MJRC, 2026-09-04, updated 2026-09-11, label State-Controlled). English site eng.belta.by (footer '© Belarusian Telegraph Agency', read 2026-12-12) is a subdomain and shares this entry. Also listed in the compromised-institution registry. §2.4 criteria 1 and 3. Decision Marc 2026-12-12. Not-independent non-state source: never counts toward a rating threshold (§3.6). | | |
| `berliner-zeitung.de` | neutral | media | Berliner Zeitung |
| `bernama.com` | NI | media | Bernama (Malaysian National News Agency) |
| | ↳ *note:* Malaysian state-owned statutory news agency (Bernama Act 1967), in the Ministry of Communications portfolio; its Board of Governors and Supervisory Council are appointed through the constitutional process on government advice, with substantial government representation; federal operating grant about 46% of revenue in 2022 (State Media Monitor, MJRC, 2026-08-12, updated 2026-08-14, label Captured Public). §2.4 criterion 1 (government oversight). Not-independent non-state source: never counts toward a rating threshold (§3.6). | | |
| `bianet.org` | I | — | Bianet — Bağımsız İletişim Ağı |
| `bib.bund.de` | I | — | Bundesinstitut für Bevölkerungsforschung (BiB) |
| `biicl.org` | neutral | think_tank | British Institute of International and Comparative Law (BIICL) |
| `bloomberg.com` | I | media | Bloomberg |
| `boell.de` | NI | — | Heinrich-Böll-Stiftung |
| | ↳ *note:* Heinrich-Böll-Stiftung is the political foundation affiliated with Bündnis 90/Die Grünen. It receives the majority of its funding from the German federal budget, allocated through a parliamentary formula tied to party representation. Research and publications reflect a broadly green/progressive political perspective. Classified not independent, symmetric with kas.de/rosalux.de/fes.de/freiheit.org/hss.de — political-foundation affiliation is assessed identically regardless of which party it is tied to. | | |
| `bpb.de` | I | — | Bundeszentrale für politische Bildung (bpb) |
| `br.de` | I | media | BR (Bayerischer Rundfunk) |
| `brennancenter.org` | neutral | ngo | Brennan Center for Justice |
| `brookings.edu` | I | think_tank | Brookings Institution |
| `btselem.org` | I | ngo | B'Tselem |
| `businessinsider.de` | I | media | Business Insider Deutschland |
| `cam.ac.uk` | I | — | University of Cambridge |
| `campaignlegal.org` | neutral | ngo | Campaign Legal Center |
| `capital.de` | I | media | Capital |
| `carbonbrief.org` | I | ngo | Carbon Brief |
| `carnegieendowment.org` | I | think_tank | Carnegie Endowment for International Peace |
| `cash.ch` | neutral | media | cash.ch |
| `cbpp.org` | neutral | ngo | Center on Budget and Policy Priorities (CBPP) |
| `cbsnews.com` | I | media | CBS News |
| `cfr.org` | neutral | think_tank | Council on Foreign Relations |
| `channel4.com` | I | media | Channel 4 News |
| `chathamhouse.org` | I | — | Chatham House — Royal Institute of International Affairs |
| `chstiftung.ch` | NI | ngo | ch Stiftung für eidgenössische Zusammenarbeit |
| | ↳ *note:* Foundation for federal cooperation, based at the Haus der Kantone, Bern. Predominantly publicly funded and governed by the cantonal governments: according to its 2025 annual report, cantonal contributions were CHF 5,097,615 of CHF 6,447,457 total revenue (79.1%; 83.7% including SECO funding), and its foundation council consists of one government member per canton. Not independent of the cantonal governments. | | |
| `cleanenergywire.org` | I | media | Clean Energy Wire |
| `climateactiontracker.org` | I | ngo | Climate Action Tracker |
| `cnbc.com` | I | — | CNBC |
| `cnn.com` | I | — | CNN |
| `columbia.edu` | I | academic | Columbia University |
| `commercialappeal.com` | I | media | The Commercial Appeal (Gannett) |
| `commonwealthfund.org` | neutral | ngo | Commonwealth Fund |
| `computerbase.de` | I | media | ComputerBase |
| `constitutionnet.org` | neutral | ngo | ConstitutionNet (IDEA) |
| `cornell.edu` | I | academic | Cornell University |
| `correctiv.org` | I | — | CORRECTIV |
| `corriere.it` | I | — | Corriere della Sera |
| `crisisgroup.org` | I | — | International Crisis Group (ICG) |
| `crp-infotec.de` | neutral | ngo | CRP Infotec |
| `ct24.cz` | I | — | ČT24 — Czech Television News |
| `cumhuriyet.com.tr` | I | — | Cumhuriyet |
| `datenschutz.de` | I | government | Virtuelles Datenschutzbüro |
| `degruyterbrill.com` | I | academic | De Gruyter Brill |
| `dekoder.org` | I | — | dekoder |
| `democracydocket.com` | NI | media | Democracy Docket |
| | ↳ *note:* Democracy Docket LLC, founded and published by Marc Elias, who is a paid legal adviser to the Democratic National Committee (Bloomberg Law, 2026-08-04). Classified not independent because its publisher is embedded in a political party; an equivalent outlet published by a paid adviser to the Republican National Committee would be classified identically (Symmetry Principle). | | |
| `demografie-portal.de` | NI | aggregator | Demografieportal (BiB / Destatis) |
| | ↳ *note:* German demographic data portal affiliated with Bundesinstitut für Bevölkerungsforschung (BiB) and Destatis; government-adjacent, not editorially independent. | | |
| `demokratiezentrum.org` | I | ngo | Demokratiezentrum Wien |
| `derbund.ch` | I | media | Der Bund |
| `deutsche-biographie.de` | I | — | Deutsche Biographie (Bayerische Akademie der Wissenschaften) |
| `deutschlandfunk.de` | I | — | Deutschlandfunk (Deutschlandradio) |
| `deutschlandfunkkultur.de` | I | media | Deutschlandfunk Kultur |
| `dgvn.de` | NI | ngo | Deutsche Gesellschaft für die Vereinten Nationen (DGVN) |
| | ↳ *note:* Registered association (e.V.) promoting the United Nations in Germany. Predominantly publicly funded (more than 50%): according to its entry in the German Bundestag lobby register (R001926, financial year 2025) it received an institutional grant of EUR 1.34–1.35m from the Federal Foreign Office and EUR 0.21–0.22m from the Federal Ministry for Economic Cooperation and Development (BMZ), against membership fees of EUR 0.13–0.14m. Its programmatic mission is explicitly pro-UN. Usable for information on UN structures and German UN policy debates, not as an independent assessment of UN performance. | | |
| `dhm.de` | I | — | Deutsches Historisches Museum (DHM) |
| `diakonie.de` | neutral | ngo | Diakonie Deutschland |
| `digi24.ro` | I | — | Digi24 |
| `diw.de` | I | academic | DIW Berlin (Deutsches Institut für Wirtschaftsforschung) |
| `dn.se` | I | — | Dagens Nyheter |
| `dpa-factchecking.com` | I | media | dpa Faktenfinder |
| `dr.dk` | I | — | DR — Danmarks Radio |
| `duke.edu` | I | academic | Duke University |
| `dw.com` | NI | media | Deutsche Welle (DW) |
| | ↳ *note:* Deutsche Welle is a public-law broadcasting institution of the Federal Republic (gemeinnützige Anstalt des öffentlichen Rechts, Deutsche-Welle-Gesetz §1) funded by an annual federal grant set in the federal budget law (DWG §45; federal budget, culture and media commissioner), i.e. essentially 100% direct state funding. The DWG grants self-administration, no state supervision of content (§61, legal supervision only §62) and forbids third-party influence on programmes (§9(5)); DW is an IFCN signatory. Reclassified 2026-12-12 from independent to not independent: REGISTRY_GOVERNANCE §2.4 criterion 2 (more than 50% state funding) is met; the statutory distance from the state is documented here but does not remove the structural financial dependency (same basis as france24.com, rfi.fr). Not-independent non-state source: never counts toward a rating threshold (§3.6). Decision Marc 2026-12-12. | | |
| `earth.org` | neutral | media | earth.org |
| `easyvote.ch` | I | ngo | easyvote (Dachverband Schweizer Jugendparlamente) |
| `economiesuisse.ch` | NI | ngo | economiesuisse |
| | ↳ *note:* Swiss business federation; major employer association and business lobby. | | |
| `economist.com` | I | — | The Economist |
| `efe.com` | NI | media | Agencia EFE |
| | ↳ *note:* State-owned news agency: 100% of the share capital is held by SEPI (attached to the Ministry of Finance). The government proposes the president; the board members hold roles in ministries, the Prime Minister's office or SEPI. Public-service compensation was about 64.9% of 2025 net turnover (EUR 58.1m of EUR 89.56m). Meets REGISTRY_GOVERNANCE §2.4 criteria 1 (government oversight) and 2 (more than 50% state funding). A binding newsroom statute exists, and State Media Monitor (MJRC, 2026-09-29, label ISFM) found no sustained state-directed editorial line; the classification rests on the institutional structure, not on content. Not-independent non-state source: never counts toward a rating threshold (§3.6). Checked by Marc 2026-12-12. | | |
| `ekonomifakta.se` | neutral | academic | Ekonomifakta |
| `elmundo.es` | I | — | El Mundo |
| `elpais.com` | I | — | El País |
| `energeiaplus.com` | I | — | Energeiaplus (SFOE/BFE Energy Blog) |
| `epc.eu` | I | think_tank | European Policy Centre (EPC) |
| `equitablegrowth.org` | neutral | think_tank | Washington Center for Equitable Growth |
| `ert.gr` | I | — | ERT — Ellinikí Radiofonía Tileórasi (Greek Public Broadcaster) |
| `espn.com` | I | media | ESPN |
| `ethz.ch` | I | — | ETH Zurich (Eidgenössische Technische Hochschule Zürich) |
| `euronews.com` | I | — | Euronews |
| `euvsdisinfo.eu` | NI | ngo | EU vs Disinfo (EEAS) |
| | ↳ *note:* EU-funded disinformation tracking service (EEAS East StratCom Task Force); not independently funded, partisan to EU institutional interests. | | |
| `factcheck.org` | I | — | FactCheck.org |
| `fair.org` | NI | media | FAIR |
| | ↳ *note:* FAIR (Fairness & Accuracy in Reporting); left/progressive media-criticism advocacy outlet. Not independent, symmetric to right-leaning advocacy media/think tanks. | | |
| `fas.org` | neutral | ngo | Federation of American Scientists (FAS) |
| `faz.net` | I | — | Frankfurter Allgemeine Zeitung (FAZ) |
| `fdd.org` | NI | think_tank | Foundation for Defense of Democracies (FDD) |
| | ↳ *note:* US think tank with a documented programmatic line on Iran, sanctions, and Middle East security policy; research and advocacy consistently support a hawkish foreign-policy agenda aligned with one side of regional conflicts, rather than nonpartisan analysis. | | |
| `fes.de` | NI | — | Friedrich-Ebert-Stiftung (FES) |
| | ↳ *note:* Friedrich-Ebert-Stiftung is the political foundation affiliated with the SPD (Sozialdemokratische Partei Deutschlands). It receives the majority of its funding from the German federal budget, allocated through a parliamentary formula tied to party representation. Research and publications reflect a broadly social-democratic political perspective. Classified not independent, symmetric with kas.de/rosalux.de/boell.de/freiheit.org/hss.de — political-foundation affiliation is assessed identically regardless of which party it is tied to. | | |
| `finews.ch` | I | media | finews.ch |
| `forbes.com` | I | media | Forbes |
| `foreignaffairs.com` | I | — | Foreign Affairs |
| `foreignpolicy.com` | I | media | Foreign Policy |
| `forscenter.ch` | I | — | FORS — Swiss Centre of Expertise in the Social Sciences |
| `fortune.com` | I | media | Fortune |
| `fox5dc.com` | I | media | FOX 5 DC |
| `foxnews.com` | NI | — | Fox News |
| | ↳ *note:* Fox Corporation (Murdoch family ownership). Internal communications subpoenaed in Dominion Voting Systems lawsuit (2023) showed hosts and executives knowingly broadcast false 2020 election claims while privately acknowledging they were false. $787.5M settlement. Editorial independence structurally compromised by ownership and documented pattern of partisan alignment. | | |
| `fr.de` | I | — | Frankfurter Rundschau |
| `france24.com` | NI | — | France 24 |
| | ↳ *note:* France 24 is owned and funded entirely by France Médias Monde, a public company under French state control. It operates under a public service mission agreement with the French government and receives 100% of its budget through state appropriations. France 24 was established partly to promote French perspectives and influence internationally. While its editorial charter provides some formal independence protections and its journalism is of higher quality than state propaganda outlets, structural independence from the French state cannot be assumed. Official French foreign policy coverage in particular should be cross-referenced with independent sources. | | |
| `freedomhouse.org` | NI | — | Freedom House |
| | ↳ *note:* Freedom House receives approximately 66% of its funding from the US government (primarily USAID and the State Department). While its Freedom in the World methodology is academically respected and widely cited, its structural financial dependency on US government funding creates a material conflict of interest when assessing countries or situations relevant to US foreign policy interests. Multiple academic studies have documented systematic scoring patterns in Freedom House ratings that correlate with US geopolitical interests, independent of the countries' actual democratic performance. Freedom House data should be used with awareness of this structural bias — particularly in regions where US foreign policy is actively engaged — and cross-referenced with independent sources such as V-Dem and IDEA where possible. | | |
| `freiheit.org` | NI | — | Friedrich-Naumann-Stiftung für die Freiheit |
| | ↳ *note:* Friedrich-Naumann-Stiftung für die Freiheit is the political foundation affiliated with the FDP (Freie Demokratische Partei). It receives the majority of its funding from the German federal budget, allocated through a parliamentary formula tied to party representation. Research and publications reflect a broadly liberal/free-market political perspective. Classified not independent, symmetric with kas.de/rosalux.de/fes.de/boell.de/hss.de — political-foundation affiliation is assessed identically regardless of which party it is tied to. | | |
| `freitag.de` | I | media | der Freitag |
| `frontiersin.org` | I | academic | Frontiers |
| `ft.com` | I | — | Financial Times |
| `futurezone.at` | I | media | futurezone |
| `fuw.ch` | I | media | Finanz und Wirtschaft |
| `gadmo.eu` | I | media | GADMO (German-Austrian Fact-checking Network) |
| `gfmag.com` | I | media | Global Finance (Class Editori) |
| `gmu.edu` | neutral | academic | George Mason University (GMU) |
| `graduateinstitute.ch` | I | — | Graduate Institute Geneva (IHEID — Institut de Hautes Études Internationales et du Développement) |
| `gwup.net` | neutral | ngo | Gesellschaft zur wissenschaftlichen Untersuchung von Parawissenschaften (GWUP) |
| `handelsblatt.com` | I | — | Handelsblatt |
| `hanisauland.de` | I | government | HanisauLand (bpb) |
| `hankyoreh.com` | I | — | Hankyoreh (한겨레) |
| `harvard.edu` | I | academic | Harvard University |
| `harvardlawreview.org` | I | academic | Harvard Law Review |
| `hdg.de` | I | other | Stiftung Haus der Geschichte der Bundesrepublik Deutschland |
| `hdgoe.at` | neutral | academic | Haus der Geschichte Österreich (hdgoe.at) |
| `heise.de` | I | media | heise online |
| `helsinkitimes.fi` | neutral | media | Helsinki Times |
| `henryjacksonsociety.org` | NI | think_tank | Henry Jackson Society |
| | ↳ *note:* UK think tank with a documented programmatic hawkish/interventionist foreign policy line; outputs consistently advocate one side of the conflicts and policy debates it covers rather than nonpartisan analysis. | | |
| `heritage.org` | NI | think_tank | Heritage Foundation |
| | ↳ *note:* Conservative think tank with documented partisan alignment with the Republican Party agenda, including lead authorship of Project 2025. | | |
| `hertie-school.org` | I | — | Hertie School Berlin |
| `hirado.hu` | NI | media | Hirado.hu (MTVA) |
| | ↳ *note:* Hungarian state media (MTVA); editorially controlled by the Hungarian government. | | |
| `hlz.hessen.de` | I | government | Hessische Landeszentrale für politische Bildung (HLZ) |
| `hromadske.ua` | I | — | Hromadske — Громадське телебачення |
| `hrw.org` | I | — | Human Rights Watch (HRW) |
| `hs.fi` | I | — | Helsingin Sanomat |
| `hss.de` | NI | — | Hanns-Seidel-Stiftung (HSS) |
| | ↳ *note:* Hanns-Seidel-Stiftung is the political foundation affiliated with the CSU (Christlich-Soziale Union). It receives the majority of its funding from the German federal budget, allocated through a parliamentary formula tied to party representation. Research and publications reflect a broadly Christian-conservative/Bavarian political perspective. Classified not independent, symmetric with kas.de/rosalux.de/fes.de/boell.de/freiheit.org — political-foundation affiliation is assessed identically regardless of which party it is tied to. | | |
| `humanrights.ch` | neutral | ngo | humanrights.ch |
| `hvg.hu` | I | — | HVG — Heti Világgazdaság |
| `idea.int` | I | — | International IDEA — Institute for Democracy and Electoral Assistance |
| `ifau.se` | I | — | IFAU — Institute for Evaluation of Labour Market and Education Policy (Sweden) |
| `ifo.de` | I | — | ifo Institut für Wirtschaftsforschung |
| `ifrc.org` | I | — | IFRC — International Federation of Red Cross and Red Crescent Societies |
| `iiss.org` | I | — | IISS — International Institute for Strategic Studies |
| `independent.co.uk` | I | media | The Independent |
| `inquirer.com` | I | media | The Philadelphia Inquirer |
| `inss.org.il` | NI | think_tank | Institute for National Security Studies (INSS) |
| | ↳ *note:* Israeli think tank, institutionally affiliated with Tel Aviv University but historically staffed by former Israeli defence-establishment officials (IDF, Mossad); research reflects a programmatic alignment with the Israeli security establishment's positioning on conflict topics. | | |
| `institut-fuer-menschenrechte.de` | I | academic | Deutsches Institut für Menschenrechte |
| `internazionale.it` | I | media | Internazionale |
| `interpol.int` | NI | — | INTERPOL — International Criminal Police Organization |
| | ↳ *note:* INTERPOL is an intergovernmental organisation whose governing bodies are composed of member states' national police representatives. Its notices and data are subject to political influence from member states, including documented cases of misuse by authoritarian governments for political persecution. The Commission for the Control of INTERPOL's Files (CCF) has repeatedly ruled that Red Notices issued by Russia, Turkey, China, and other states against political opponents and dissidents were non-compliant with INTERPOL's rules, demonstrating the system's vulnerability to politicised misuse. INTERPOL data — particularly Red Notices and Diffusions — should not be treated as independent findings of fact; they represent requests or assessments made by national police forces whose independence from their own governments varies widely. | | |
| `irozhlas.cz` | I | — | iROZHLAS — Czech Radio Online |
| `israelnetz.com` | NI | media | Israelnetz |
| | ↳ *note:* Christian pro-Israel media initiative; structurally positioned on Israel/Palestine and Middle East conflict claims. | | |
| `iwkoeln.de` | neutral | academic | Institut der deutschen Wirtschaft (IW Köln) |
| `jta.org` | I | media | Jewish Telegraphic Agency (JTA) |
| `juedische-allgemeine.de` | I | media | Jüdische Allgemeine |
| `justsecurity.org` | neutral | ngo | Just Security |
| `kas.de` | NI | — | Konrad-Adenauer-Stiftung (KAS) |
| | ↳ *note:* Konrad-Adenauer-Stiftung (KAS) is the political foundation affiliated with the CDU (Christlich Demokratische Union). It receives the majority of its funding from the German federal budget, allocated through a parliamentary formula tied to party representation. Research and publications reflect a broadly Christian-democratic political perspective. Classified not independent for symmetry with the other party-affiliated foundations (SPD/FES, Grüne/Böll, FDP/Naumann, CSU/HSS, Die Linke/Rosa-Luxemburg) — political-foundation affiliation is assessed identically regardless of which party it is tied to. | | |
| `kathimerini.gr` | I | — | Kathimerini |
| `kbs.co.kr` | I | — | KBS — Korean Broadcasting System (한국방송공사) |
| `kielinstitut.de` | I | academic | Kiel Institut für Weltwirtschaft (IfW) |
| `konj.se` | neutral | academic | Konjunkturinstitutet (NIER Sweden) |
| `kurier.at` | I | — | Kurier |
| `kyivindependent.com` | I | media | Kyiv Independent |
| `laender-analysen.de` | neutral | think_tank | Laender-Analysen (Research Centre for East European Studies) |
| `latimes.com` | I | — | Los Angeles Times |
| `lawfaremedia.org` | neutral | media | Lawfare |
| `lemo.dhm.de` | I | — | LeMO — Lebendiges Museum Online |
| `lemonde.fr` | I | — | Le Monde |
| `liberation.fr` | I | — | Libération |
| `lighthousereports.com` | I | media | Lighthouse Reports |
| `livemint.com` | I | media | Mint (HT Media) |
| `lpb-bw.de` | I | government | Landeszentrale für politische Bildung Baden-Württemberg |
| `lse.ac.uk` | I | — | London School of Economics and Political Science (LSE) |
| `lto.de` | I | media | Legal Tribune Online (LTO) |
| `luzernerzeitung.ch` | I | media | Luzerner Zeitung (CH Media) |
| `mcgill.ca` | I | academic | McGill University |
| `mediendienst-integration.de` | I | academic | Mediendienst Integration |
| `mei.edu` | neutral | academic | Middle East Institute (MEI) |
| `mezan.org` | I | ngo | Al Mezan Center for Human Rights |
| `migrationpolicy.org` | I | think_tank | Migration Policy Institute |
| `millercenter.org` | neutral | think_tank | Miller Center (University of Virginia) |
| `moneycab.com` | I | media | Moneycab |
| `ms.now` | NI | media | MS NOW |
| | ↳ *note:* Successor of MSNBC (msnbc.com): separated from NBC News on 2025-10-06 and rebranded MS NOW on 2025-11-15 as part of Versant, the Comcast cable-network spin-off (source: NewscastStudio, 2025-11-15). Same outlet under a new name; classified identically to msnbc.com. | | |
| `msf.org` | I | — | Médecins Sans Frontières (MSF) — Doctors Without Borders |
| `msnbc.com` | NI | — | MSNBC |
| | ↳ *note:* Owned by NBCUniversal/Comcast until the Comcast cable-network spin-off: separated from NBC News on 2025-10-06 and rebranded MS NOW (ms.now) on 2025-11-15, now part of Versant (source: NewscastStudio, 2025-11-15). Documented progressive-leaning editorial orientation with systematic framing favoring Democratic positions. Ownership structure creates commercial incentives misaligned with editorial neutrality. | | |
| `myclimate.org` | NI | ngo | myclimate |
| | ↳ *note:* Climate-protection advocacy organisation that also sells carbon-offset services; commercial interest in the outcome of climate-policy claims. | | |
| `myria.be` | NI | government | Myria (Belgian Federal Migration Centre) |
| | ↳ *note:* Belgian federal migration institution; government body, not editorially independent. | | |
| `n-tv.de` | I | media | n-tv |
| `nato.int` | NI | — | NATO (North Atlantic Treaty Organization) |
| | ↳ *note:* NATO is a collective defence military alliance of 32 member states, headquartered in Brussels. Its communications, press releases, and official statements represent the consensus position of member governments — including major powers with direct stakes in the outcomes of the events and conflicts NATO comments on. Not institutionally independent: editorial control rests with the North Atlantic Council, composed of member-state ambassadors under the influence of their respective governments. Reliable as an authoritative primary source for official NATO decisions, declarations, and policy positions; not independent of the political interests of its member states. | | |
| `nature.com` | I | — | Nature (Springer Nature) |
| `nbcnews.com` | I | media | NBC News |
| `nber.org` | I | academic | National Bureau of Economic Research (NBER) |
| `ncbi.nlm.nih.gov` | I | — | PubMed / NCBI — National Center for Biotechnology Information (NIH) |
| `ndr.de` | I | media | NDR |
| `nejm.org` | I | academic | New England Journal of Medicine (NEJM) |
| `news18.com` | NI | media | News18 (Network18 Media & Investments) |
| | ↳ *note:* Network18 is majority-owned (56.89%) by Reliance Industries (Mukesh Ambani) since 2014. Documented editorial interference after the takeover: the CNN-IBN editor-in-chief resigned citing management interference, and coverage of Reliance critics was curtailed. Verified 2026-11-30 (Wikipedia: Network18 Group). | | |
| `news24.com` | I | media | News24 |
| `newsweek.com` | I | media | Newsweek |
| `newyorker.com` | I | media | The New Yorker |
| `nhk.or.jp` | I | — | NHK — Japan Broadcasting Corporation (日本放送協会) |
| `nordicstatistics.org` | neutral | academic | Nordic Statistics (Norden.org) |
| `nos.nl` | I | — | NOS — Nederlandse Omroep Stichting |
| `notevenpast.org` | I | academic | notevenpast.org |
| `noz.de` | I | media | Neue Osnabrücker Zeitung |
| `npr.org` | I | — | NPR |
| `nrc.nl` | I | — | NRC Handelsblad |
| `nsdoku.de` | I | — | NS-Dokumentationszentrum München |
| `ntd.com` | NI | media | NTD Television |
| | ↳ *note:* NTD Television Network (501(c)(3)) belongs to the same media group as The Epoch Times (Epoch Media Group), with shared leadership (NBC News investigation, August 2019); its own About page calls The Epoch Times its 'sister media'. Not independent of the Epoch Media Group. | | |
| `nytimes.com` | I | — | The New York Times |
| `nzz.ch` | I | — | Neue Zürcher Zeitung (NZZ) |
| `openknowledge.worldbank.org` | I | — | World Bank Open Knowledge Repository |
| `orf.at` | I | media | ORF (Österreichischer Rundfunk) |
| `ourworldindata.org` | I | — | Our World in Data |
| `owep.de` | I | — | Osteuropa — Zeitschrift für Gegenwartsfragen des Ostens |
| `ox.ac.uk` | I | — | University of Oxford |
| `oxfam.org` | I | — | Oxfam International |
| `pasteur.fr` | I | academic | Institut Pasteur |
| `pbs.org` | I | — | PBS NewsHour |
| `pchrgaza.org` | I | ngo | Palestinian Centre for Human Rights (PCHR) |
| `pewresearch.org` | I | — | Pew Research Center |
| `phys.org` | neutral | media | Phys.org |
| `piie.com` | I | think_tank | Peterson Institute for International Economics (PIIE) |
| `planet-wissen.de` | I | media | Planet Wissen (WDR/SWR/BR) |
| `plos.org` | I | academic | PLOS |
| `pnas.org` | I | academic | PNAS (Proceedings of the National Academy of Sciences) |
| `politico.com` | I | — | Politico |
| `politico.eu` | I | media | Politico Europe |
| `politifact.com` | I | — | PolitiFact |
| `politiken.dk` | I | — | Politiken |
| `ponarseurasia.org` | neutral | think_tank | PONARS Eurasia |
| `portfolio.hu` | neutral | media | Portfolio.hu |
| `poynter.org` | I | academic | Poynter Institute |
| `profil.at` | I | media | profil |
| `progress.org.uk` | I | ngo | Progress Educational Trust |
| `propublica.org` | I | — | ProPublica |
| `publico.pt` | I | — | Público |
| `rand.org` | I | — | RAND Corporation |
| `razumkov.org.ua` | neutral | think_tank | Razumkov Centre |
| `repubblica.it` | I | — | La Repubblica |
| `republik.ch` | I | media | Republik |
| `reuters.com` | I | — | Reuters |
| `rferl.org` | NI | media | Radio Free Europe / Radio Liberty (RFE/RL) |
| | ↳ *note:* US-Congress-funded (USAGM); journalistically credible but not editorially independent from its US government mandate. | | |
| `rfi.fr` | NI | media | Radio France Internationale (RFI) |
| | ↳ *note:* RFI is part of France Médias Monde, a public company under French state control that also owns France 24 (see france24.com: 100% of the budget through state appropriations). Its editorial charter provides formal independence protections, but structural independence from the French state cannot be assumed; French foreign-policy coverage should be cross-referenced with independent sources. | | |
| `rhg.com` | neutral | think_tank | Rhodium Group |
| `ria.ru` | NI | media | RIA Novosti (Rossiya Segodnya) |
| | ↳ *note:* RIA Novosti is a service of Rossiya Segodnya, a Federal State Unitary Enterprise wholly owned by the Russian Federation (founder rights: Ministry of Digital Development); the President appoints and dismisses the Director General (Decree No. 894, 2013-12-09); financed almost entirely by federal subsidies (State Media Monitor, MJRC, 2026-09-06, updated 2026-09-14, label State-Controlled). Russia is a party to an ongoing armed conflict. Also listed in the compromised-institution registry. Not-independent non-state source: never counts toward a rating threshold (§3.6). Decision Marc 2026-12-12. | | |
| `rnz.co.nz` | I | media | RNZ (Radio New Zealand) |
| `rollcall.com` | I | media | Roll Call |
| `rollingstone.de` | I | media | Rolling Stone (DE) |
| `rosalux.de` | NI | — | Rosa-Luxemburg-Stiftung |
| | ↳ *note:* Rosa-Luxemburg-Stiftung is the political foundation affiliated with Die Linke. It receives the majority of its funding from the German federal budget, allocated through a parliamentary formula tied to party representation. Research and publications reflect a broadly democratic-socialist political perspective. Classified not independent, symmetric with kas.de/fes.de/boell.de/freiheit.org/hss.de — political-foundation affiliation is assessed identically regardless of which party it is tied to. | | |
| `rp-online.de` | I | media | Rheinische Post (RP Online) |
| `rsf.org` | I | — | RSF — Reporters Without Borders (Reporters Sans Frontières) |
| `rsfjournal.org` | I | academic | RSF: The Russell Sage Foundation Journal |
| `rtp.pt` | I | — | RTP — Rádio e Televisão de Portugal |
| `rts.ch` | I | — | RTS (Radio Télévision Suisse) |
| `russiancouncil.ru` | NI | think_tank | Russian International Affairs Council (RIAC) |
| | ↳ *note:* Russian think tank institutionally linked to the Russian Ministry of Foreign Affairs; outputs reflect official Russian foreign-policy positioning rather than independent nonpartisan analysis. | | |
| `sajr.co.za` | I | media | South African Jewish Report |
| `sceeus.se` | neutral | think_tank | Swedish Centre for Eastern European Studies (SCEEUS) |
| `schweizheute.ch` | I | media | Schweiz heute |
| `science.org` | I | — | Science (AAAS — American Association for the Advancement of Science) |
| `scienceblogs.de` | I | media | ScienceBlogs.de |
| `sciencedirect.com` | I | academic | ScienceDirect (Elsevier) |
| `sciences-po.fr` | I | — | Sciences Po Paris (Institut d'études politiques de Paris) |
| `scinexx.de` | I | media | scinexx — Das Wissensmagazin |
| `scotusblog.com` | I | — | SCOTUSblog |
| `securityconference.org` | neutral | ngo | Munich Security Conference (MSC) |
| `securitycouncilreport.org` | neutral | ngo | Security Council Report |
| `sipri.org` | I | think_tank | Stockholm International Peace Research Institute (SIPRI) |
| `slate.com` | I | media | Slate |
| `snopes.com` | I | media | Snopes |
| `sozialpolitik-aktuell.de` | I | — | Sozialpolitik Aktuell |
| `spiegel.de` | I | — | Der Spiegel |
| `sportschau.de` | I | media | Sportschau (ARD) |
| `springer.com` | I | — | Springer (Springer Nature) |
| `srf.ch` | I | — | SRF (Schweizer Radio und Fernsehen) |
| `ssrn.com` | NI | — | SSRN — Social Science Research Network |
| | ↳ *note:* SSRN is owned by Elsevier (part of RELX Group) and hosts preprints and working papers primarily in social sciences, economics, and law. Papers on SSRN are not peer-reviewed and have not been subject to independent scientific review. Content quality varies widely — SSRN hosts both highly regarded working papers from leading researchers and low-quality or methodologically flawed work. Elsevier's ownership introduces a commercial interest in the platform's scale that is not aligned with quality control. SSRN should be treated as a repository of unreviewed preliminary research: useful for tracking emerging work, but not citable as established findings without independent confirmation of the underlying methodology. | | |
| `stanford.edu` | I | academic | Stanford University |
| `statnews.com` | I | media | STAT |
| `stern.de` | I | media | stern |
| `stiftung-berliner-mauer.de` | I | other | Stiftung Berliner Mauer |
| `sueddeutsche.de` | I | media | Süddeutsche Zeitung |
| `sun-sentinel.com` | I | media | South Florida Sun Sentinel |
| `svr-migration.de` | I | academic | Sachverständigenrat für Migration (SVR) |
| `svt.se` | I | — | SVT — Sveriges Television |
| `swissinfo.ch` | I | — | SWI swissinfo.ch |
| `swp-berlin.org` | neutral | think_tank | Stiftung Wissenschaft und Politik (SWP) — German Institute for International and Security Affairs |
| `swp.de` | I | media | Südwest Presse |
| `swr.de` | I | — | SWR — Südwestrundfunk |
| `t-online.de` | I | media | t-online |
| `tabletmag.com` | neutral | media | Tablet Magazine |
| `tagblatt.ch` | I | media | St. Galler Tagblatt (CH Media) |
| `tagesanzeiger.ch` | I | — | Tages-Anzeiger |
| `tagesschau.de` | I | — | Tagesschau (ARD) |
| `tagesspiegel.de` | I | media | Der Tagesspiegel |
| `tamu.edu` | I | academic | Texas A&M University |
| `tandfonline.com` | I | — | Taylor & Francis (Tandfonline) |
| `tass.com` | NI | media | TASS - Russian News Agency (English site) |
| | ↳ *note:* English-language site of TASS: og:site_name 'TASS', title 'TASS Russian News Agency', footer '© TASS, Russian news agency', header link 'RU' to tass.ru (tass.com, read 2026-12-12); same institution as tass.ru. State-controlled; see tass.ru. Not-independent non-state source: never counts toward a rating threshold (§3.6). | | |
| `tass.ru` | NI | media | TASS - Russian News Agency |
| | ↳ *note:* Federal State Unitary Enterprise founded by the Government of the Russian Federation, wholly state-owned. The Government appoints and dismisses the Director General; funding comes mainly from federal budget subsidies whose main line expressly funds coverage of state policy (State Media Monitor, MJRC, 2026-09-08, label State-Controlled). Russia is a party to an ongoing armed conflict. Also listed in the compromised-institution registry (independence_registry.py). Not-independent non-state source: never counts toward a rating threshold (§3.6). Checked by Marc 2026-12-12. | | |
| `taxfoundation.org` | neutral | think_tank | Tax Foundation |
| `taxnotes.com` | neutral | media | Tax Notes |
| `taxpolicycenter.org` | neutral | think_tank | Tax Policy Center (Urban Institute / Brookings) |
| `taz.de` | I | — | taz — die tageszeitung |
| `techcrunch.com` | I | media | TechCrunch |
| `techpolicy.press` | neutral | media | Tech Policy Press |
| `telegraph.co.uk` | I | media | The Daily Telegraph |
| `telex.hu` | I | — | Telex |
| `terrorism-info.org.il` | NI | think_tank | Meir Amit Intelligence and Terrorism Information Center |
| | ↳ *note:* Staffed largely by former Israeli intelligence and military officials; outputs reflect the Israeli security establishment's perspective on conflict actors rather than independent nonpartisan research. | | |
| `the-independent.com` | I | media | The Independent (US edition) |
| `theatlantic.com` | I | media | The Atlantic |
| `thebridge.in` | I | media | The Bridge |
| `theconversation.com` | I | media | The Conversation |
| `theemancipator.org` | I | media | The Emancipator |
| `theguardian.com` | I | — | The Guardian |
| `thehill.com` | I | — | The Hill |
| `thejc.com` | I | media | The Jewish Chronicle |
| `thelancet.com` | I | — | The Lancet (Elsevier) |
| `themoscowtimes.com` | I | media | The Moscow Times (exiled) |
| `theverge.com` | I | media | The Verge |
| `time.com` | I | media | TIME Magazine |
| `timesofisrael.com` | I | media | The Times of Israel |
| `touteleurope.eu` | neutral | media | Toute l'Europe |
| `tvn24.pl` | I | — | TVN24 |
| `tvr.ro` | I | — | TVR — Televiziunea Română (Romanian Public Television) |
| `uchicago.edu` | I | academic | University of Chicago |
| `uclawsf.edu` | I | academic | UC Law San Francisco |
| `ucpress.edu` | I | academic | University of California Press |
| `ukrinform.net` | NI | media | Ukrinform (English site) |
| | ↳ *note:* English edition of Ukrinform (ukrinform.net 'Information on Agency', read 2026-12-12: 'the only national news agency of Ukraine'); see ukrinform.ua. Not-independent non-state source: never counts toward a rating threshold (§3.6). Decision Marc 2026-12-12. | | |
| `ukrinform.ua` | NI | media | Ukrinform — Ukrainian National News Agency |
| | ↳ *note:* Ukrinform is the official Ukrainian state news agency, founded in 1918 and operating under the authority of the Ukrainian state. It is fully state-owned and funded, and its editorial line represents official Ukrainian government positions. Under wartime conditions since February 2022, Ukrinform functions as a primary vehicle for official Ukrainian government communications, including wartime operational updates, casualty claims, and territorial situation reports. While it provides primary official Ukrainian government information, it is not editorially independent of the Ukrainian executive, and its reporting on the war — particularly on military operations, casualty counts, and territorial control — should be cross-referenced with independent sources. State organisation founded by the State Committee for Television and Radio Broadcasting; predominantly state-funded; no appointment or oversight body independent of the government (State Media Monitor, MJRC, 2026-09-11, label State-Controlled). Ukraine is a party to an ongoing armed conflict. §2.4 criteria 1 and 2. Not-independent non-state source: never counts toward a rating threshold (§3.6). | | |
| `uni-graz.at` | I | academic | Universität Graz |
| `uni-koeln.de` | I | academic | Universität zu Köln |
| `uni-konstanz.de` | I | — | University of Konstanz |
| `unibe.ch` | I | academic | Universität Bern |
| `usatoday.com` | I | — | USA Today |
| `usnews.com` | I | media | U.S. News & World Report |
| `valdaiclub.com` | NI | think_tank | Valdai Discussion Club |
| | ↳ *note:* Forum and publication functioning as a mouthpiece for the Russian foreign-policy elite; outputs consistently reflect official Russian state positioning on conflict topics rather than independent nonpartisan analysis. | | |
| `vaterland.li` | NI | media | Liechtensteiner Vaterland (Vaduzer Medienhaus AG) |
| | ↳ *note:* Historically the official newspaper of the Patriotic Union (VU) party; the publisher Vaduzer Medienhaus AG has remained close to the VU (stated intent of political neutrality since 2023). Party-affiliated publication. Verified 2026-11-30 (Wikipedia: Liechtensteiner Vaterland). | | |
| `vcu.edu` | I | academic | Virginia Commonwealth University |
| `vdeminstitute.org` | I | — | V-Dem Institute (Varieties of Democracy — University of Gothenburg) |
| `verfassungsblog.de` | I | academic | Verfassungsblog |
| `vice.com` | I | media | VICE |
| `vrt.be` | I | — | VRT — Vlaamse Radio- en Televisieomroeporganisatie |
| `washingtonexaminer.com` | NI | — | Washington Examiner |
| | ↳ *note:* Owned by Clarity Media Group (Philip Anschutz, a major Republican donor). Editorial positioning consistently conservative-aligned across opinion and news coverage. | | |
| `washingtonpost.com` | I | — | The Washington Post |
| `wdr.de` | I | media | WDR (Westdeutscher Rundfunk) |
| `welt.de` | I | — | Die Welt |
| `westpoint.edu` | NI | academic | United States Military Academy (West Point) |
| | ↳ *note:* US Military Academy; government-operated institution, not editorially independent. | | |
| `wienerzeitung.at` | NI | media | Wiener Zeitung |
| | ↳ *note:* Owned 100% by the Republic of Austria (Wiener Zeitung GmbH); editorially self-managed but without the public-broadcaster governance buffer between state and newsroom. Official ≠ independent. | | |
| `wiley.com` | I | — | Wiley |
| `willy-brandt.de` | neutral | — | Willy-Brandt-Stiftung |
| `winfuture.de` | I | media | WinFuture |
| `wired.com` | I | media | WIRED |
| `wirtschaftsdienst.eu` | I | academic | Wirtschaftsdienst (ZBW Journal) |
| `wiwo.de` | I | media | WirtschaftsWoche |
| `wjcl.com` | I | media | WJCL (Hearst) |
| `worldsoccer.com` | I | media | World Soccer |
| `wsj.com` | I | — | The Wall Street Journal |
| `wyborcza.pl` | I | — | Gazeta Wyborcza |
| `xinhuanet.com` | NI | media | Xinhua News Agency |
| | ↳ *note:* Ministerial-level public institution directly under the State Council of the People's Republic of China; its president is appointed through the central cadre system. Its 2026 budget describes it as the mouthpiece of the CCP Central Committee and the state's centralised news release organ (State Media Monitor, MJRC, 2026-08-13, updated 2026-08-27, label Captured Public/State-Managed). Also listed in the compromised-institution registry. Not-independent non-state source: never counts toward a rating threshold (§3.6). Decision Marc 2026-12-12. | | |
| `yle.fi` | I | — | Yle — Yleisradio (Finnish Broadcasting Company) |
| `zdf.de` | I | media | ZDF (Zweites Deutsches Fernsehen) |
| `zdfheute.de` | I | media | ZDFheute |
| `zeit.de` | I | — | Zeit Online |
| `zentralplus.ch` | I | media | zentralplus |
| `zois-berlin.de` | neutral | academic | ZOiS Berlin |

## Tertiary (195) — I 5 · NI 53 · neutral 137

| domain | I/NI/neutral | institution_type | name |
|---|---|---|---|
| `20min.ch` | neutral | media | 20 Minuten |
| `270towin.com` | neutral | aggregator | 270toWin |
| `2mecs.de` | neutral | other | 2mecs (private) |
| `aaa.com` | NI | company | AAA (American Automobile Association) |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `advisori.de` | NI | company | ADVISORI |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `afsa.org` | neutral | ngo | American Foreign Service Association (AFSA) |
| `ai-act-law.eu` | neutral | aggregator | AI Act Law (ai-act-law.eu) |
| `airbus.com` | NI | company | Airbus |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `alexandria-magazin.at` | neutral | media | Alexandria Magazin |
| `algorithmwatch.org` | neutral | ngo | AlgorithmWatch |
| `allecijfers.nl` | neutral | aggregator | Alle Cijfers (NL statistics) |
| `ammenmaerchen.com` | neutral | media | Ammenmaerchen.com |
| `anthesisgroup.com` | NI | company | Anthesis Group |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `anthropic.com` | NI | company | Anthropic |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `anwalt.org` | neutral | other | anwalt.org |
| `ap.org` | I | media | Associated Press (corporate site) |
| `artificialintelligenceact.eu` | neutral | aggregator | Artificial Intelligence Act (artificialintelligenceact.eu) |
| `austria-forum.org` | neutral | aggregator | Austria-Forum |
| `axis-intelligence.com` | neutral | media | Axis Intelligence |
| `axpo.com` | NI | company | Axpo |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `bahnonline.ch` | neutral | other | bahnonline.ch |
| `bakermckenzie.com` | NI | company | Baker McKenzie |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `ballotpedia.org` | neutral | aggregator | Ballotpedia |
| `bamproject.eu` | neutral | ngo | BAM Project |
| `baublatt.ch` | NI | company | Baublatt |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `berliner-kurier.de` | neutral | media | Berliner Kurier |
| `bild.de` | neutral | media | Bild |
| `blick.ch` | neutral | media | Blick |
| `borncity.com` | neutral | other | Born's IT & Windows blog |
| `braunau-history.at` | neutral | academic | Braunau History |
| `breitbart.com` | NI | — | Breitbart News |
| | ↳ *note:* Documented major investment by the Mercer family (Robert Mercer, Renaissance Technologies co-CEO and major Republican donor) beginning ~2012. Former executive chairman Steve Bannon served as CEO of the 2016 Trump presidential campaign and subsequently as White House Chief Strategist. Content systematically promotes far-right political positions. Multiple IFCN-member fact-checking organizations have documented a sustained pattern of false or misleading articles. Editorial output reflects direct ownership political alignment. | | |
| `brisant.de` | neutral | media | Brisant (ARD) |
| `britannica.com` | neutral | aggregator | Encyclopaedia Britannica |
| `bundestagswahl-2029.de` | neutral | aggregator | Bundestagswahl 2029 |
| `bundestagwahlumfrage.de` | neutral | aggregator | Bundestagswahlumfrage.de |
| `businessam.be` | neutral | media | BusinessAM (BE) |
| `caranddriver.com` | neutral | media | Car and Driver |
| `centraleuropeantimes.com` | neutral | media | Central European Times |
| `citypopulation.de` | neutral | aggregator | City Population |
| `conviva-plus.ch` | NI | company | Conviva Plus |
| | ↳ *note:* Commercial platform; not editorially independent. | | |
| `crwflags.com` | neutral | aggregator | CRW Flags |
| `cstoredive.com` | NI | company | C-Store Dive |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `dailymail.com` | neutral | media | Daily Mail Online (DMGT) |
| `dailystar.co.uk` | neutral | media | Daily Star |
| `dasfinanzen.de` | neutral | media | Das Finanzen |
| `dewiki.de` | neutral | aggregator | dewiki.de (Wikipedia mirror) |
| `documentcloud.org` | neutral | aggregator | DocumentCloud |
| `dpa.com` | I | media | dpa Deutsche Presse-Agentur |
| `dpa.de` | I | media | dpa Deutsche Presse-Agentur (German site) |
| `ebco-beoc.org` | neutral | ngo | European Bureau for Conscientious Objection (EBCO) |
| `ebsco.com` | neutral | aggregator | EBSCO |
| `eclear.com` | NI | company | eClear |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `egofm.de` | neutral | media | egoFM |
| `einstein-website.de` | neutral | other | Einstein-Website |
| `elektroauto-news.net` | neutral | media | Elektroauto-News.net |
| `elitepartner.ch` | NI | company | ElitePartner |
| | ↳ *note:* Commercial platform; not editorially independent. | | |
| `empower.com` | NI | company | Empower (financial services) |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `enerdata.net` | neutral | aggregator | Enerdata |
| `energie-experten.ch` | neutral | media | Energie Experten (CH) |
| `energieschweiz.ch` | NI | ngo | EnergieSchweiz (SFOE programme) |
| | ↳ *note:* Federal energy efficiency promotion programme (Swiss Federal Office of Energy / SFOE); government-sponsored platform. | | |
| `energiestiftung.ch` | NI | ngo | Schweizerische Energie-Stiftung (SES) |
| | ↳ *note:* Swiss energy advocacy foundation; industry-affiliated, promotes renewable energy transition. | | |
| `exposingtheinvisible.org` | neutral | ngo | Exposing the Invisible (Tactical Tech) |
| `fembio.org` | neutral | aggregator | FemBio |
| `finanzen.net` | neutral | aggregator | finanzen.net |
| `fiveable.me` | neutral | other | Fiveable |
| `flagsmore.com` | neutral | aggregator | Flags of the World (flagsmore.com) |
| `focusplus.de` | neutral | — | Focus Plus |
| `frnrw.de` | neutral | ngo | Fachstelle Rechtsextremismus NRW (frnrw.de) |
| `frontaliereticino.ch` | neutral | media | Frontaliere Ticino |
| `fuellogic.net` | NI | company | Fuellogic |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `futurism.com` | neutral | media | futurism.com |
| `garfors.com` | neutral | media | Garfors (travel blog) |
| `georank.org` | neutral | aggregator | Georank |
| `geschichtewiki.wien.gv.at` | neutral | government | Wien Geschichte Wiki (Stadt Wien) |
| `go.com` | neutral | media | ABC/Disney Go.com |
| `grewi.de` | neutral | media | Grenzwissenschaft-aktuell |
| `healthdigest.com` | NI | company | Health Digest |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `hellomagyar.hu` | neutral | media | Hello Magyar |
| `hersfelder-zeitung.de` | neutral | media | Hersfelder Zeitung |
| `history.com` | neutral | media | HISTORY (A+E Networks) |
| `hungarianconservative.com` | NI | media | Hungarian Conservative |
| | ↳ *note:* Hungarian government-aligned conservative magazine; editorially close to Fidesz government. | | |
| `hungarytoday.hu` | NI | media | Hungary Today (Friends of Hungary Foundation) |
| | ↳ *note:* Hungarian government-aligned outlet (Friends of Hungary Foundation); editorially government-affiliated. | | |
| `iamexpat.ch` | neutral | media | IamExpat Switzerland |
| `ibtimes.co.uk` | neutral | media | International Business Times UK |
| `index.hu` | neutral | media | Index.hu |
| `indiatimes.com` | neutral | media | Indiatimes |
| `instituteforenergyresearch.org` | NI | think_tank | Institute for Energy Research (IER) |
| | ↳ *note:* US fossil fuel-aligned think tank with documented Koch network funding; conflicts of interest on climate and energy claims. | | |
| `instituteofgeoeconomics.org` | neutral | think_tank | Institute of Geoeconomics |
| `internationalbanker.com` | neutral | media | International Banker |
| `investing.com` | neutral | aggregator | investing.com |
| `iraqfootball.me` | neutral | other | iraqfootball.me |
| `irishstar.com` | neutral | media | Irish Star |
| `jstor.org` | I | — | JSTOR |
| `kath.net` | NI | — | kath.net |
| | ↳ *note:* Conservative-Catholic advocacy outlet; editorial line consistently promotes a programmatic religious-conservative position rather than independent reporting. | | |
| `kdvr.com` | neutral | media | FOX31 Denver (KDVR) |
| `kennedyslaw.com` | NI | company | Kennedys Law |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `kernenergie.ch` | NI | ngo | Nuklearforum Schweiz (kernenergie.ch) |
| | ↳ *note:* Swiss nuclear energy industry association; advocacy for nuclear power. | | |
| `keystone-sda.ch` | I | media | Keystone-SDA |
| `laenderdaten.info` | neutral | aggregator | Laenderdaten.info |
| `lbbw.de` | NI | company | LBBW (Landesbank Baden-Württemberg) |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `legaltegrity.com` | NI | company | Legaltegrity |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `lexicanum.de` | neutral | aggregator | Lexicanum |
| `lingoda.com` | NI | company | Lingoda |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `matricula-online.eu` | neutral | aggregator | Matricula Online |
| `mattioli1885journals.com` | neutral | academic | Mattioli1885 Journals |
| `medinfo-verlag.ch` | neutral | other | medinfo-verlag.ch |
| `merkur.de` | neutral | media | Merkur |
| `military.com` | neutral | media | Military.com |
| `moneyland.ch` | NI | company | Moneyland (CH) |
| | ↳ *note:* Commercial financial comparison platform; not editorially independent. | | |
| `morningstar.com` | neutral | media | Morningstar |
| `morningstar.de` | neutral | media | Morningstar Deutschland |
| `motor1.com` | neutral | media | Motor1 |
| `myswitzerland.com` | NI | other | Schweiz Tourismus (Switzerland Tourism) |
| | ↳ *note:* Switzerland Tourism, a public-law corporation (HR Zürich CH-020.8.900.013-0) responsible for national tourism marketing; promotional content, not editorially independent. Promotional or interest-representation body, not an information authority: never counts toward a rating threshold (REGISTRY_GOVERNANCE §3.6). | | |
| `nationalww2museum.org` | neutral | other | The National WWII Museum |
| `nau.ch` | neutral | media | nau.ch |
| `neho.ch` | NI | company | Neho (CH) |
| | ↳ *note:* Commercial real estate platform; not editorially independent. | | |
| `newlyswissed.com` | neutral | media | Newly Swissed |
| `news.de` | neutral | media | news.de |
| `newunionpost.eu` | neutral | media | New Union Post |
| `newworldencyclopedia.org` | neutral | aggregator | New World Encyclopedia |
| `nieuwrechts.nl` | NI | media | Nieuw Rechts |
| | ↳ *note:* Dutch far-right outlet; editorially partisan, not editorially independent. | | |
| `normandy1944.info` | neutral | other | normandy1944.info (private) |
| `oidp.net` | neutral | ngo | OIDP (Observatory on Participatory Democracy) |
| `okoshir.hu` | neutral | media | Okoshir.hu |
| `onthisday.com` | neutral | aggregator | On This Day |
| `osborneclarke.com` | NI | company | Osborne Clarke |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `persoenlich.com` | neutral | media | persoenlich.com |
| `politicalwire.com` | neutral | media | Political Wire (Goddard Media) |
| `politpro.eu` | neutral | aggregator | PolitPro |
| `premiersuiteseurope.com` | NI | company | Premier Suites Europe |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `prpg.digital` | NI | company | PRPG (Tobias Lindemann, Dülmen) |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `pubmed.ncbi.nlm.nih.gov` | neutral | — | PubMed / National Library of Medicine |
| `racetothewh.com` | neutral | aggregator | Race to the WH |
| `rdworldonline.com` | neutral | media | R&D World |
| `reforestaction.com` | NI | company | Reforest Action |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `researchgate.net` | neutral | aggregator | ResearchGate |
| `rfberlin.com` | neutral | media | RF Berlin |
| `rmx.news` | NI | media | Remix News |
| | ↳ *note:* Conservative news aggregator with opaque funding; editorially aligned with Hungarian government-proximate outlets. | | |
| `russlandverstehen.eu` | neutral | media | Russland Verstehen |
| `sbv-usp.ch` | NI | ngo | Schweizerischer Bauernverband (SBV) |
| | ↳ *note:* Swiss Farmers' Union; agricultural interest representation. | | |
| `schienenverkehr-schweiz.ch` | neutral | other | schienenverkehr-schweiz.ch |
| `scholar.google.com` | neutral | — | Google Scholar |
| `schweiz.blog` | neutral | media | schweiz.blog (Giudice Management) |
| `schweizer-illustrierte.ch` | neutral | media | Schweizer Illustrierte |
| `smartasset.com` | neutral | aggregator | SmartAsset |
| `smsv.ch` | NI | ngo | Schweizer Metzgmeisterverband (SMSV) |
| | ↳ *note:* Swiss meat industry association; sectoral interest representation. | | |
| `soolutions.com` | NI | company | Soolutions |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `staatsanzeiger.de` | neutral | media | Staatsanzeiger |
| `statista.com` | neutral | — | Statista |
| `statisticstimes.com` | neutral | aggregator | Statistics Times |
| `statranker.org` | neutral | aggregator | StatRanker |
| `steunpuntwerk.be` | neutral | ngo | Steunpunt Werk (BE) |
| `strom.ch` | NI | ngo | Strom Schweiz |
| | ↳ *note:* Swiss electricity industry association; represents electricity producers and distributors. | | |
| `swissdaytours.com` | NI | company | Swiss Day Tours |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `szol24.hu` | neutral | media | Szoljon (szol24.hu) |
| `taylorwessing.com` | NI | company | Taylor Wessing |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `theblast.com` | neutral | media | The Blast |
| `thedailyeconomy.org` | neutral | media | The Daily Economy |
| `thedrive.com` | NI | company | The Drive |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `theglobalstatistics.com` | neutral | aggregator | The Global Statistics |
| `tradingeconomics.com` | neutral | aggregator | Trading Economics |
| `travelnews.ch` | neutral | media | travelnews.ch |
| `treffpunkteuropa.de` | NI | ngo | treffpunkteuropa.de (JEF Deutschland) |
| | ↳ *note:* Magazine of the Junge Europäische Föderalisten (JEF); pro-European advocacy organisation. | | |
| `tropeninstitut.de` | neutral | academic | Tropeninstitut |
| `troweprice.com` | NI | company | T. Rowe Price |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `truthsocial.com` | NI | — | Truth Social |
| | ↳ *note:* Owned by Trump Media & Technology Group (TMTG, NASDAQ: DJT); former President Donald Trump holds majority equity stake as of 2025. Platform was created specifically as Trump's primary social media outlet following his removal from Twitter/X. Content moderation policies enforce a conservative viewpoint per the company's stated mission. Posts by Trump are primary sources for his own statements but cannot be treated as independent information about claims involving Trump or his political interests. | | |
| `twobirds.com` | NI | company | Bird & Bird |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `tz.de` | neutral | media | tz München |
| `ubs.com` | NI | company | UBS |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `understandingai.org` | neutral | ngo | Understanding AI |
| `ungarnheute.hu` | NI | media | Ungarn Heute (Friends of Hungary Foundation) |
| | ↳ *note:* Hungarian government-aligned outlet (Friends of Hungary Foundation); editorially government-affiliated. | | |
| `unilad.com` | neutral | media | UNILAD |
| `unioncitizenship.com` | NI | company | Union Citizenship |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `urbistat.com` | neutral | aggregator | Urbistat |
| `vattenfall.de` | NI | company | Vattenfall Deutschland |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `vellum.ai` | NI | company | Vellum AI |
| | ↳ *note:* Corporate source; not editorially independent. | | |
| `vermoegenmagazin.de` | neutral | media | Vermögenmagazin |
| `veszpremikamara.hu` | neutral | media | Veszprémi Kamara |
| `visualcapitalist.com` | neutral | aggregator | Visual Capitalist |
| `voronoiapp.com` | neutral | aggregator | Voronoi App (Visual Capitalist) |
| `voxukraine.org` | neutral | ngo | VoxUkraine |
| `watson.ch` | neutral | media | Watson (CH) |
| `web.de` | neutral | media | web.de |
| `weforum.org` | neutral | ngo | World Economic Forum (WEF) |
| `wfmd.com` | neutral | media | WFMD |
| `wikipedia.org` | neutral | — | Wikipedia |
| `wionews.com` | neutral | media | WION (World Is One News) |
| `worldatlas.com` | neutral | aggregator | World Atlas |
| `worlddata.info` | neutral | aggregator | World Data |
| `worldometers.info` | neutral | aggregator | Worldometers |
| `worldpopulationreview.com` | neutral | aggregator | World Population Review |
| `wral.com` | neutral | media | WRAL News |
| `wsws.org` | NI | — | World Socialist Web Site (WSWS) |
| | ↳ *note:* Published by the International Committee of the Fourth International / Socialist Equality Party; functions as a Trotskyist party platform rather than an independent newsroom. | | |
| `yahoo.com` | neutral | aggregator | Yahoo |
| `zukunft-braucht-erinnerung.de` | neutral | other | Zukunft braucht Erinnerung |

## Appendix — blacklists (`backend/sources/evaluator.py`), not registry entries

| domain | status | list |
|---|---|---|
| `bluesky.app` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `bsky.app` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `facebook.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `fb.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `instagram.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `linkedin.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `mastodon.social` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `pinterest.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `reddit.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `snapchat.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `t.co` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `t.me` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `telegram.org` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `threads.net` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `tiktok.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `tumblr.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `twitter.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `whatsapp.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `x.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `youtu.be` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `youtube.com` | BLACKLISTED | _SOCIAL_MEDIA_BLACKLIST |
| `friedrich-merz.de` | BLACKLISTED | _PARTY_POLITICIAN_BLACKLIST |
| `michael-donth.de` | BLACKLISTED | _PARTY_POLITICIAN_BLACKLIST |
| `sp-ps.ch` | BLACKLISTED | _PARTY_POLITICIAN_BLACKLIST |
| `beyondtmrw.org` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `blogspan.net` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `dillum.ch` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `docplayer.org` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `github.com` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `ithy.com` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `michael-mannheimer.net` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `quora.com` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `vocal.media` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `wordpress.com` | BLACKLISTED | _USER_CONTENT_BLACKLIST |
| `iog.hu` | BLACKLISTED | _DEFUNCT_DOMAIN_BLACKLIST |
| `aninews.in` | BLACKLISTED | _DOCUMENTED_DISINFORMATION_BLACKLIST |

Plus: any host containing `mastodon.` is treated as social media (`is_social_media_url`).
