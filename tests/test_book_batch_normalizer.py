from __future__ import annotations

import json
from pathlib import Path

from novelwriter.book_batch_normalizer import run_batch


def test_run_batch_creates_structured_outputs(tmp_path: Path):
    batch_dir = tmp_path / "batch"
    raw_inputs = batch_dir / "raw_inputs"
    raw_inputs.mkdir(parents=True)

    (raw_inputs / "Example%20Book.json").write_text(
        json.dumps(
            {
                "split_plot_index": [0, 1],
                "plots": [
                    {
                        "summary": (
                            "Mara investigates a ruined tower and discovers a hidden archive."
                        ),
                        "prominence": 90,
                        "key_characters": [
                            {"name": "Mara", "description": "Scholar"},
                            {"name": "Jon", "description": "Guide"},
                        ],
                        "chapter": "Chapter 1",
                        "conversation": [
                            {
                                "scenario": (
                                    "Mara and Jon search the silent tower while dust swirls "
                                    "in cold light."
                                ),
                                "topic": "Investigation of the archive",
                                "key_characters": [{"name": "Mara"}, {"name": "Jon"}],
                                "dialogues": [
                                    {
                                        "character": "Mara",
                                        "message": "We should keep looking for the records.",
                                    },
                                    {"character": "Jon", "message": "I hear something below us."},
                                    {
                                        "character": "Environment",
                                        "message": "A stone door groans open.",
                                    },
                                ],
                            }
                        ],
                        "i_chunk": 0,
                        "i_p": 0,
                    }
                ],
                "character_datasets": {
                    "Mara": {
                        "profile": "Scholar",
                        "plots": [],
                        "conversations": [],
                        "utterances": [],
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    (raw_inputs / "test_set.json").write_text(
        json.dumps(
            [
                {
                    "book": "Example Benchmark Book",
                    "scenario": "A council debates whether to reveal the truth to the city.",
                    "topic": "A difficult revelation",
                    "key_characters": [{"name": "Ari"}, {"name": "Sen"}],
                    "major_characters": ["Ari", "Sen"],
                    "dialogues": [
                        {"character": "Ari", "message": "We cannot keep the secret any longer."},
                        {"character": "Sen", "message": "Then we reveal it tonight."},
                    ],
                    "plot": {
                        "summary": "Ari and Sen decide to reveal the city's buried history.",
                        "chapter": "Chapter 8",
                    },
                    "weight": 4.2,
                    "i_p": 8,
                    "i_c": 0,
                }
            ]
        ),
        encoding="utf-8",
    )
    (raw_inputs / "ood_books_for_coser_models.txt").write_text(
        "Book One\nBook Two\n",
        encoding="utf-8",
    )

    result = run_batch(batch_dir)

    assert result["validation_report"]["status"] == "pass"
    assert result["validation_report"]["record_counts"]["raw_book_record"] >= 2
    assert result["validation_report"]["record_counts"]["scene_function_candidate"] >= 2
    assert result["validation_report"]["record_counts"]["story_comprehension_benchmark"] >= 2

    raw_book_records = (
        batch_dir / "outputs" / "raw_normalized" / "raw_book_record.jsonl"
    ).read_text(encoding="utf-8").splitlines()
    first_book_record = json.loads(raw_book_records[0])
    assert first_book_record["allowed_downstream_use"] == "abstraction_only"
    assert first_book_record["record_type"] == "raw_book_record"

    scene_bundle = json.loads(
        (batch_dir / "outputs" / "synthesis" / "scene_lexicon_evidence_bundle.json").read_text(
            encoding="utf-8"
        )
    )
    assert scene_bundle["safe_use_posture"] == "abstraction_only"
    assert "investigation" in scene_bundle["scene_function_counts"]

    batch_manifest = json.loads(
        (batch_dir / "batch_manifest.json").read_text(encoding="utf-8")
    )
    assert (
        batch_manifest["safe_use_posture"]["default_allowed_downstream_use"]
        == "abstraction_only"
    )
    assert any(
        item["record_type"] == "qa_evaluation_fixture_bundle"
        for item in batch_manifest["outputs_created"]
    )
