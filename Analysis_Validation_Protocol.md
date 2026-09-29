# Analysis & Validation Protocol

**GeoAI Project 03 --- Environmental Inequality Analysis in Tehran
Neighborhoods**

**Responsible:** Erfan Dousti --- Analysis & Validation

## 1. Purpose

This protocol defines the methodological rules for preparing the main
indicators before the final EQI / Environmental Disadvantage
calculations.

Indicators covered: - NDVI - LST - Built-up Indicator - Green Space -
Population Exposure

No final numerical threshold is fixed at this stage. Thresholds will be
selected after the analysis-ready data and their empirical distributions
are available.

## 2. Indicator Direction

The common interpretation is:

> **Higher normalized score = better environmental condition.**

  ------------------------------------------------------------------------
  Indicator                                Direction Interpretation
  --------------------- ---------------------------- ---------------------
  NDVI                                            \+ Higher vegetation
                                                     condition → better
                                                     environmental
                                                     condition

  LST                                              − Higher land surface
                                                     temperature → worse
                                                     environmental
                                                     condition

  Built-up Indicator                               − Higher built-up
                                                     intensity → worse
                                                     environmental
                                                     condition

  Green Space                                     \+ More green space →
                                                     better environmental
                                                     condition

  Population Exposure                              − Greater population
                                                     exposure to heat →
                                                     worse environmental
                                                     condition
  ------------------------------------------------------------------------

## 3. Normalization

### Primary method: Min-Max Normalization

All continuous indicators will be transformed to the **\[0,1\]**
interval.

For positive indicators:

`X_norm = (X - X_min) / (X_max - X_min)`

For negative indicators:

`X_norm = (X_max - X) / (X_max - X_min)`

Positive indicators: **NDVI, Green Space**.

Negative indicators: **LST, Built-up Indicator, Population Exposure**.

Before normalization, each indicator must be checked for minimum,
maximum, mean, median, standard deviation, quartiles, and potential
outliers.

Extreme values must not be removed automatically. Any treatment must be
documented and justified.

## 4. Indicator-Specific Rules

### NDVI

-   Direction: **+**
-   Normalization: **Min-Max \[0,1\]**
-   Threshold: no fixed value at this stage.
-   If classification is required later, the threshold will be selected
    from the empirical distribution and scientifically justified.
-   Sensitivity: compare defensible alternative threshold/classification
    choices.

### LST

-   Direction: **−**
-   Normalization: **Min-Max \[0,1\]**
-   LST has two roles:
    1.  continuous thermal indicator;
    2.  input for Hot Surface / Population Exposure.
-   No numerical hot-surface threshold is fixed in advance.
-   Threshold selection: **distribution-based**, reproducible,
    documented, and sensitivity-tested.

### Built-up Indicator

-   Direction: **−**
-   Normalization: **Min-Max \[0,1\]**
-   If GHSL is used, the indicator should be documented as **Built-up
    Indicator**, not incorrectly labelled NDBI.
-   No fixed classification threshold is required for the continuous
    indicator.

### Green Space

-   Direction: **+**
-   Normalization: **Min-Max \[0,1\]**
-   The final metric should be selected from the analysis-ready outputs,
    such as Green Space Area, Green Space Percentage, or Green Space per
    Capita if approved.
-   Highly overlapping measures should not be combined without checking
    redundancy.

### Population Exposure

Conceptual workflow:

**LST → Hot Surface Mask → Population Overlay → Population Exposure**

-   Direction: **−**
-   Normalization: **Min-Max \[0,1\]**
-   It should only be finalized after the population dataset, LST
    hot-surface rule, and spatial overlay have passed QA.

## 5. Threshold Selection Method

Thresholds will use a **distribution-based threshold selection
framework**.

The method must consider: 1. empirical distribution; 2. scientific
meaning of the indicator; 3. spatial distribution across Tehran
neighborhoods; 4. reproducibility; 5. sensitivity to alternative
thresholds.

Where a threshold is required, multiple defensible candidate scenarios
should be tested. The final numerical value must not be selected simply
because it produces a preferred result.

A threshold is acceptable only when its selection rule is documented,
reproducible, scientifically justified, and sensitivity-tested.

## 6. Sensitivity Analysis

### 6.1 Threshold Sensitivity

For threshold-dependent analyses, compare alternative defensible
thresholds and examine: - affected neighborhood count/proportion; -
Population Exposure; - spatial pattern; - changes in classification, if
used.

### 6.2 Weight Sensitivity

The project-approved base weighting rule should be used first. If Equal
Weighting is adopted as the base case, reasonable alternative weighting
scenarios should be tested to assess stability.

### 6.3 Classification Sensitivity

If continuous indicators are converted to classes, alternative
defensible classification methods should be compared and material
changes reported.

The purpose of sensitivity analysis is to measure robustness, not to
select the result that looks preferable.

## 7. Recommended Base Method

  -----------------------------------------------------------------------
  Component                           Recommended method
  ----------------------------------- -----------------------------------
  Normalization                       Min-Max to \[0,1\]

  Positive indicators                 NDVI, Green Space

  Negative indicators                 LST, Built-up, Population Exposure

  LST threshold                       Distribution-based; numerical value
                                      not fixed yet

  Population Exposure                 Hot Surface Mask + Population
                                      Overlay

  Base weighting                      Equal Weighting, subject to project
                                      methodology approval

  Sensitivity                         Threshold + Weight + Classification
                                      sensitivity
  -----------------------------------------------------------------------

## 8. Temporal Compatibility Constraint

Current inventory dates: - Landsat LST: **2025-04-10** - Sentinel-2
NDVI: **2026-08-29** - Population: **2025-09-01** - Green Space OSM
retrieval: **2026-09-05** - DEM reference date: **not provided**

Therefore: - **NDVI--LST:** temporal compatibility remains a
methodological gate because the acquisition dates differ
substantially. - **Green Space--LST:** conditional on documenting the
temporal difference. - **Population--LST:** conditional on documenting
and approving the reference-period relationship.

The analysis must not describe differently dated observations as if they
were simultaneous.

## 9. Validation Checklist

Before producing the final normalized Master Table:

-   [ ] Final Neighborhood layer is analysis-ready.
-   [ ] Neighborhood ID is unique and non-null.
-   [ ] Raster-to-neighborhood extraction has passed QA.
-   [ ] NDVI NoData and outliers checked.
-   [ ] LST NoData, valid range, and masking checked.
-   [ ] Built-up product and indicator naming verified.
-   [ ] Green Space metric finalized.
-   [ ] Population dataset/reference period approved.
-   [ ] Population Exposure workflow validated.
-   [ ] Indicator directions applied consistently.
-   [ ] Min-Max normalization is reproducible.
-   [ ] Threshold method documented before numerical threshold
    selection.
-   [ ] Sensitivity scenarios defined before final interpretation.
-   [ ] Temporal compatibility decisions recorded.

## 10. Final Decision Gate

The protocol is ready for implementation when: 1. indicator directions
are approved; 2. normalization method is approved; 3. threshold
selection method is approved; 4. sensitivity-analysis framework is
approved; 5. dataset-to-indicator mapping is confirmed; 6. temporal
compatibility decisions are recorded; 7. no numerical threshold is
introduced without documentation and sensitivity testing.

This protocol guides the subsequent:

**Zonal Statistics → Master Table → Indicators → EQI / Environmental
Disadvantage**

workflow.
