# Replacing "6.35 mm in 15 min" with "8.47 mm in 20 min" on 10-minute rain data: what is missed

A short technical note. Kenji Sato (phase-shift-research, independent). Version 3, 2026-12-29. Not peer reviewed.

**日本語要約**：侵食性降雨の判定基準「15分で6.35 mm超」を、10分雨量向けの「20分で8.47 mm超」に置き換えると、ドイツ40地点（2021〜2025年の5〜10月）の1分観測を正解として、侵食性イベントの9.7%（95%区間8.0〜11.5%）を落とした。10分値だけでは判定が決まらないイベントも数えた。

## Question

Under the RUSLE convention (Renard et al. 1997) a storm with a total of 12.7 mm or less still counts as erosive if more than 6.35 mm falls within 15 minutes. With 10-minute records, 15-minute windows are not observed. Meusburger et al. (2012) used 8.47 mm in 20 minutes instead and reported that only two of their stations had additional events due to the changed criterion. This note asks:

1. Using 1-minute observations as the reference, how many erosive events does the substitute miss?
2. From the 10-minute totals alone, for which events is the 15-minute criterion decided, and for which is it undecidable?

It is **not** a new finding that coarse temporal resolution loses erosive events or lowers erosivity estimates, nor that the intensity threshold should be lowered, not raised, to compensate: Fischer et al. (2018) showed both with 1-minute gauge data from Germany (see Related work). This note reports a split into *decided* and *undecidable* events and evaluates this particular substitute on an open data set.

## Data and method

- DWD Climate Data Center, 1-minute station observations of precipitation for Germany, historical, version v24.3 (column `RS_01`, the fifth column in the header of all 1,200 files; UTC), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source: Deutscher Wetterdienst, <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/1_minute/precipitation/historical/>. This note aggregates and reclassifies the data.
- 40 stations: of the 1,223 stations in the DWD list with records from 2021-01-01 (or earlier) to 2025-12-31 (or later), sorted by ID, those at positions floor(i x 1223 / 40), i = 0..39 (`data/stations_picked.json`). May to October, 2021-2025. 1,200 files, none missing.
- Events are delimited **on the 10-minute totals** (what a 10-minute user has): any 6-hour run totalling less than 1.27 mm is a break; the wet blocks between breaks form one event; events are cut at month ends.
- When breaks are determined, missing minutes count as zero rain. Events that have a missing minute inside them are then excluded (16). This leaves 9,079 events: 1,459 with more than 12.7 mm, 7,620 with 12.7 mm or less.
- For each event of 12.7 mm or less:
  - *Reference*: maximum 15-minute moving sum of the 1-minute values exceeds 6.35 mm.
  - *Substitute*: the sum of two adjacent 10-minute totals exceeds 8.47 mm.
  - *Decided yes*: every non-negative 1-minute series with the observed 10-minute totals has some 15-minute sum above 6.35 mm (checked as infeasibility of a system of difference constraints).
  - *Decided no*: every three adjacent 10-minute totals sum to 6.35 mm or less.
  - *Undecidable*: the rest.
- 10-minute blocks are fixed clock blocks, the same for the reference and the other rules. Rain outside an event is taken as zero, also in events of only one or two blocks. A 15-minute window can touch three adjacent blocks, so when three blocks sum to more than 6.35 mm their rain can be concentrated into one window.
- Values are handled as integers in units of 0.01 mm.

The question, the measures and the decision rule (the effect is "not negligible" if the lower 95% bound of the main measure exceeds 2%) were fixed before the data files were read. The analyses under *Exploratory* were chosen after seeing the main result.

## Results

1,715 events are erosive on the 1-minute reference (all events above 12.7 mm, plus 256 smaller ones).

| Events of 12.7 mm or less | count |
|---|---:|
| all | 7,620 |
| erosive on the 1-minute reference | 256 |
| found by the substitute | 90 |
| missed by the substitute | 166 |
| decided yes from 10-minute totals | 82 |
| ... of which missed by the substitute | 36 |
| decided no | 7,213 |
| undecidable | 325 (174 of them exceed the criterion on 1-minute data) |

**Main measure** (misses plus false positives, divided by all events that are erosive on the reference; with no false positive here it equals the miss rate). The substitute misses 166 of 1,715 erosive events, **9.7%** (95% interval 8.0-11.5%, bootstrap over stations, 10,000 resamples). Among the 256 smaller erosive events it misses 65%. It produced no false positive in this sample (an observation, not a guarantee).

The 36 events that are decided yes and yet rejected by the substitute could be recovered from 10-minute data alone. The 325 undecidable events cannot be settled without finer data.

### Exploratory (chosen after the main result)

- The missed events are small: they carry **4.3%** of the summed EI30 of all erosive events (unit energy e = 0.29 (1 - 0.72 exp(-0.05 i)) MJ/(ha mm), i in mm/h; Brown and Foster 1987, computed from 1-minute values). This is the share carried by the missed events, not the total underestimation of erosivity that a user of 10-minute data would incur.
- A single 20-minute threshold chosen on the stations at even positions i (counted from 0 in `data/stations_picked.json`) is 6.67 mm. On the stations at odd positions (953 erosive events), mismatches are:

| 20-minute threshold | missed | false | share of erosive events |
|---|---:|---:|---:|
| 8.47 mm | 89 | 0 | 9.3% |
| 6.35 mm | 0 | 21 | 2.2% |
| 6.67 mm | 8 | 10 | 1.9% |

In this data, keeping 6.35 mm for the 20-minute window is much closer to the 1-minute classification than scaling it up to 8.47 mm. The direction agrees with Fischer et al. (2018), who lower the 30-minute intensity threshold as the resolution becomes coarser.

## Related work

- Renard, K. G., Foster, G. R., Weesies, G. A., McCool, D. K., Yoder, D. C. (1997). Predicting soil erosion by water: a guide to conservation planning with the Revised Universal Soil Loss Equation (RUSLE). USDA Agriculture Handbook 703. Cited for the criterion; not re-read for this note.
- Brown, L. C., Foster, G. R. (1987). Storm erosivity using idealized intensity distributions. Trans. ASAE 30, 379-386. <https://doi.org/10.13031/2013.31957>. Cited for the unit-energy formula; not re-read for this note.
- Meusburger, K., Steel, A., Panagos, P., Montanarella, L., Alewell, C. (2012). Spatial and temporal variability of rainfall erosivity factor for Switzerland. HESS 16, 167-177. <https://doi.org/10.5194/hess-16-167-2012>. Origin of the substitute considered here. What they counted (additional events across 71 Swiss stations) differs from what is counted here, so the results here do not refute theirs.
- Fischer, F. K., Winterrath, T., Auerswald, K. (2018). Temporal- and spatial-scale and positional effects on rain erosivity derived from point-scale and contiguous rain data. HESS 22, 6505-6518. <https://doi.org/10.5194/hess-22-6505-2018>. The closest earlier work found; the methods and results on temporal scale were read, not the whole paper. Using 17 German gauges with 1-minute data (2001-2016, 4,599 erosive events) aggregated to 2 to 120 minutes, they report that the number of erosive events (12.7 mm or more, or a maximum 30-minute intensity above 12.7 mm/h) falls by 1%, 14% and 16% at 2, 60 and 120 minutes, and give a lowered intensity threshold for each resolution that keeps the number of events. This note differs in the criterion (6.35 mm in 15 minutes), in testing the 8.47 mm in 20 minutes substitute, and in separating decided from undecidable events. The percentages are not comparable with those here because the criteria differ.
- Piccarreta, M., Lazzari, M., Bentivenga, M. (2023). The influence in rainfall erosivity calculation by using different temporal resolution in Mediterranean area. Sci. Total Environ. <https://doi.org/10.1016/j.scitotenv.2023.167411>. **Only the abstract was read.** It compares 5- to 60-minute aggregations with 1-minute data from six stations in Basilicata and reports loss of erosive events and underestimation of erosivity at coarse resolution. The full text may contain counts or analyses that overlap with this note.
- Serafeim, A. V., Langousis, A., Nasta, P., Pumo, D., Romano, N., Deidda, R. (2026). Comparative analysis of rainfall erosivity estimation approaches and temporal resolution effects: a critical review supported by an observational case study. J. Hydrol. 681, 136512. <https://doi.org/10.1016/j.jhydrol.2026.136512>. Review and case study (134 stations in Sardinia) of erosivity against temporal resolution; relevant sections read.

The search was not exhaustive.

## Limitations

- Germany, May to October only. Do not transfer the numbers to winter, to other climates, or to the Swiss stations of the original study.
- Event delimitation is simplified (on 10-minute totals, cut at month ends, rain inside break periods dropped). Other rules may change the counts.
- The station bootstrap resamples whole stations. It keeps each station's own time series but does not assess variability across other observation periods, and it ignores dependence between nearby stations.
- `code/check.py` recomputes all counts with its own parser and event splitting and verifies a witness or a negative cycle for each ambiguous event. It was written by the same author, so it is a robustness check and not an independent verification.
- "Undecidable" means undecidable from the 10-minute totals and non-negativity alone. No physical upper limit on 1-minute intensity was imposed; such a limit or other observations could decide some of these events.
- The stations are a systematic sample by ID, not a random one, and the interval reflects resampling of these 40 stations. The 2% level is a criterion set for this study, not an established practical standard.
- Missing minutes: leaving out also the 51 events with a missing record within 6 hours before or after them changes the main measure from 9.7% (166 of 1,715) to 9.6% (163 of 1,702). This check was made after the main analysis, looks only within the same calendar month, and its script is not included.
- The DWD quality level (column `QN`) was not used to filter the data; only negative values and absent records were treated as missing.
- The threshold was chosen and tested on alternating stations; spatial correlation between neighbouring stations is not removed.
- The EI30 share and the threshold comparison are exploratory.
- DWD may revise files. The combined SHA-256 of the files used is in `code/fetch.py`.

## Reproduce

Python 3, standard library only (run with 3.13.0). Run from the folder that contains this README. `analyze.py` silently skips a file that is absent, so check first that `fetch.py` reports 1,200 files, 0 missing and a matching SHA-256. `MANIFEST.sha256` lists the hashes of the released files. The DWD station list used to select the 40 stations is not included; the selected IDs are. It is `ein_min_rr_Beschreibung_Stationen.txt` from the DWD folder, downloaded on 2026-12-29 (SHA-256 `545a62fcb28b086e6d3211b96e99278e6823c413e10b2c951c85a3d54fe7385f`); DWD updates this list, so a later copy will differ.

```
python -X utf8 code/fetch.py data
python -X utf8 code/analyze.py data results
python -X utf8 code/check.py data results
python -X utf8 code/followup.py data results
```

`analyze.py` writes `results/result.json`; its `verdict` string is in Japanese and means "the effect of the substitution is not negligible". `check.py` should print an empty `diff`.

## AI use

The analysis code, the check, the literature search and this text were produced with AI systems (Anthropic Claude; OpenAI Codex for searching and counter-checking prior work; Codex and Google Gemini for reviewing the package), under the direction of the author, who is responsible for the release. There has been no human expert review.

## Licence

Code: MIT. Text and result files: CC BY 4.0. See `LICENSE`. The DWD data are not redistributed here.
