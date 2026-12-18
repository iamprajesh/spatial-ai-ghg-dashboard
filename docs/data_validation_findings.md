# Data validation findings from the supplied CSV exports

These checks were performed on the CSV files supplied with the dashboard update. They are **not** a live inspection of the Earth Engine assets; run `python scripts/inspect_ee_assets.py` with authorized Earth Engine credentials to compare the deployed tables.

## Findings requiring source-owner confirmation

1. **Region label mismatch:** the CSVs use labels such as `Alberta_Central`, while the dashboard configuration uses `Alberta:Central`. The application now canonicalizes region names using `region_id`, so region filters and charts can match consistently.
2. **Incomplete driver coverage:** `regional_summary.csv` contains 14 regions, while `driver_regional_summary.csv` contains 13. The driver dataset is missing one configured region; the app will not fabricate that record.
3. **Regional coverage differs from national coverage:** regional emissions/coverage tables total approximately 24.659 Mha, while `national_summary.csv` reports approximately 95.8 Mha. Regional results therefore appear to represent a subset and should not be presented as a complete national breakdown without an explanation or a corrected export.
4. **Regional emissions unit needs verification:** the `total_emission_kt` values sum to approximately 6.6–7.0 million for each year. Given the reported regional area and mean intensity, these magnitudes appear inconsistent with the `kt` label. No automatic unit conversion has been applied.
5. **National uncertainty fields need correction:** the supplied `national_summary.csv` has `ci_95_lower` values greater than `ci_95_upper` in multiple years, and negative `mean_uncertainty_abs` values. These should be checked in the upstream uncertainty calculation/export before being used in the interface.

The dashboard does not silently rewrite these source values. The chart fixes improve rendering and canonical region matching, but do not make inconsistent source measurements scientifically valid.
