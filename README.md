# Health Extension Specification

- **Title:** Health
- **Identifier:** <https://stac-extensions.github.io/health/v0.2.0/schema.json>
- **Field Name Prefix:** health
- **Scope:** Item, Collection, Asset
- **Extension [Maturity Classification](https://github.com/radiantearth/stac-spec/tree/master/extensions/README.md#extension-maturity):** Proposal
- **Owner**: [@PondiB](https://github.com/PondiB)

This document explains the Health Extension to the [SpatioTemporal Asset Catalog](https://github.com/radiantearth/stac-spec)
(STAC) specification.

It describes the epidemiological meaning of a dataset: what kind of record it is, which disease, pathogen,
vector or host it concerns, what is measured, how cases were defined, how the data are disaggregated and
aggregated in space and time, and whether the payload contains personal data. Everything else (titles,
keywords, providers, licences, versions, citations, CRS, grids, tabular schemas) uses core STAC or an existing
extension; see [Reused extensions](#reused-extensions).

Out of scope: pathogen sequences and phylogenies, software, and laboratory or clinical data without a geographic
reference.

- Examples:
  - Outcomes: [RVF weekly case counts](examples/item-outcome-rvf.json),
    [Eurostat standardised death rate by NUTS 2](examples/item-outcome-eurostat-mortality-rate.json)
  - Digital signal: [Ebola news events](examples/item-digital-signal-ebola-news.json)
  - Vectors: [*Aedes sticticus*](examples/item-vector-aedes.json),
    [*Dermacentor reticulatus*](examples/item-vector-dermacentor.json)
  - Hosts: [wild boar](examples/item-host-wildboar.json), [common vole](examples/item-host-rodent.json),
    [Laridae](examples/item-host-laridae.json)
  - Covariates: [temperature](examples/item-covariate-temperature.json),
    [precipitation](examples/item-covariate-precipitation.json),
    [vegetation](examples/item-covariate-vegetation.json), [humidity](examples/item-covariate-humidity.json),
    [wind](examples/item-covariate-wind.json), [Collection](examples/collection.json)
  - Model output: [WNV *Culex* suitability](examples/item-model-wnv-suitability.json)
  - [PySTAC usage](examples/pystac_usage.py)
- [JSON Schema](json-schema/schema.json)
- [Changelog](./CHANGELOG.md)

## Fields

The fields in the table below can be used in these parts of STAC documents:

- [ ] Catalogs
- [x] Collections
- [x] Item Properties (incl. Summaries in Collections)
- [x] Assets (for both Collections and Items, incl. Item Asset Definitions in Collections)
- [ ] Links

| Field Name | Type | Description |
| --- | --- | --- |
| health:data_type | [Data Type](#data-type) | **REQUIRED** in Item properties. Kind of record. |
| health:measure | [Measure](#measure) | What the values represent. |
| health:disease_codes | \[string] | Disease or condition codes as prefixed identifiers, e.g. `ICD10:A92.3`, `ICD11:1D46`, `SNOMEDCT:37109004`. |
| health:pathogen_taxa | \[string] | Pathogen taxa as prefixed identifiers, e.g. `NCBITaxon:11082`. |
| health:vector_taxa | \[string] | Vector taxa as prefixed identifiers, e.g. `GBIF:1652991`. |
| health:host_taxa | \[string] | Host or reservoir taxa as prefixed identifiers, e.g. `GBIF:7705930`. |
| health:case_status | \[[Case Status](#case-status)] | Case classifications included in the data. |
| health:disaggregation | \[string] | Population strata reported separately: any of `sex`, `gender`, `age`. |
| health:spatial_unit | string | Areal reporting unit for aggregated data. See [Spatial Unit](#spatial-unit). |
| health:temporal_resolution | [Temporal Resolution](#temporal-resolution) | Reporting or aggregation cadence. |
| health:week_system | string | `iso_8601` (Monday start) or `mmwr` (US CDC, Sunday start). **REQUIRED** if `health:temporal_resolution` is `weekly`. |
| health:personal_data | [Personal Data](#personal-data) | Identifiability of the payload. |

Field values set on an Item apply to all of its assets. Set a field on an asset only where the asset differs,
e.g. a modelled suitability layer (`model_output`) inside a `vector` Item.

On `outcome` and `environmental_sample` data, `health:disease_codes` and the taxa fields name what was measured.
On other data types they name the diseases and organisms the data are relevant to, e.g. a temperature layer
prepared for West Nile virus models. Omit them when the data are not specific to any disease.

### Data Type

| Value | Meaning |
| --- | --- |
| `outcome` | Observed health outcomes in people or animals: cases, deaths, notifications, serosurveys |
| `vector` | Arthropod vector occurrence, abundance or infection |
| `host` | Host or reservoir species distribution, abundance or competence |
| `covariate` | Environmental, demographic, health-system or intervention predictor, e.g. vaccination coverage |
| `environmental_sample` | Pathogen detection in environmental samples, e.g. wastewater |
| `digital_signal` | Event-based or digital surveillance: news, social media, search trends |
| `model_output` | Modelled risk, suitability, nowcast or forecast |

Use `model_output` whenever the values are modelled, including distribution models of vectors and hosts; find such
data through `health:vector_taxa` or `health:host_taxa` rather than `health:data_type`. Infection or exposure
measured in animals, e.g. a serosurvey in livestock, is `outcome`; the distribution, abundance or competence of a
host species is `host`.

### Measure

| Value | Meaning |
| --- | --- |
| `line_list` | One record per case or individual |
| `event` | One record per reported event or outbreak |
| `count` | Aggregated counts |
| `rate` | Counts divided by a population at risk. Add a link with `rel` set to `denominator` pointing to the population data. |
| `prevalence` | Proportion positive in a tested or surveyed population, incl. seroprevalence |
| `presence_only` | Occurrence records without confirmed absences |
| `presence_absence` | Occurrence records with confirmed absences |
| `abundance` | Counts or densities of organisms |
| `suitability` | Relative or probabilistic suitability or risk surface |
| `other` | Another measure; explain in `description` |

### Case Status

| Value | Meaning |
| --- | --- |
| `suspected` | Meets clinical criteria only |
| `probable` | Meets clinical criteria with an epidemiological link or presumptive test |
| `confirmed` | Laboratory confirmed |
| `unspecified` | Classification not reported by the source |

Use the case definitions of the reporting authority, e.g. the EU case definitions in
Commission Implementing Decision (EU) 2018/945, and reference them in `description` or a link.

### Spatial Unit

Use for data aggregated to areal units. Raster grids are described with the
[projection](https://github.com/stac-extensions/projection) extension and `gsd`; do not repeat them here.

Recommended forms: `<scheme>-<version>:<level>` or `<scheme>:<level>` when the version is unknown.

| Example | Meaning |
| --- | --- |
| `country` | ISO 3166-1 countries |
| `NUTS-2021:3` | NUTS 2021 level 3 |
| `GADM-4.1:2` | GADM 4.1 administrative level 2 |
| `LAU-2021` | Local Administrative Units 2021 |
| `site` | Sampling sites, traps or facilities |

### Temporal Resolution

| Value | Meaning |
| --- | --- |
| `event` | Individual events or irregular timestamps |
| `daily` | One value per day |
| `weekly` | One value per week; requires `health:week_system` |
| `dekadal` | One value per dekad (three per month) |
| `monthly` | One value per calendar month |
| `quarterly` | One value per calendar quarter |
| `annual` | One value per year |
| `multi_year` | One value over several years, e.g. Fourier-processed or climatological composites |
| `other` | Another cadence; explain in `description` |

Omit this field for data that do not vary in time, such as elevation or soil type. If weeks follow neither
ISO 8601 nor MMWR, use `other` and describe the weeks in `description`.

### Personal Data

| Value | Meaning |
| --- | --- |
| `none` | No personal data |
| `aggregated` | Aggregated statistics derived from personal data |
| `anonymised` | Individual-level records treated as anonymised |
| `pseudonymised` | Individual-level records with identifiers replaced |
| `identifiable` | Contains directly identifying personal data |

Set this field on `outcome`, `environmental_sample` and `digital_signal` data. Access conditions
(registration, data use agreements) are not part of this extension.

## Reused extensions

| Concern | Use |
| --- | --- |
| Keywords, providers, licence, created/updated | Core STAC (common metadata) |
| Licence without an SPDX identifier, e.g. a data use agreement | Core STAC: `license` set to `other` and a link with `rel` set to `license` |
| Access that needs an account or registration | [authentication](https://github.com/stac-extensions/authentication): `auth:schemes`, `auth:refs` |
| Access conditions, legal basis, purpose and Health Data Access Body (EHDS) | A [HealthDCAT-AP](https://data.health.europa.eu/healthdcat-ap/releases/latest/) record, linked with `rel` set to `describedby` |
| Dataset version | [version](https://github.com/stac-extensions/version): `version` |
| DOI, citation and related publications | [scientific](https://github.com/stac-extensions/scientific): `sci:doi`, `sci:citation`, `sci:publications` |
| CRS and grid | [projection](https://github.com/stac-extensions/projection) |
| Multi-dimensional arrays | [datacube](https://github.com/stac-extensions/datacube) |
| Tabular columns | [table](https://github.com/stac-extensions/table) |
| Checksums and sizes | [file](https://github.com/stac-extensions/file) |
| Machine learning models | [mlm](https://github.com/stac-extensions/mlm) |
| Embeddings from geospatial foundation models | [embeddings](https://github.com/stac-extensions/embeddings) |
| Collection-level asset templates | [item-assets](https://github.com/stac-extensions/item-assets) |

## Contributing

All contributions are subject to the
[STAC Specification Code of Conduct](https://github.com/radiantearth/stac-spec/blob/master/CODE_OF_CONDUCT.md).
For contributions, please follow the
[STAC specification contributing guide](https://github.com/radiantearth/stac-spec/blob/master/CONTRIBUTING.md). Instructions
for running tests are copied here for convenience.

### Running tests

The same checks that run as checks on PR's are part of the repository and can be run locally to verify that changes are valid.
To run tests locally, you'll need `npm`, which is a standard part of any
[node.js installation](https://nodejs.org/en/download/).

First you'll need to install everything with npm once. Just navigate to the root of this repository and on
your command line run:

```bash
npm ci
```

Then to check markdown formatting and test the examples against the JSON schema, you can run:

```bash
npm test
```

This will spit out the same texts that you see online, and you can then go and fix your markdown or examples.

If the tests reveal formatting problems with the examples, you can fix them with:

```bash
npm run format-examples
```
