"""PySTAC usage for the STAC Health Extension.

health: fields are plain entries in item.properties, so PySTAC needs no plugin.

Requirements:
    pip install pystac jsonschema
"""

import json
from pathlib import Path

import jsonschema
import pystac

EXAMPLES_DIR = Path(__file__).parent
SCHEMA = json.loads((EXAMPLES_DIR.parent / "json-schema" / "schema.json").read_text())
HEALTH_EXT = "https://stac-extensions.github.io/health/v0.2.0/schema.json"


def health_fields(item: pystac.Item) -> dict:
    return {k: v for k, v in item.properties.items() if k.startswith("health:")}


def filter_items(items, data_type=None, disease_code=None, taxon=None):
    """Filter Items by data type, prefixed disease code (e.g. ICD10:A92.3) or taxon CURIE."""
    out = []
    for it in items:
        p = it.properties
        if data_type and p.get("health:data_type") != data_type:
            continue
        if disease_code and disease_code not in p.get("health:disease_codes", []):
            continue
        if taxon:
            taxa = (p.get("health:pathogen_taxa", []) + p.get("health:vector_taxa", [])
                    + p.get("health:host_taxa", []))
            if taxon not in taxa:
                continue
        out.append(it)
    return out


if __name__ == "__main__":
    items = [pystac.Item.from_file(str(f)) for f in sorted(EXAMPLES_DIR.glob("item-*.json"))]

    print("=== Items by data_type ===")
    for it in items:
        print(f"  [{it.properties['health:data_type']:20s}] {it.id}")

    print("\n=== West Nile virus (ICD10:A92.3) ===")
    for it in filter_items(items, disease_code="ICD10:A92.3"):
        print(f"  {it.id}")

    print("\n=== Culex pipiens (GBIF:1652991) ===")
    for it in filter_items(items, taxon="GBIF:1652991"):
        print(f"  {it.id}")

    # Create a weekly outcome Item; weekly series must declare a week system.
    new_item = pystac.Item(
        id="wnv-cases-nuts3-weekly-2024",
        geometry={"type": "Polygon",
                  "coordinates": [[[-25, 34], [45, 34], [45, 72], [-25, 72], [-25, 34]]]},
        bbox=[-25, 34, 45, 72],
        datetime=None,
        properties={
            "start_datetime": "2024-01-01T00:00:00Z",
            "end_datetime": "2024-12-31T23:59:59Z",
            "health:data_type": "outcome",
            "health:measure": "count",
            "health:disease_codes": ["ICD10:A92.3"],
            "health:case_status": ["probable", "confirmed"],
            "health:spatial_unit": "NUTS-2021:3",
            "health:temporal_resolution": "weekly",
            "health:week_system": "iso_8601",
            "health:personal_data": "aggregated",
        },
        stac_extensions=[HEALTH_EXT],
    )
    jsonschema.validate(new_item.to_dict(), SCHEMA)
    print("\n=== Created Item (valid against local Health schema) ===")
    print(json.dumps(health_fields(new_item), indent=2))
