"""Convert a GeoAI4EI-style dataset inventory into STAC Items that use the Health extension.

The input is the inventory exported as tab-separated (or comma-separated) text with the 20 columns of the
GeoAI4EI curated inventory ("Data set type", "Data set title", ... "Data format"). Every row is either
converted to an Item or skipped with a reason; ambiguous mappings are recorded as flags. The Items are written
to the output folder and a summary to <output>-report.json beside it, so the Items can be validated with the
repository's validator:

    python3 scripts/inventory_to_stac.py inventory.tsv /path/outside/repo/items
    npx stac-node-validator /path/outside/repo/items \
        --schemaMap https://stac-extensions.github.io/health/v0.2.0/schema.json=./json-schema/schema.json

The mapping rules are keyword heuristics for testing the specification against a real inventory. They are not
part of the specification and their output needs review before publication.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

HEALTH = "https://stac-extensions.github.io/health/v0.2.0/schema.json"
SCI = "https://stac-extensions.github.io/scientific/v1.0.0/schema.json"
PROJ = "https://stac-extensions.github.io/projection/v2.0.0/schema.json"

NS = {"", "n/s", "n/a", "na", "none", "-"}

COLUMNS = [
    "Data set type", "Data set title", "Data set keywords", "Relevant disease / epidemiological case",
    "Data producer", "Year first release", "Data source URL", "Data set DOI", "Publication title",
    "Publication DOI", "Data extent (global, pan-EU, national)", "Temporal coverage", "Temporal frequency",
    "Spatial resolution (pixel size in m) or cartographic scale", "Data set maintenance policy", "Data license",
    "Available as cloud-optimized data (yes, no, requires conversion)", "API / STAC URL",
    "Access / annotation status", "Data format",
]

# Disease labels in the inventory -> ICD-10 codes. Order matters: specific labels before generic ones.
DISEASES = [
    (r"\bWNV\b|west nile", "ICD10:A92.3"),
    (r"\bdengue\b|\bDENV\b", "ICD10:A97"),
    (r"\bTBEV?\b|tick-borne encephalitis", "ICD10:A84.1"),
    (r"\bCCHFV?\b|crimean", "ICD10:A98.0"),
    (r"\bRVF\b|rift valley", "ICD10:A92.4"),
    (r"\bebola\b", "ICD10:A98.4"),
    (r"\bHPAI\b|avian influenza|\bH5N1\b|\bH7N9\b", "ICD10:J09"),
    (r"\binfluenza\b", "ICD10:J11"),
    (r"\bSARS-CoV\b|covid", "ICD10:U07.1"),
    (r"\bMPOX\b|monkeypox", "ICD10:B04"),
    (r"\bmalaria\b", "ICD10:B50-B54"),
    (r"\blyme\b", "ICD10:A69.2"),
    (r"\bleptospirosis\b", "ICD10:A27"),
    (r"\blassa\b", "ICD10:A96.2"),
    (r"\bmeasles\b", "ICD10:B05"),
    (r"\bchikungunya\b|\bCHIKV\b", "ICD10:A92.0"),
    (r"\bzika\b|\bZIKV\b", "ICD10:A92.5"),
    (r"yellow fever|\bYFV\b", "ICD10:A95"),
    (r"\bTB\b|tuberculosis", "ICD10:A15-A19"),
    (r"\bdiphtheria\b", "ICD10:A36"),
    (r"\bhanta", "ICD10:A98.5"),
    (r"leishmaniasis", "ICD10:B55"),
]

LICENSES = {
    "cc-by-4.0": "CC-BY-4.0", "cc0-1.0": "CC0-1.0", "cc-by-sa-4.0": "CC-BY-SA-4.0",
    "cc-by-nc-4.0": "CC-BY-NC-4.0", "cc-by-nc-nd-4.0": "CC-BY-NC-ND-4.0", "mit": "MIT",
    "gpl-3.0": "GPL-3.0-only", "pddl-1.0": "PDDL-1.0", "cdla-permissive-1.0": "CDLA-Permissive-1.0",
    "cc-by-nc-sa-3.0-igo": "CC-BY-NC-SA-3.0-IGO", "etalab-2.0": "etalab-2.0",
}

FREQUENCIES = {
    "annual": "annual", "annually": "annual", "monthly": "monthly", "daily": "daily", "weekly": "weekly",
    "dekadal": "dekadal", "quarterly": "quarterly",
    "5-year": "other", "biweekly": "other", "bimonthly": "other", "seasonal": "other",
    "per survey wave": "event", "continuously updated": "event", "sub-hourly": "event",
}

BBOX = {"global": [-180.0, -90.0, 180.0, 90.0], "pan-eu": [-31.3, 27.6, 34.6, 71.2]}

OUT_OF_SCOPE = re.compile(
    r"phylogen|genomic|transcriptom|single-cell|in silico|in vitro|maldi|protocadherin|structural basis|"
    r"compound screen|receptor binding|differentially expressed|quantum classifier|remdesivir|"
    r"interleukin|immunity|vaccine construct|clinical trial|treatment of ebola|willingness to pay|"
    r"perception|interview|lived experience|coding framework|tutorial|meta-analysis|systematic review|"
    r"scoping review|mental health|earthquake|hurricane|wildfires?\b|hyperspectral|benchmark|"
    r"egg price|fake news|rumou?r|misinformation|opioid|caries|athletes|juvenile|code and|source code",
    re.I,
)
PORTAL = re.compile(r"^(WHO Global Health Observatory|WHO Disease Outbreak News|ProMED|ECDC Surveillance Atlas of"
                    r"|ECDC public data|GBIF occurrence records|IHME Global Health Data Exchange|"
                    r"LTER / EDI|Eurostat health statistics \(hlth)", re.I)

VECTOR = re.compile(r"aedes|culex|mosquito|\btick|ixodes|hyalomma|dermacentor|sandfly|phlebotom|\bvectors?\b(?!-borne)", re.I)
HOST = re.compile(r"bird|laridae|gull|seabird|albatross|rodent|vole|small mammal|livestock|cattle|sheep|goat|"
                  r"buffalo|horse|wild boar|vulpes|fox|seal|porpoise|lepus|hare|mammal|reservoir|deer|poultry|"
                  r"\bhost", re.I)
OUTCOME = re.compile(r"\bcases?\b|death|mortality|discharge|incidence|notification|notifiable|outbreak|"
                     r"surveillance|line list|serolog|seroprevalence|prevalence|burden|hospitali[sz]ation|"
                     r"infection|occurrence|counts of|epidemic|treatment (?:unit|centre|center)|disease events", re.I)
MODEL = re.compile(r"model|suitabilit|projection|projected|forecast|outlook|scenario|predict|simulated|"
                   r"estimat|to be produced", re.I)


def text(row: dict, col: str) -> str:
    value = (row.get(col) or "").strip()
    return "" if value.lower() in NS else value


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:80] or "item"


def classify(row: dict, flags: list[str]) -> tuple[str, str | None]:
    """Return (health:data_type, health:measure)."""
    kind = text(row, "Data set type").lower()
    title = text(row, "Data set title").replace("_", " ")
    words = " ".join([title, text(row, "Data set keywords"), text(row, "Relevant disease / epidemiological case")])
    status = text(row, "Access / annotation status").lower()
    # Organism words are matched on title, keywords and publication title only: the disease column says what
    # the data are relevant to ("mosquito breeding conditions"), not what they contain.
    about = " ".join([title, text(row, "Data set keywords"), text(row, "Publication title")])

    if "social media" in kind:
        return "digital_signal", None
    if re.search(r"wastewater|abwasser", words, re.I):
        return "environmental_sample", "count"
    if "to be produced" in status and (VECTOR.search(words) or HOST.search(words)):
        return "model_output", "suitability"
    if re.search(r"suitabilit|distribution model|aoh", words, re.I) and (VECTOR.search(about) or HOST.search(about)):
        return "model_output", "suitability"
    if re.search(r"competence", words, re.I):
        return "host", "other"
    # Infection or exposure measured in animals or people is an outcome, checked before host and vector.
    if re.search(r"\bsero|disease events|outbreak", title, re.I) and not VECTOR.search(about):
        return ("outcome", "event") if re.search(r"events|outbreak", title, re.I) else ("outcome", "prevalence")
    if VECTOR.search(about) and kind != "census-stats data":
        measure = "abundance" if re.search(r"abundance|density|infestation", words, re.I) else "presence_only"
        if re.search(r"pathogen|virus|infection|detection|RNA", words, re.I):
            measure = "prevalence"
        return "vector", measure
    if (kind in {"epidemiological data set", "human health data"} and OUTCOME.search(words)) \
            or (re.search(r"\bhuman\b", title, re.I) and OUTCOME.search(title)):
        if MODEL.search(title):
            return "model_output", "other"
        if re.search(r"line list|patient-level|individual case|treatment (?:unit|centre|center)", words, re.I):
            return "outcome", "line_list"
        if re.search(r"outbreak|event", words, re.I):
            return "outcome", "event"
        if re.search(r"seroprevalence|prevalence|serolog|serosurvey", words, re.I):
            return "outcome", "prevalence"
        if re.search(r"occurrence", title, re.I):
            return "outcome", "presence_only"
        if re.search(r"rate|per 100|per hundred|incidence|standardi[sz]ed|ratio", words, re.I):
            return "outcome", "rate"
        return "outcome", "count"
    if HOST.search(about) and not re.search(r"pasture|crop|tillage|land cover", words, re.I):
        if MODEL.search(words):
            return "model_output", "suitability"
        measure = "abundance" if re.search(r"density|headcount|abundance|count|gridded", words, re.I) \
            else "presence_only"
        return "host", measure
    if MODEL.search(title) and kind != "census-stats data":
        flags.append("modelled values classed as covariate; check whether model_output is meant")
    return "covariate", None


def diseases(row: dict) -> list[str]:
    label = text(row, "Relevant disease / epidemiological case")
    if not label or re.match(r"^(all|general epidemiology|multiple)", label, re.I):
        return []
    codes = [code for pattern, code in DISEASES if re.search(pattern, label, re.I)]
    if "ICD10:J09" in codes and "ICD10:J11" in codes:
        codes.remove("ICD10:J11")
    return list(dict.fromkeys(codes))


def spatial(row: dict, props: dict, flags: list[str]) -> None:
    res = text(row, "Spatial resolution (pixel size in m) or cartographic scale")
    low = res.lower()
    if not res:
        return
    if m := re.search(r"nuts\s*-?\s*([0-3])", low):
        props["health:spatial_unit"] = f"NUTS:{m.group(1)}"
    elif re.search(r"point|site|plot|patient|gps cluster|individual", low):
        props["health:spatial_unit"] = "site"
    elif re.search(r"\bcountry\b", low):
        props["health:spatial_unit"] = "country"
    elif m := re.search(r"admin(?:istrative)?\s*(?:level\s*)?(\d)", low):
        props["health:spatial_unit"] = f"admin:{m.group(1)}"
    elif m := re.search(r"\b(county|state|municipality|district|city|region)\b", low):
        props["health:spatial_unit"] = f"admin:{m.group(1)}"
    elif m := re.search(r"([\d.]+)\s*(km|m)\b", low):
        value = float(m.group(1)) * (1000 if m.group(2) == "km" else 1)
        props["gsd"] = value
    else:
        flags.append(f"spatial resolution not mapped: {res!r}")


def temporal(row: dict, props: dict, flags: list[str]) -> None:
    freq = text(row, "Temporal frequency").lower()
    if not freq:
        return
    if freq == "static":
        return  # time-invariant: field omitted by rule
    if freq in FREQUENCIES:
        value = FREQUENCIES[freq]
        props["health:temporal_resolution"] = value
        if value == "other":
            flags.append(f"temporal_resolution other ({freq})")
        if value == "weekly":
            us = re.search(r"\bUS\b|USA|United States|CDC|Tycho", " ".join(row.values()))
            props["health:week_system"] = "mmwr" if us else "iso_8601"
            flags.append(f"week_system assumed {props['health:week_system']}")
        return
    if freq == "multi-decadal":
        props["health:temporal_resolution"] = "multi_year"
        flags.append("multi-decadal series mapped to multi_year; check cadence")
        return
    flags.append(f"several cadences ({freq}); set temporal_resolution per asset")


def when(row: dict, props: dict, flags: list[str], today: str) -> None:
    cov = text(row, "Temporal coverage")
    years = re.findall(r"\b(1[6-9]\d\d|20\d\d)\b", cov)
    open_end = re.search(r"present|current|operational", cov, re.I)
    if len(years) >= 2:
        props["start_datetime"] = f"{years[0]}-01-01T00:00:00Z"
        props["end_datetime"] = f"{years[-1]}-12-31T23:59:59Z"
        props["datetime"] = None
    elif len(years) == 1 and open_end:
        props["start_datetime"] = f"{years[0]}-01-01T00:00:00Z"
        props["end_datetime"] = f"{today}T00:00:00Z"
        props["datetime"] = None
        flags.append("open-ended coverage closed at conversion date")
    elif len(years) == 1:
        props["start_datetime"] = f"{years[0]}-01-01T00:00:00Z"
        props["end_datetime"] = f"{years[0]}-12-31T23:59:59Z"
        props["datetime"] = None
    else:
        release = re.findall(r"\b(19\d\d|20\d\d)\b", text(row, "Year first release"))
        props["datetime"] = f"{release[0] if release else today[:4]}-01-01T00:00:00Z"
        flags.append("no temporal coverage; datetime set from release year" if release
                     else "no temporal coverage or release year; datetime set to conversion year")


def personal(data_type: str, measure: str | None, row: dict) -> str | None:
    words = " ".join(row.values()).lower()
    if data_type == "digital_signal":
        return "identifiable" if re.search(r"tweet|twitter|reddit|facebook|youtube", words) else "none"
    if data_type in {"outcome", "environmental_sample"}:
        if "pseudo" in words or measure == "line_list":
            return "pseudonymised"
        return "aggregated"
    return None


def disaggregation(row: dict) -> list[str]:
    words = " ".join([text(row, "Data set title"), text(row, "Data set keywords")]).lower()
    out = []
    if re.search(r"\bsex\b|sex-disaggregated|females|males|by sex", words):
        out.append("sex")
    if re.search(r"\bage\b|age group|by age|infant|under 5|65 and over", words):
        out.append("age")
    return out


def convert(row: dict, today: str) -> tuple[dict | None, str | None, list[str]]:
    flags: list[str] = []
    title = text(row, "Data set title")
    status = text(row, "Access / annotation status").lower()
    href = text(row, "API / STAC URL") or text(row, "Data source URL")
    if not title:
        return None, "no title", flags
    if "to be produced" in status or not href or href.lower().startswith("n/a"):
        return None, "no data yet (to be produced or no URL)", flags
    if PORTAL.search(title):
        return None, "portal or catalogue: link it from a Collection", flags
    if OUT_OF_SCOPE.search(" ".join([title, text(row, "Data set keywords")])):
        return None, "out of scope (not geospatial health data)", flags

    data_type, measure = classify(row, flags)
    props: dict = {"title": title}
    keywords = [k.strip() for k in re.split(r"[;,]", text(row, "Data set keywords"))
                if k.strip() and not k.strip().startswith("{")]
    if keywords:
        props["keywords"] = list(dict.fromkeys(keywords))[:20]
    when(row, props, flags, today)

    lic = re.sub(r"\s*\(.*\)$", "", text(row, "Data license").lower())
    props["license"] = LICENSES.get(lic, "other")
    if props["license"] == "other":
        flags.append(f"licence {lic or 'not stated'} has no SPDX identifier")
    if producer := text(row, "Data producer"):
        props["providers"] = [{"name": producer[:200], "roles": ["producer"]}]

    props["health:data_type"] = data_type
    if measure:
        props["health:measure"] = measure
    if codes := diseases(row):
        props["health:disease_codes"] = codes
    if dis := disaggregation(row):
        props["health:disaggregation"] = dis
    spatial(row, props, flags)
    temporal(row, props, flags)
    if pd := personal(data_type, measure, row):
        props["health:personal_data"] = pd

    extensions = [HEALTH]
    doi = text(row, "Data set DOI")
    if doi and re.match(r"^10\.\S+/\S+$", doi):
        props["sci:doi"] = doi
    pub_doi = text(row, "Publication DOI")
    if pub_doi and re.match(r"^10\.\S+/\S+$", pub_doi) and pub_doi != doi:
        props["sci:publications"] = [{"doi": pub_doi, "citation": text(row, "Publication title") or pub_doi}]
    if "sci:doi" in props or "sci:publications" in props:
        extensions.append(SCI)

    extent = text(row, "Data extent (global, pan-EU, national)").lower()
    bbox = BBOX["global"] if extent.startswith("global") else BBOX["pan-eu"] if extent.startswith("pan-eu") else None
    if bbox and "(" in extent:
        flags.append(f"qualified extent ({extent}); bbox approximated")
    if bbox is None:
        flags.append(f"extent {extent or 'not stated'} needs geocoding; geometry left null")
    geometry = None if bbox is None else {
        "type": "Polygon",
        "coordinates": [[[bbox[0], bbox[1]], [bbox[2], bbox[1]], [bbox[2], bbox[3]], [bbox[0], bbox[3]],
                         [bbox[0], bbox[1]]]],
    }

    asset: dict = {"href": href, "roles": ["data"]}
    if text(row, "Available as cloud-optimized data (yes, no, requires conversion)").lower() == "yes" \
            and text(row, "Data format").lower() == "raster":
        asset["type"] = "image/tiff; application=geotiff; profile=cloud-optimized"
    links = []
    if source := text(row, "Data source URL"):
        if source.startswith("http"):
            links.append({"rel": "about", "href": source, "type": "text/html"})
            if props["license"] == "other":
                links.append({"rel": "license", "href": source, "title": f"Licence: {lic or 'see source'}"})
    if "registration" in status:
        flags.append("registration required: describe with the authentication extension")

    item = {
        "stac_version": "1.1.0",
        "stac_extensions": extensions,
        "type": "Feature",
        "id": slug(doi or title),
        "geometry": geometry,
        "properties": props,
        "links": links,
        "assets": {"data": asset},
    }
    if bbox:
        item["bbox"] = bbox
    return item, None, flags


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    src, out = Path(argv[1]), Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    raw = src.read_text(encoding="utf-8-sig")
    delimiter = "\t" if raw.split("\n", 1)[0].count("\t") >= 5 else ","
    rows = list(csv.DictReader(raw.splitlines(), delimiter=delimiter))
    missing = [c for c in COLUMNS if rows and c not in rows[0]]
    if missing:
        print(f"Missing columns: {missing}", file=sys.stderr)
        return 1

    today = dt.date.today().isoformat()
    report: dict = {"rows": len(rows), "items": 0, "skipped": Counter(), "data_type": Counter(),
                    "flags": Counter(), "type_vs_inventory": Counter(), "rows_detail": []}
    seen: Counter = Counter()
    for n, row in enumerate(rows, start=2):
        item, reason, flags = convert(row, today)
        detail = {"line": n, "title": text(row, "Data set title")[:100]}
        if item is None:
            report["skipped"][reason] += 1
            detail["skipped"] = reason
        else:
            seen[item["id"]] += 1
            if seen[item["id"]] > 1:
                item["id"] = f"{item['id']}-{seen[item['id']]}"
                flags.append("duplicate DOI or title in inventory")
            (out / f"{item['id']}.json").write_text(json.dumps(item, indent=2, ensure_ascii=False) + "\n")
            report["items"] += 1
            data_type = item["properties"]["health:data_type"]
            report["data_type"][data_type] += 1
            report["type_vs_inventory"][f"{text(row, 'Data set type')} -> {data_type}"] += 1
            detail.update(id=item["id"], data_type=data_type, flags=flags)
        for flag in flags:
            report["flags"][re.sub(r"\(.*\)|'.*'|\b\d+\b", "…", flag)] += 1
        report["rows_detail"].append(detail)

    (out.parent / f"{out.name}-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"{report['rows']} rows -> {report['items']} items")
    for key in ("skipped", "data_type", "type_vs_inventory", "flags"):
        print(f"\n{key}:")
        for name, count in report[key].most_common():
            print(f"  {count:4d}  {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
