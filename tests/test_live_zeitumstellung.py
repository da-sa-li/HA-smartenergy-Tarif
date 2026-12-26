"""Prüft den Wächter zur Zeitumstellung (``test_api_live.py``) – ohne Netzzugang.

Der Live-Test selbst kann nur an einem Tag im Jahr anschlagen. Ob seine beiden
Hilfsfunktionen dann richtig urteilen, soll sich nicht erst an diesem Tag zeigen.

Die Sollwerte folgen aus der Zeitumstellung selbst: In der Nacht auf den
25.10.2026 läuft die Uhr von 02:00 bis 02:59 zweimal, zuerst als Sommerzeit
(``+02:00``), dann als Winterzeit (``+01:00``).
"""

from __future__ import annotations

import copy
from datetime import date

import pytest
from test_api_live import (
    doppelte_stunde_ist_richtig_beschriftet,
    ist_herbstumstellung,
)

UMSTELLUNG = date(2026, 10, 25)
VIERTEL = ("02:00", "02:15", "02:30", "02:45")


def _antwort(*offsets: str) -> dict:
    """Baut eine Antwort mit je einem Durchlauf 02:00–02:45 pro Offset."""
    return {
        "energyPrice": {
            "values": [
                {"dateTimeFrom": f"2026-10-25T{zeit}:00{offset}", "value": 22.152}
                for offset in offsets
                for zeit in VIERTEL
            ]
        }
    }


@pytest.mark.parametrize(
    ("tag", "erwartet"),
    [
        (date(2026, 10, 25), True),  # letzter Oktobersonntag 2026
        (date(2027, 10, 31), True),  # letzter Oktobersonntag 2027
        (date(2026, 10, 24), False),  # Tag davor
        (date(2026, 10, 26), False),  # Tag danach
        (date(2027, 3, 28), False),  # Frühjahrsumstellung: keine doppelte Stunde
    ],
)
def test_herbstumstellung_wird_erkannt(tag: date, erwartet: bool):
    """Nur der letzte Oktobersonntag zählt, nicht die Umstellung im Frühjahr."""
    assert ist_herbstumstellung(tag) is erwartet


@pytest.mark.parametrize("tarif", ["smarttimes", "smartcontrol"])
def test_echte_antwort_von_2026_ist_falsch_beschriftet(
    tarif: str, request: pytest.FixtureRequest
):
    """Die echten Antworten von 2026 tragen beide Male ``+01:00`` (Issue #126)."""
    payload = request.getfixturevalue(f"{tarif}_zeitumstellung_herbst_payload")

    assert doppelte_stunde_ist_richtig_beschriftet(payload, UMSTELLUNG) is False


@pytest.mark.parametrize("tarif", ["smarttimes", "smartcontrol"])
def test_berichtigte_antwort_wird_erkannt(tarif: str, request: pytest.FixtureRequest):
    """Erst Sommerzeit, dann Winterzeit: So wäre der Workaround überflüssig.

    Ausgangspunkt ist die echte Antwort, weil die Tarife ihre Preise verschieden
    ablegen (``energyPrice.values`` bzw. ``data``). Berichtigt wird der erste
    Durchlauf, die Einträge 104–107: 96 am 24.10. und acht von 00:00–01:45.
    """
    payload = copy.deepcopy(request.getfixturevalue(f"{tarif}_zeitumstellung_herbst_payload"))
    if tarif == "smarttimes":
        eintraege, feld = payload["energyPrice"]["values"], "dateTimeFrom"
    else:
        eintraege, feld = payload["data"], "date"
    for eintrag in eintraege[104:108]:
        eintrag[feld] = eintrag[feld].replace("+01:00", "+02:00")

    assert doppelte_stunde_ist_richtig_beschriftet(payload, UMSTELLUNG)


@pytest.mark.parametrize(
    "offsets",
    [
        ("+01:00",),  # nur ein Durchlauf geliefert
        ("+02:00",),
        ("", ""),  # beide ohne Offset, also nicht unterscheidbar
        ("+02:00", "+01:00", "+01:00"),  # ein Durchlauf zu viel
        (),  # der Tag steht gar nicht in der Antwort
    ],
)
def test_unvollstaendige_beschriftung_gilt_nicht_als_richtig(offsets: tuple[str, ...]):
    """Im Zweifel bleibt der Workaround: kein Fehlalarm bei anderen Abweichungen."""
    assert not doppelte_stunde_ist_richtig_beschriftet(_antwort(*offsets), UMSTELLUNG)
