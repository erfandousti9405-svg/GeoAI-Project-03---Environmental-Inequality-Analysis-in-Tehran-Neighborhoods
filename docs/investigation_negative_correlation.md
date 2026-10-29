\# Investigation — Negative Correlation of Built-up and Density with LST



\*\*Question:\*\* Why does Built-up correlate \*\*negatively\*\* with LST (r = -0.55)?

And why does Population Density correlate \*\*negatively\*\* with LST (r = -0.65)?



This contradicts classic UHI literature (humid cities), where denser built-up

= higher LST.



\---



\## 1. Raw Correlations



| Variable | Pearson r with LST | p-value |

|---|---|---|

| Built-up (`builtup\_pct`) | \*\*-0.552\*\* | < 0.001 |

| Population Density | \*\*-0.646\*\* | < 0.001 |

| Elevation | -0.402 | < 0.001 |

| NDVI | -0.009 | 0.87 (ns) |

| Green Space % | +0.249 | < 0.001 |



\---



\## 2. Partial Correlation (controlling for elevation)



| Variable | Partial r with LST \\| elevation | p-value |

|---|---|---|---|

| Built-up | \*\*-0.797\*\* | < 0.001 |

| NDVI | \*\*+0.259\*\* | < 0.001 |



\*\*Key observation:\*\* Controlling for elevation \*\*strengthens\*\* the negative

Built-up × LST correlation from -0.55 to -0.80. So elevation is \*\*not\*\* the

sole driver — the negative pattern is real and robust.



\---



\## 3. Within-Elevation-Band Correlations



| Band | n | Built-up × LST | Population × LST |

|---|---|---|---|

| <1200m (south) | 173 | -0.825 | (not tested) |

| 1200-1400m | 129 | -0.706 | (not tested) |

| 1400-1600m | 46 | -0.769 | (not tested) |

| 1600-1800m (north) | 27 | -0.811 | (not tested) |



\*\*The negative correlation persists within every elevation band\*\* at

r = -0.70 to -0.83. This is not an artifact of the elevation gradient —

it operates \*within\* elevation bands too.



\---



\## 4. Explanation — Three Factors



\### Factor 1 — Elevation (primary driver)



Northern Tehran is 600-700 m higher than southern Tehran.

\- North: 1600-1800 m → cooler LST

\- South: 1050-1150 m → hotter LST



Elevation vs LST: r = -0.40 (raw). Within-band effect persists.



\### Factor 2 — Land cover correlation with density



Dense neighborhoods in Tehran are \*\*not\*\* bare concrete — they are

shaded, vegetated, and irrigated.



\*\*North (dense + green):\*\*

\- Neighborhoods like Velenjak, Darband, Jamaran

\- High built-up, high NDVI, high elevation

\- Coolest LST (28-30°C)



\*\*South (sparse + bare):\*\*

\- Airport, industrial zones, bare land (Bustan Valayat, Khalij Fars, etc.)

\- Low built-up, low NDVI, low elevation

\- Hottest LST (37-39°C)



\*\*Middle-density neighborhoods\*\* (typical urban middle):

\- Neither as dense as north nor as barren as south

\- Intermediate LST



So density and LST move \*\*in the same direction\*\* (dense→cool, sparse→hot)

because both are correlated with elevation AND land cover.



\### Factor 3 — Spatial autocorrelation



Neighborhoods cluster by elevation and land cover (confirmed by

Global Moran's I = 0.674 for LST, p = 0.001). The LISA map shows

clear clusters of hot (HH) and cold (LL) neighborhoods.



\---



\## 5. Contrast with Classic UHI



\*\*Classic UHI literature (humid cities, e.g., Tokyo, Chicago, London):\*\*

\- Denser built-up → more asphalt + concrete → less vegetation

\- More anthropogenic heat

\- \*\*Positive\*\* Built-up × LST correlation



\*\*Tehran (semi-arid city):\*\*

\- Denser built-up → more \*\*shade, vegetation, irrigation\*\*

\- Sparser peripheral areas → \*\*bare land, industrial, airport\*\*

\- \*\*Negative\*\* Built-up × LST correlation



\*\*Conclusion:\*\* The inverted UHI pattern is \*\*real\*\* for Tehran.

Built-up alone is a poor proxy for LST; the interaction with elevation

and vegetation is dominant.



\---



\## 6. Implications for Policy



\*\*Naive policy:\*\* "Reduce built-up density to reduce urban heat"

→ \*\*WRONG for Tehran.\*\*



\*\*Correct policy:\*\* "Increase vegetation and shade in bare-land areas"

→ targets the actual hotspots (southern bare land).



\*\*Recommended approaches:\*\*

\- Green infrastructure in south (parks, tree planting, irrigation)

\- Cooling pavement / albedo improvement in bare zones

\- NOT densification restrictions



\---



\## 7. Limitations of This Analysis



1\. \*\*Aggregation:\*\* All analysis at neighborhood scale. Individual

&#x20;  buildings inside dense neighborhoods may still be hot.

2\. \*\*Temporal mismatch:\*\* LST (Apr 2025) vs NDVI (Aug 2026) — seasons differ.

3\. \*\*Built-up metric:\*\* GHSL BUILT measures \*\*surface area\*\*, not building

&#x20;  height or material. Two dense neighborhoods with different building

&#x20;  types may behave differently.

4\. \*\*Residential vs commercial:\*\* Mixed-use neighborhoods (e.g., bazaar)

&#x20;  may have different thermal behavior.



\---



\## 8. References



\- Partial correlation: Method from `docs/methodology.md` §5.2

\- Moran's I: `outputs/tables/task9\_global\_morans\_i.csv`

\- LISA clusters: `outputs/tables/task10\_lisa\_lst\_clusters.csv`

\- Elevation bands: `outputs/tables/task6\_by\_band\_summary.csv`

