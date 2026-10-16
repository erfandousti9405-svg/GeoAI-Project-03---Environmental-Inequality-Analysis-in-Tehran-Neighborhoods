# EQI Methodology v1

## GeoAI Project 03 — Environmental Inequality Analysis in Tehran Neighborhoods

**Responsible:** Erfan Dousti  
**Role:** EQI Methodology & Validation  
**Status:** Version 1 — Proposed for Team Review

---

## 1. Purpose

This document defines the proposed methodology for constructing the Environmental Quality Index (EQI) and the Environmental Disadvantage Index at the neighborhood level in Tehran.

The methodology defines:

- Indicator direction
- Normalization method
- Weighting approach
- EQI construction
- Environmental Disadvantage construction
- Sensitivity analysis
- Validation requirements

At this stage, the methodology is considered a Version 1 framework for team review.

Final numerical weights and threshold values should not be fixed before the analysis-ready data are inspected.

---

## 2. Indicators

The proposed EQI framework includes the following environmental indicators:

| Indicator | Role in EQI | Direction |
|---|---|---:|
| NDVI | Vegetation condition | + |
| LST | Thermal condition | - |
| Built-up Indicator | Built-up intensity | - |
| Green Space | Green-space availability | + |
| Population Exposure | Population exposed to heat | - |

The final indicator set should be confirmed after the Master Table and analysis-ready outputs are completed.

---

## 3. Indicator Direction

The main rule of the EQI framework is:

> **Higher normalized score = better environmental condition.**

Therefore:

### Positive Indicators

Higher raw values indicate better environmental conditions.

- NDVI
- Green Space

### Negative Indicators

Higher raw values indicate worse environmental conditions.

- LST
- Built-up Indicator
- Population Exposure

The direction must be applied before the indicators are combined into the EQI.

---

## 4. Normalization

### 4.1 Primary Method

The proposed normalization method is:

> **Min-Max Normalization**

All continuous indicators will be transformed to the `[0,1]` range.

The purpose is to place indicators with different units and value ranges onto a common scale.

### 4.2 Positive Indicators

For positive indicators:

```text
X_norm = (X - X_min) / (X_max - X_min)
```

A higher raw value therefore produces a higher normalized score.

Positive indicators:

- NDVI
- Green Space

### 4.3 Negative Indicators

For negative indicators:

```text
X_norm = (X_max - X) / (X_max - X_min)
```

A higher raw value therefore produces a lower normalized score.

Negative indicators:

- LST
- Built-up Indicator
- Population Exposure

### 4.4 Interpretation

After normalization:

```text
0 → relatively worse environmental condition
1 → relatively better environmental condition
```

This common direction allows the indicators to be combined into a single EQI.

---

## 5. Weighting Method

### 5.1 Base Weighting

The proposed base weighting approach is:

> **Equal Weighting**

Each indicator receives the same initial weight.

If `n` indicators are included:

```text
w_i = 1 / n
```

with:

```text
Σ w_i = 1
```

For example, if five indicators are included, the initial weight of each indicator would be:

```text
w_i = 0.20
```

This value is only a base methodological scenario and should not be considered a final approved weighting scheme before team review.

### 5.2 Rationale for the Base Method

Equal weighting provides:

- A transparent starting point
- Simple reproducibility
- No implicit preference for one indicator
- A clear baseline for sensitivity analysis

Alternative weighting strategies may be evaluated later if justified by the methodology and data characteristics.

---

## 6. EQI Construction

The proposed EQI is a weighted combination of the normalized indicators.

For `n` indicators:

```text
EQI = Σ (w_i × X_norm_i)
```

where:

- `w_i` = weight of indicator `i`
- `X_norm_i` = normalized and direction-adjusted value of indicator `i`

The resulting EQI is expected to remain within the `[0,1]` range when weights are non-negative and sum to 1.

### Interpretation

Higher EQI values indicate relatively better environmental conditions.

Lower EQI values indicate relatively poorer environmental conditions.

---

## 7. Environmental Disadvantage Index

The Environmental Disadvantage Index is proposed as the inverse of the normalized EQI:

```text
Environmental Disadvantage = 1 - EQI
```

### Interpretation

Higher values indicate greater environmental disadvantage.

Lower values indicate lower environmental disadvantage.

This formulation provides a directly interpretable measure of environmental disadvantage while maintaining consistency with the EQI framework.

This definition is a proposed Version 1 approach and should be confirmed by the project team before final implementation.

---

## 8. Threshold Handling

No final numerical threshold should be fixed at this stage.

Threshold-dependent analyses, particularly hot-surface identification for Population Exposure, should use a documented and reproducible threshold-selection method.

The proposed approach is:

> **Distribution-Based Threshold Selection**

The threshold should be selected after the final analysis-ready data are available and their empirical distributions have been examined.

The selected threshold must be:

- Reproducible
- Scientifically justified
- Consistent with the analytical objective
- Documented
- Tested through sensitivity analysis

---

## 9. Sensitivity Analysis

Sensitivity analysis will be used to determine whether the final EQI and Environmental Disadvantage results are robust to reasonable methodological changes.

### 9.1 Threshold Sensitivity

For threshold-dependent indicators, alternative defensible threshold scenarios should be tested.

The following outputs should be compared:

- Number and proportion of affected neighborhoods
- Population Exposure
- Spatial distribution
- EQI values
- Neighborhood rankings
- Classification results, if classification is used

---

### 9.2 Weight Sensitivity

The Equal Weighting scenario will be used as the base case.

Alternative reasonable weighting scenarios may then be tested.

The analysis should evaluate:

- Changes in EQI values
- Changes in Environmental Disadvantage values
- Changes in neighborhood ranking
- Changes in spatial patterns
- Overall stability of conclusions

The purpose is not to select the weighting method that gives the preferred result.

The purpose is to determine how sensitive the conclusions are to weighting assumptions.

---

### 9.3 Classification Sensitivity

If EQI or Environmental Disadvantage values are converted into classes, alternative defensible classification methods may be compared.

The effect on:

- Neighborhood class
- Spatial distribution
- Ranking
- Interpretation

should be documented.

---

## 10. Validation Framework

Before final EQI calculation, the following validation checks should be completed.

### Data Validation

- [ ] Missing values checked
- [ ] NoData values handled
- [ ] Outliers inspected
- [ ] Duplicate records checked
- [ ] Neighborhood count confirmed
- [ ] Final Master Table confirmed

### Indicator Validation

- [ ] NDVI direction confirmed
- [ ] LST direction confirmed
- [ ] Built-up direction confirmed
- [ ] Green Space direction confirmed
- [ ] Population Exposure direction confirmed
- [ ] Indicator definitions documented

### Normalization Validation

- [ ] Min-Max formulas correctly implemented
- [ ] All normalized indicators fall within `[0,1]`
- [ ] Positive indicators have the correct direction
- [ ] Negative indicators have the correct direction
- [ ] Extreme values are documented

### Weighting Validation

- [ ] Weights are non-negative
- [ ] Sum of weights equals 1
- [ ] Base weighting scenario is documented
- [ ] Alternative weighting scenarios are documented if tested

### EQI Validation

- [ ] EQI calculation is reproducible
- [ ] EQI values remain within the expected range
- [ ] Higher EQI represents better environmental condition
- [ ] Environmental Disadvantage interpretation is consistent with EQI
- [ ] Ranking stability is assessed

---

## 11. Sensitivity and Robustness Criteria

The results should be considered more robust when reasonable changes in:

- Thresholds
- Indicator weights
- Classification method

Do not substantially change the main spatial conclusions or neighborhood ranking patterns.

Large changes should be documented as methodological sensitivity or limitations.

Sensitivity analysis must be used to evaluate robustness, not to select a preferred result.

---

## 12. Temporal Compatibility

Temporal compatibility must be considered when combining indicators derived from datasets with different reference dates.

Current project considerations include differences among:

- Landsat LST
- Sentinel-2 NDVI
- Population data
- OSM Green Space data

The project must not interpret differently dated observations as if they were collected simultaneously.

Temporal compatibility decisions should be documented before final interpretation of relationships among indicators.

---

## 13. Relationship to Research Questions

The EQI framework should remain consistent with the project's planned analytical relationships, including:

- NDVI and LST
- Built-up and LST
- Green Space and LST
- Population and LST
- Population / Heat Exposure

The final indicator-to-analysis mapping must be confirmed using the analysis-ready Master Table.

---

## 14. Final Decision Gate

The EQI methodology can proceed to final implementation when:

- [ ] Indicator directions are approved
- [ ] Normalization method is approved
- [ ] Base weighting method is approved
- [ ] Indicator-to-EQI mapping is confirmed
- [ ] Threshold selection method is approved
- [ ] Population Exposure methodology is validated
- [ ] Sensitivity analysis framework is defined
- [ ] Master Table has passed QA
- [ ] Temporal compatibility decisions are documented
- [ ] EQI and Environmental Disadvantage formulas are confirmed

No final numerical weight or threshold should be introduced without documentation and validation.

---

## 15. Proposed Analytical Workflow

```text
Analysis-ready Data
        ↓
Data QA
        ↓
Indicator Validation
        ↓
Min-Max Normalization
        ↓
Direction Adjustment
        ↓
Weight Assignment
        ↓
EQI Calculation
        ↓
Environmental Disadvantage
        ↓
Sensitivity Analysis
        ↓
Validation
        ↓
Final Spatial Analysis
```

---

## 16. Expected Output

The output of this task is:

```text
EQI_Methodology_v1.md
```

This document will provide the methodological basis for the next stage of:

```text
Master Table
    ↓
Indicators
    ↓
Normalization
    ↓
EQI
    ↓
Environmental Disadvantage
    ↓
Spatial Analysis
```

---

## 17. Status

**Document:** EQI Methodology v1  
**Responsible:** Erfan Dousti  
**Status:** Proposed for Team Review  
**Final weights and numerical thresholds:** Not fixed at this stage
