"""Offline regression for the campus link to the live DCS nominal dashboard."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_nominal_dashboard_points_to_the_live_visualdcs_page():
    expected = "https://gasyoun.github.io/VisualDCS/sanskrit_nominal_dashboard.html"
    title = "DCS nominal dashboard (интерактив)"
    source = json.loads((ROOT / "scripts/campus/campus_data.json").read_text(encoding="utf-8"))
    matches = [item for wing in source["wings"].values() for item in wing["items"]
               if item["title"] == title]
    assert [item["url"] for item in matches] == [expected]
    rendered = (ROOT / "campus/index.html").read_text(encoding="utf-8")
    assert f'<a href="{expected}">{title}</a>' in rendered
