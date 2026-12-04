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

### Data Type

| Value | Meaning |
| --- | --- |
| `outcome` | Observed health outcomes in people or animals: cases, deaths, notifications, serosurveys |
| `vector` | Arthropod vector occurrence, abundance or infection |
| `host` | Host or reservoir species distribution, abundance or competence |
| `covariate` | Environmental, demographic or health-system predictor |
| `environmental_sample` | Pathogen detection in environmental samples, e.g. wastewater |
| `digital_signal` | Event-based or digital surveillance: news, social media, search trends |
| `model_output` | Modelled risk, suitability, nowcast or forecast |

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
| Dataset version | [version](https://github.com/stac-extensions/version): `version` |
| DOI and citation | [scientific](https://github.com/stac-extensions/scientific): `sci:doi`, `sci:citation` |
| CRS and grid | [projection](https://github.com/stac-extensions/projection) |
| Multi-dimensional arrays | [datacube](https://github.com/stac-extensions/datacube) |
| Tabular columns | [table](https://github.com/stac-extensions/table) |
| Checksums and sizes | [file](https://github.com/stac-extensions/file) |
| Machine learning models | [mlm](https://github.com/stac-extensions/mlm) |
| Embeddings from geospatial foundation models | [embeddings](https://github.com/stac-extensions/embeddings) |
| Collection-level asset templates | [item-assets](https://github.com/stac-extensions/item-assets) |

### 4. Multi-step Agent with LangGraph

[LangGraph](https://langchain-ai.github.io/langgraph/) enables stateful,
multi-step agent workflows with cycles and conditional branching. This is
useful when a single tool call is not enough — for example, an agent that
searches the catalogue, evaluates whether the results are sufficient,
refines the query if needed, and then synthesises a final answer.

```text
         ┌──────────────────────────────┐
         │          START               │
         └──────────┬───────────────────┘
                    ▼
         ┌──────────────────────────────┐
         │    plan_query                │
         │  (parse intent → filters)    │
         └──────────┬───────────────────┘
                    ▼
         ┌──────────────────────────────┐
         │    search_catalogue          │
         │  (call STAC API via tool)    │
         └──────────┬───────────────────┘
                    ▼
         ┌──────────────────────────────┐
         │    evaluate_results          │◀─────┐
         │  (enough? relevant?)         │      │
         └──────────┬───────────────────┘      │
                    │                          │
              ┌─────┴──────┐                   │
              │            │                   │
          sufficient   insufficient            │
              │            │                   │
              ▼            ▼                   │
         ┌─────────┐  ┌────────────┐           │
         │ respond  │  │  refine    │───────────┘
         └─────────┘  │  query     │
                      └────────────┘
```

**Define the agent state and graph:**

```python
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END

class CatalogueState(TypedDict):
    question: str
    filters: dict
    results: list[dict]
    refinement_count: int
    answer: str

def plan_query(state: CatalogueState) -> CatalogueState:
    """LLM translates the natural-language question into STAC filters."""
    from langchain_anthropic import ChatAnthropic

    llm = ChatAnthropic(model="claude-sonnet-5")
    plan_prompt = (
        "You are a STAC Health catalogue planner. Given a user question, "
        "extract structured search filters.\n\n"
        "Available filters:\n"
        "- data_type: case_reports | vector_occurrence | host_distribution "
        "| covariate | model_output | environmental_sampling\n"
        "- disease_codes: ICD-10 codes (A92.4=RVF, A92.3=WNV, A98.0=CCHF, "
        "A98.4=Ebola, J09=HPAI, A84=TBE, A98.5=Hanta)\n"
        "- spatial_coverage: ISO 3166-1 alpha-3 codes\n"
        "- temporal_resolution: daily | weekly | monthly | annual | multi_year\n"
        "- access_level: open | registered | controlled_access | consortium_only\n"
        "- bbox: [west, south, east, north]\n"
        "- datetime_range: RFC 3339 range\n\n"
        f"Question: {state['question']}\n\n"
        "Return a JSON object with only the relevant filters."
    )
    response = llm.invoke(plan_prompt)
    import json
    filters = json.loads(response.content)
    return {"filters": filters, "refinement_count": state.get("refinement_count", 0)}

def search_catalogue(state: CatalogueState) -> CatalogueState:
    """Call the STAC API with the planned filters."""
    import httpx

    STAC_API = "https://your-stac-api.example.com"
    body = {"limit": 10}

    filters = state["filters"]
    cql_filters = []
    if filters.get("data_type"):
        cql_filters.append({
            "op": "=",
            "args": [{"property": "health:data_type"}, filters["data_type"]],
        })
    if filters.get("disease_codes"):
        for code in filters["disease_codes"]:
            cql_filters.append({
                "op": "a_contains",
                "args": [{"property": "health:disease_codes"}, [code]],
            })
    if filters.get("spatial_coverage"):
        for country in filters["spatial_coverage"]:
            cql_filters.append({
                "op": "a_contains",
                "args": [{"property": "health:spatial_coverage"}, [country]],
            })
    if filters.get("temporal_resolution"):
        cql_filters.append({
            "op": "=",
            "args": [
                {"property": "health:temporal_resolution"},
                filters["temporal_resolution"],
            ],
        })
    if filters.get("access_level"):
        cql_filters.append({
            "op": "=",
            "args": [{"property": "health:access_level"}, filters["access_level"]],
        })
    if filters.get("bbox"):
        body["bbox"] = filters["bbox"]
    if filters.get("datetime_range"):
        body["datetime"] = filters["datetime_range"]
    if cql_filters:
        body["filter"] = (
            {"op": "and", "args": cql_filters}
            if len(cql_filters) > 1
            else cql_filters[0]
        )
        body["filter-lang"] = "cql2-json"

    resp = httpx.post(f"{STAC_API}/search", json=body)
    resp.raise_for_status()
    features = resp.json().get("features", [])

    results = []
    for item in features:
        props = item["properties"]
        results.append({
            "id": item["id"],
            "title": props.get("title", item["id"]),
            "data_type": props.get("health:data_type"),
            "disease_codes": props.get("health:disease_codes", []),
            "spatial_coverage": props.get("health:spatial_coverage", []),
            "access_level": props.get("health:access_level"),
            "temporal_resolution": props.get("health:temporal_resolution"),
        })
    return {"results": results}

def evaluate_results(state: CatalogueState) -> CatalogueState:
    """LLM decides whether the results sufficiently answer the question."""
    return state

def should_refine(state: CatalogueState) -> str:
    """Route to 'refine' if results are empty and we haven't retried too much."""
    if not state["results"] and state.get("refinement_count", 0) < 2:
        return "refine"
    return "respond"

def refine_query(state: CatalogueState) -> CatalogueState:
    """Broaden the filters — drop the most restrictive constraint."""
    from langchain_anthropic import ChatAnthropic
    import json

    llm = ChatAnthropic(model="claude-sonnet-5")
    refine_prompt = (
        "The STAC catalogue search returned no results with these filters:\n"
        f"{json.dumps(state['filters'], indent=2)}\n\n"
        f"Original question: {state['question']}\n\n"
        "Relax the filters to broaden the search. Remove or loosen the "
        "most restrictive constraint while keeping the query relevant. "
        "Return the revised JSON filters."
    )
    response = llm.invoke(refine_prompt)
    filters = json.loads(response.content)
    return {
        "filters": filters,
        "refinement_count": state.get("refinement_count", 0) + 1,
    }

def respond(state: CatalogueState) -> CatalogueState:
    """Generate a final grounded answer from the retrieved items."""
    from langchain_anthropic import ChatAnthropic
    import json

    llm = ChatAnthropic(model="claude-sonnet-5")
    context = json.dumps(state["results"], indent=2) if state["results"] else "No datasets found."
    response = llm.invoke(
        "You are an epidemic-intelligence catalogue assistant. "
        "Answer the question based on these STAC Health catalogue results.\n\n"
        f"Results:\n{context}\n\n"
        f"Question: {state['question']}"
    )
    return {"answer": response.content}

# Build the graph
graph = StateGraph(CatalogueState)
graph.add_node("plan_query", plan_query)
graph.add_node("search_catalogue", search_catalogue)
graph.add_node("evaluate_results", evaluate_results)
graph.add_node("refine_query", refine_query)
graph.add_node("respond", respond)

graph.set_entry_point("plan_query")
graph.add_edge("plan_query", "search_catalogue")
graph.add_edge("search_catalogue", "evaluate_results")
graph.add_conditional_edges("evaluate_results", should_refine, {
    "refine": "refine_query",
    "respond": "respond",
})
graph.add_edge("refine_query", "search_catalogue")
graph.add_edge("respond", END)

app = graph.compile()
```

**Run the agent:**

```python
result = app.invoke({"question": "What tick vector data do we have for Central Europe?"})
print(result["answer"])

result = app.invoke({
    "question": "Find open-access daily temperature covariates covering France and Germany"
})
print(result["answer"])
```

**When to use LangGraph over the simpler LangChain agent (section 3):**

| Concern | LangChain AgentExecutor | LangGraph |
| --- | --- | --- |
| Simple single-tool queries | Sufficient | Overkill |
| Multi-step reasoning with retries | Limited control | Explicit conditional edges |
| Custom evaluation / refinement loops | Hard to customise | Built-in cycles |
| Streaming intermediate steps | Basic | First-class support |
| Human-in-the-loop approval | Requires workarounds | Native interrupt/resume |
| Checkpointing and recovery | Not built-in | Persistent state via checkpointers |

For most catalogue search tasks, the LangChain agent in section 3 is
sufficient. Use LangGraph when you need query refinement loops,
multi-source aggregation (e.g. searching STAC + an external disease
database, then joining results), or human-in-the-loop approval before
returning results with `controlled_access` or `restricted_identifiable`
data.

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
