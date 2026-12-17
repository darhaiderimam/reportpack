from __future__ import annotations

from app.csv.header_mapper import HeaderMapper


def test_maps_meta_style_headers() -> None:
    mapper = HeaderMapper()
    mapping = mapper.map(
        [
            "Campaign name",
            "Amount spent (USD)",
            "Impressions",
            "Link clicks",
            "Purchases",
            "Purchase value",
        ]
    )

    assert mapping[HeaderMapper.FIELD_CAMPAIGN] == 0
    assert mapping[HeaderMapper.FIELD_SPEND] == 1
    assert mapping[HeaderMapper.FIELD_IMPRESSIONS] == 2
    assert mapping[HeaderMapper.FIELD_CLICKS] == 3
    assert mapping[HeaderMapper.FIELD_CONVERSIONS] == 4
    assert mapping[HeaderMapper.FIELD_REVENUE] == 5
    assert mapper.missing_required(mapping) == []


def test_maps_google_style_headers() -> None:
    mapper = HeaderMapper()
    mapping = mapper.map(
        [
            "Campaign",
            "Cost",
            "Impr.",
            "Clicks",
            "Conversions",
            "Conv. value",
        ]
    )

    assert mapping[HeaderMapper.FIELD_CAMPAIGN] == 0
    assert mapping[HeaderMapper.FIELD_SPEND] == 1
    assert mapping[HeaderMapper.FIELD_IMPRESSIONS] == 2
    assert mapping[HeaderMapper.FIELD_CLICKS] == 3
    assert mapping[HeaderMapper.FIELD_CONVERSIONS] == 4
    assert mapping[HeaderMapper.FIELD_REVENUE] == 5


def test_reports_missing_required() -> None:
    mapper = HeaderMapper()
    mapping = mapper.map(["Campaign", "Impressions"])
    missing = mapper.missing_required(mapping)
    assert HeaderMapper.FIELD_SPEND in missing
    assert HeaderMapper.FIELD_CLICKS in missing
