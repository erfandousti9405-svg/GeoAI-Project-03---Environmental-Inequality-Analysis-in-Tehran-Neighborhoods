# GeoAI Integration — Step 1 (DRAFT)

Sources: EQI_scenario_comparison.csv, master_table_v2.csv, priority_for_Ali_CORRECTED.csv.

- EQI rows: 375
- master v2 rows: 375
- Soheil rows: 375
- code overlap EQI-master: 375
- code overlap EQI-Soheil: 375
- LST Soheil-vs-EQI >0.5C: 0
- LST simple-vs-EQI >0.5C: 353
- Soheil NoData: 22
- missing EQI equal: 0
- missing EQI entropy: 0

## Important limitations
- This is NOT Master Table v3. Its master-source columns are from v2.
- EQI is from the earlier scenario comparison, not independently verified against the newer EQI_final.csv.
- Built-up QA remains open; EQI values are provisional.
- The two Soheil LST columns have different meanings/values and are preserved separately. Do not silently substitute one for the other.
- Soheil priority is a proxy, not verified population-weighted heat exposure.
- Disadvantage = 1-EQI is a draft mathematical transformation, not a separately validated index.
- NDVI temporal mismatch requires a documented decision.
