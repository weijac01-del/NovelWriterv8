#!/usr/bin/env python3
"""
Bulk extractor for LitBank entity-layer BRAT annotations.

What it does
------------
1. Reads the 100-work LitBank entity manifest JSON.
2. Downloads each `raw_url`.
3. Parses BRAT text-bound entity annotations (T-lines).
4. Normalizes rows into canonical EntityMention-style records.
5. Writes:
   - combined JSON
   - JSONL
   - CSV
   - per-work summaries
   - extraction report

Usage
-----
python litbank_bulk_entity_extractor.py \
  --manifest litbank_entities_manifest_100works.json \
  --outdir litbank_entity_extraction_output

Notes
-----
- Requires internet access.
- Intended for the LitBank entity layer only.
- Skips non-text-bound BRAT lines automatically.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

try:
    import requests
except ImportError:
    print("This script requires the 'requests' package. Install with: pip install requests", file=sys.stderr)
    raise


BRAT_TEXTBOUND_RE = re.compile(r'^(T\d+)\t([A-Z_]+) (\d+) (\d+)\t(.*)$')


@dataclass
class EntityMention:
    source_name: str
    repository: str
    layer: str
    work_id: str
    work_title: str
    author: str
    year: str
    source_filename: str
    source_url: str
    annotation_id: str
    mention_type: str
    start_offset: int
    end_offset: int
    text: str
    provenance_status: str


def read_manifest(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def fetch_text(url: str, timeout: int = 30) -> str:
    headers = {
        "User-Agent": "litbank-bulk-entity-extractor/1.0"
    }
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.text


def parse_brat_entities(
    content: str,
    source_name: str,
    repository: str,
    layer: str,
    work_id: str,
    work_title: str,
    author: str,
    year: str,
    source_filename: str,
    source_url: str,
    provenance_status: str,
) -> List[EntityMention]:
    records: List[EntityMention] = []
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m = BRAT_TEXTBOUND_RE.match(line)
        if not m:
            continue
        ann_id, label, start, end, surface = m.groups()
        records.append(
            EntityMention(
                source_name=source_name,
                repository=repository,
                layer=layer,
                work_id=work_id,
                work_title=work_title,
                author=author,
                year=year,
                source_filename=source_filename,
                source_url=source_url,
                annotation_id=ann_id,
                mention_type=label,
                start_offset=int(start),
                end_offset=int(end),
                text=surface,
                provenance_status=provenance_status,
            )
        )
    return records


def write_json(path: Path, obj: Any) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def write_jsonl(path: Path, rows: Iterable[Dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    if not rows:
        with path.open("w", encoding="utf-8", newline="") as f:
            pass
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def summarize(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    by_type = Counter(r["mention_type"] for r in records)
    by_work = Counter(r["work_id"] for r in records)
    by_title = Counter(r["work_title"] for r in records)
    return {
        "record_count": len(records),
        "mention_type_distribution": dict(by_type),
        "work_count": len(by_work),
        "top_works_by_entity_mentions": [
            {"work_id": work_id, "count": count}
            for work_id, count in by_work.most_common(20)
        ],
        "top_titles_by_entity_mentions": [
            {"work_title": title, "count": count}
            for title, count in by_title.most_common(20)
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, help="Path to litbank_entities_manifest_100works.json")
    parser.add_argument("--outdir", required=True, help="Output directory")
    parser.add_argument("--sleep-seconds", type=float, default=0.2, help="Delay between requests")
    parser.add_argument("--max-files", type=int, default=0, help="Optional cap for testing. 0 = no cap")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    manifest = read_manifest(manifest_path)
    rows = manifest["rows"]
    if args.max_files and args.max_files > 0:
        rows = rows[: args.max_files]

    extracted: List[Dict[str, Any]] = []
    failures: List[Dict[str, Any]] = []
    per_work_summary: List[Dict[str, Any]] = []

    for idx, row in enumerate(rows, start=1):
        work_id = row["gutenberg_id"]
        title = row["title"]
        url = row["raw_url"]
        filename = row["filename"]

        try:
            content = fetch_text(url)
            parsed = parse_brat_entities(
                content=content,
                source_name=manifest["source_name"],
                repository=manifest["repository"],
                layer=manifest["layer"],
                work_id=work_id,
                work_title=title,
                author=row["author"],
                year=row["year"],
                source_filename=filename,
                source_url=url,
                provenance_status=row["status"],
            )
            parsed_dicts = [asdict(p) for p in parsed]
            extracted.extend(parsed_dicts)

            type_dist = Counter(p["mention_type"] for p in parsed_dicts)
            per_work_summary.append({
                "work_id": work_id,
                "title": title,
                "author": row["author"],
                "year": row["year"],
                "filename": filename,
                "url": url,
                "source_status": row["status"],
                "entity_record_count": len(parsed_dicts),
                "mention_type_distribution": dict(type_dist),
            })

        except Exception as e:
            failures.append({
                "work_id": work_id,
                "title": title,
                "filename": filename,
                "url": url,
                "error": f"{type(e).__name__}: {e}",
            })

        if args.sleep_seconds:
            time.sleep(args.sleep_seconds)

    combined = {
        "source_name": manifest["source_name"],
        "repository": manifest["repository"],
        "layer": manifest["layer"],
        "normalization_rule": manifest.get("normalization_rule"),
        "known_overrides": manifest.get("known_overrides", []),
        "validated_ids": manifest.get("validated_ids", []),
        "summary": summarize(extracted),
        "failure_count": len(failures),
        "failures": failures,
        "records": extracted,
    }

    write_json(outdir / "litbank_entities_combined.json", combined)
    write_jsonl(outdir / "litbank_entities_combined.jsonl", extracted)
    write_csv(outdir / "litbank_entities_combined.csv", extracted)
    write_json(outdir / "litbank_entities_per_work_summary.json", per_work_summary)
    write_json(outdir / "litbank_entities_failures.json", failures)

    report = {
        "manifest_path": str(manifest_path.resolve()),
        "outdir": str(outdir.resolve()),
        "attempted_files": len(rows),
        "successful_files": len(per_work_summary),
        "failed_files": len(failures),
        "record_count": len(extracted),
        "mention_type_distribution": summarize(extracted)["mention_type_distribution"],
    }
    write_json(outdir / "litbank_entities_extraction_report.json", report)

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
