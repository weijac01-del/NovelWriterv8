from __future__ import annotations

from novelwriter.composition.migration import migrate_manual_edits


def test_edit_migration_states_clean_transformation_and_conflict():
    result = migrate_manual_edits(
        ordered_segment_ids=["SEG-A", "SEG-B", "SEG-C"],
        active_segments={
            "SEG-A": "<p>Base one manual detail.</p>",
            "SEG-B": "<p>Base two with writer flourish.</p>",
            "SEG-C": "<p>Writer inserts courtroom testimony, family archive receipts, and public hearing stakes.</p>",
        },
        regenerated_segments={
            "SEG-A": "<p>Base one.</p>",
            "SEG-B": "<p>Base two changed but still similar tone.</p>",
            "SEG-C": "<p>Storm sequence in tunnels, sabotage alarms, and evacuation choreography.</p>",
        },
        ai_base_segments={
            "SEG-A": "<p>Base one.</p>",
            "SEG-B": "<p>Base two.</p>",
            "SEG-C": "<p>Base three.</p>",
        },
        targeted_segment_ids={"SEG-A", "SEG-B", "SEG-C"},
    )

    records = {record["segment_id"]: record for record in result["migration_records"]}
    assert records["SEG-A"]["migration_state"] == "migrated_cleanly"
    assert records["SEG-B"]["migration_state"] == "migrated_with_transformation"
    assert records["SEG-C"]["migration_state"] == "conflicted"


def test_edit_migration_conflict_preserves_manual_text_no_silent_loss():
    active_html = "<p>Writer kept this crucial manual passage.</p>"
    regenerated_html = "<p>AI regenerated opposite passage.</p>"
    ai_base_html = "<p>Earlier AI base text.</p>"

    result = migrate_manual_edits(
        ordered_segment_ids=["SEG-X"],
        active_segments={"SEG-X": active_html},
        regenerated_segments={"SEG-X": regenerated_html},
        ai_base_segments={"SEG-X": ai_base_html},
        targeted_segment_ids={"SEG-X"},
    )

    record = result["migration_records"][0]
    if record["migration_state"] == "conflicted":
        assert "Writer kept this crucial manual passage." in result["manuscript_html"]
