from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pytest

from agentict.monitor import (
    DISCLAIMER,
    VERDICT_INVEST,
    VERDICT_NO_DATA,
    FinancialAnalystAgent,
    WatchlistFormatError,
    monitor_watchlist,
    parse_watchlist,
    render_report,
)


@dataclass
class StubSource:
    name: str
    payload: list[str] | Exception

    def collect(self, ticker: str, exchange: str, run_date: date) -> list[str]:
        if isinstance(self.payload, Exception):
            raise self.payload
        return list(self.payload)


def test_parse_watchlist_hard_fails_on_malformed_headers() -> None:
    with pytest.raises(WatchlistFormatError):
        parse_watchlist("# Stock exchange\nNASDAQ\nAAPL")


def test_deduplicates_within_exchange_and_flags_cross_exchange_duplicate() -> None:
    markdown = """
# Stock exchange
NASDAQ
# Tickers
- AAPL
- aapl

# Stock exchange
NYSE
# Tickers
- AAPL
- KO
"""
    rows = monitor_watchlist(markdown, sources=[StubSource(name="ok", payload=[])])
    assert [(r.exchange, r.ticker, r.verdict) for r in rows] == [
        ("NASDAQ", "AAPL", VERDICT_NO_DATA),
        ("NYSE", "AAPL", VERDICT_NO_DATA),
        ("NYSE", "KO", VERDICT_NO_DATA),
    ]
    assert rows[0].reason == "duplicate across exchanges"
    assert rows[1].reason == "duplicate across exchanges"


def test_partial_source_failure_still_produces_analyst_verdict() -> None:
    markdown = """
# Stock exchange
NASDAQ
# Tickers
- NVDA
"""
    rows = monitor_watchlist(
        markdown,
        run_date=date(2026, 8, 25),
        sources=[
            StubSource(name="fails", payload=RuntimeError("boom")),
            StubSource(
                name="ok",
                payload=[
                    "Government policy supports AI innovation and software growth",
                    "Strong demand drives profit growth for chip software leaders",
                ],
            ),
        ],
    )
    assert len(rows) == 1
    assert rows[0].verdict == VERDICT_INVEST


def test_all_sources_failure_returns_no_data() -> None:
    markdown = """
# Stock exchange
NASDAQ
# Tickers
- NVDA
"""
    rows = monitor_watchlist(
        markdown,
        sources=[StubSource(name="a", payload=RuntimeError("x")), StubSource(name="b", payload=RuntimeError("y"))],
    )
    assert rows[0].verdict == VERDICT_NO_DATA
    assert rows[0].reason == "all configured signal sources failed"


def test_analyst_can_emit_discretionary_no_data_for_conflicting_signals() -> None:
    markdown = """
# Stock exchange
NASDAQ
# Tickers
- ABCD
"""
    rows = monitor_watchlist(
        markdown,
        sources=[
            StubSource(
                name="ok",
                payload=[
                    "Government policy and technology innovation show strong growth",
                    "Lawsuit and weak compliance posture create severe legal risk",
                ],
            )
        ],
        analyst=FinancialAnalystAgent(),
    )
    assert rows[0].verdict == VERDICT_NO_DATA
    assert "conflicting" in rows[0].reason


def test_report_contains_required_disclaimer_and_verdict_column() -> None:
    markdown = """
# Stock exchange
NASDAQ
# Tickers
- XYZ
"""
    rows = monitor_watchlist(markdown, sources=[StubSource(name="ok", payload=[])])
    report = render_report(rows)
    assert "| Verdict |" in report
    assert DISCLAIMER in report

