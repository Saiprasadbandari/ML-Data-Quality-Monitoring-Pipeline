"""Unit tests for the Teams alert payload builder."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "dags"))

from alerts import build_dq_alert

STATS = {
    "total_rows": 11, "invalid_rows": 11,
    "completeness_errors": 4, "validity_errors": 8,
    "consistency_errors": 5, "schema_errors": 0, "type_errors": 42,
}


def test_alert_type_is_message_card():
    card = build_dq_alert("high", STATS, "batch_0001.csv", "http://localhost:8081/index.html")
    assert card["@type"] == "MessageCard"


def test_summary_contains_criticality_and_filename():
    card = build_dq_alert("high", STATS, "batch_0001.csv", "http://localhost:8081/index.html")
    assert "high" in card["summary"]
    assert "batch_0001.csv" in card["summary"]


def test_facts_contain_criticality_uppercased():
    card = build_dq_alert("high", STATS, "batch_0001.csv", "http://localhost:8081/index.html")
    facts = {f["name"]: f["value"] for f in card["sections"][0]["facts"]}
    assert facts["Criticality"] == "HIGH"


def test_facts_contain_file_name():
    card = build_dq_alert("high", STATS, "batch_0001.csv", "http://localhost:8081/index.html")
    facts = {f["name"]: f["value"] for f in card["sections"][0]["facts"]}
    assert facts["File"] == "batch_0001.csv"


def test_facts_contain_all_category_counts():
    card = build_dq_alert("medium", STATS, "f.csv", "http://localhost:8081/index.html")
    facts = {f["name"]: f["value"] for f in card["sections"][0]["facts"]}
    assert facts["Completeness"] == "4"
    assert facts["Validity"] == "8"
    assert facts["Consistency"] == "5"
    assert facts["Schema"] == "0"
    assert facts["Type"] == "42"


def test_facts_contain_row_summary():
    card = build_dq_alert("high", STATS, "f.csv", "u")
    facts = {f["name"]: f["value"] for f in card["sections"][0]["facts"]}
    assert "11/11" in facts["Rows"]


def test_clickable_report_link():
    card = build_dq_alert("medium", STATS, "f.csv", "http://localhost:8081/index.html")
    action = card["potentialAction"][0]
    assert action["@type"] == "OpenUri"
    assert action["targets"][0]["uri"].endswith("/index.html")


def test_theme_colour_varies_by_criticality():
    high = build_dq_alert("high", STATS, "f.csv", "u")["themeColor"]
    medium = build_dq_alert("medium", STATS, "f.csv", "u")["themeColor"]
    low = build_dq_alert("low", STATS, "f.csv", "u")["themeColor"]
    none_ = build_dq_alert("none", STATS, "f.csv", "u")["themeColor"]
    assert len({high, medium, low, none_}) == 4


def test_unknown_criticality_gets_fallback_colour():
    card = build_dq_alert("unknown", STATS, "f.csv", "u")
    assert card["themeColor"] == "808080"
