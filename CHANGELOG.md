# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

Schema identifier is now `v0.2.0`. Twelve fields, each specific to health; one required (`health:data_type`)
and one conditional (`health:week_system`). Fields that duplicated core STAC or other extensions are removed.

### Added

- `health:measure`: line list, event, count, rate, prevalence, presence, abundance, suitability.
- `health:host_taxa` for host and reservoir species.
- `health:case_status`: suspected, probable, confirmed, unspecified.
- `health:disaggregation`: sex, gender, age.
- `denominator` link relation for `rate` data.
- `dekadal` value for `health:temporal_resolution`.
- Example: Eurostat `hlth_cd_asdr2` standardised death rate by NUTS 2 (rate, sex/age, denominator link).
- Usage rules, without schema changes: meaning of disease codes and taxa on non-outcome data; modelled host and
  vector distributions are `model_output`; animal infection is `outcome`; omit `health:temporal_resolution`
  for time-invariant data; weeks that are neither ISO 8601 nor MMWR use `other`.
- Scope note: pathogen sequences, software and non-spatial laboratory or clinical data are out of scope.
- Reused extensions: non-SPDX licences, authentication extension for registered access, `sci:publications`,
  and a `describedby` link to a HealthDCAT-AP record for EHDS access conditions.

### Changed

- `health:data_type` values: `outcome`, `vector`, `host`, `covariate`, `environmental_sample`,
  `digital_signal`, `model_output`. Count, rate and mortality distinctions moved to `health:measure`.
  `covariate` now includes intervention predictors such as vaccination coverage.
- `health:disease_codes`, `health:pathogen_taxa`, `health:vector_taxa`, `health:host_taxa` require
  prefixed identifiers (`ICD10:`, `ICD11:`, `SNOMEDCT:`, `NCBITaxon:`, `GBIF:`) and unique items.
- Renamed `health:pathogen_taxon_ids` to `health:pathogen_taxa` and `health:vector_species` to `health:vector_taxa`.
- Renamed `health:gdpr_status` to `health:personal_data`
  (values `none`, `aggregated`, `anonymised`, `pseudonymised`, `identifiable`).
- `health:spatial_unit` now carries the classification version (`NUTS-2021:3`) and is only for areal aggregates.
- Examples use STAC 1.1.0; Ebola news reclassified from case reports to `digital_signal`.
- Example files `item-epidemiological-*` renamed to `item-outcome-rvf.json` and `item-digital-signal-ebola-news.json`.
- README reduced to the specification.

### Removed

- `health:keywords` (use core `keywords`), `health:data_source_system` (use `providers`),
  `health:data_version` (use version extension `version`), `health:data_as_of` (use core `updated`).
- `health:spatial_coverage` (use `geometry`/`bbox`), `health:access_level` (not health-specific),
  `health:spatial_unit_version` (merged into `health:spatial_unit`).
- `health:completeness_score` (no defined computation) and `health:uncertainty_type` (model metadata).
- Fields from 0.1.0: `reference_date_type`, `reporting_lag_days`, `revision_status`, `minimum_cell_size`,
  `suppression_method`, `population_denominator` (now a `denominator` link), `sex_disaggregated` and
  `age_bands_available` (now `health:disaggregation`), `surveillance_type`, `case_definition_url`
  (now `health:case_status` plus a link), `ascertainment_note`, `data_use_agreement_url`, `data_controller`,
  `countermeasures_period`, `outbreak_phase`, `bias_evaluation_url`.
- `ecdc` value of `health:week_system` (ECDC reports in ISO 8601 weeks).
- README sections on LangChain/RAG, pgstac, LangGraph agents and the MOOD crosswalk (project documentation, not specification).

### Fixed

- Schema: a weekly asset no longer fails validation when its Item's properties set `health:week_system`;
  assets inherit it, as Item values apply to all assets.
- GBIF keys in examples pointed to other species: *Aedes sticticus* `1652209` → `1651405`,
  *Dermacentor reticulatus* `2178242` → `2183432`, *Culex pipiens*/*modestus* `1652237`/`4525843` → `1652991`/`1653695`.
- Pathogen taxa: `NCBITaxon:1980471` (Hantaan orthohantavirus) → `1980442` (*Orthohantavirus*) for the common vole;
  `NCBITaxon:1980456` (Andes orthohantavirus) → `3052518` (*Orthonairovirus haemorrhagiae*, CCHF virus) for *Dermacentor*;
  `NCBITaxon:186538` (Zaire ebolavirus) → `565995` (Bundibugyo virus, the cause of the 2026 DRC/Uganda outbreak) for Ebola news.
- *Dermacentor* example: removed `A68.1` (tick-borne relapsing fever); common vole example: Tula, not Puumala, orthohantavirus.
- RVF example: `pseudonymised` → `aggregated`, as the asset holds weekly counts by country.
- Host examples no longer carry human ICD codes; the pathogen taxa identify the disease system.

## [0.1.0] - 2026-07-23

### Added

- Initial Health Extension Proposal (`v0.1.0`) for geospatial public-health and epidemic-intelligence datasets.
- Fields for data type, disease/pathogen coding, spatial reporting units, temporal cadence, privacy/disclosure control, and surveillance vintage.
- Examples (real open assets unless noted): ECDC / RKI / PCM-DPC surveillance; VectAbundance *Aedes* observations;
  WNV host competence tables; ERA5, WorldPop, hospital density, MODIS EVI covariates; *Culex* and
  *Ixodes* spatial model outputs (Zenodo DOIs from the open-data list).
- Byte-pinned provisional ECDC CSV under `examples/assets/` with `file:checksum`.
- Illustrative primary-suppression fixture (`minimum_cell_size: 5`, `suppression_method: primary_only`).
- RKI `incidence_rate` example with `population_denominator`; model Item `derived_from` → VectAbundance.
- Document reuse of the community Embedding extension (`emb:`) for geospatial FM embedding products.
- Reuse guidance for scientific, datacube, table, classification, projection, file, processing, authentication, anonymized-location, and MLM
  extensions.

### Changed

- Schema URI and package version set to Proposal `0.1.0` (not a stable `1.0.0` release).

[Unreleased]: <https://github.com/PondiB/health/compare/v0.1.0...HEAD>
[0.1.0]: <https://github.com/PondiB/health/releases/tag/v0.1.0>
