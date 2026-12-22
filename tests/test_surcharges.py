"""Tests der bundeseinheitlichen Abgaben (datierte Tabellenlogik).

Sollwerte aus der Spezifikation (README/CLAUDE.md):
* Elektrizitätsabgabe: 0,1 ct/kWh netto bis 31.12.2026, ab 01.01.2027 wieder 1,5.
* Erneuerbaren-Förderbeitrag: 0,62 ct/kWh netto im Kalenderjahr 2026, 2027 ausgesetzt.
"""

from __future__ import annotations

from datetime import date

import pytest

from custom_components.smartenergy import surcharges


def test_elektrizitaetsabgabe_gesenkt_bis_ende_2026():
    """Die Elektrizitätsabgabe ist bis Jahresende 2026 auf 0,1 ct/kWh gesenkt."""
    assert surcharges.ELECTRICITY_TAX.rate_on(date(2026, 6, 5)) == 0.1
    # Letzter Tag des gesenkten Satzes (until ist inklusive).
    assert surcharges.ELECTRICITY_TAX.rate_on(date(2026, 12, 31)) == 0.1


def test_elektrizitaetsabgabe_regelsatz_ab_2027():
    """Ab 01.01.2027 greift automatisch wieder der Regelsatz 1,5 ct/kWh."""
    # Satzwechsel greift über die datierte Tabelle, ohne Code-Änderung.
    assert surcharges.ELECTRICITY_TAX.rate_on(date(2027, 1, 1)) == 1.5
    assert surcharges.ELECTRICITY_TAX.rate_on(date(2030, 7, 1)) == 1.5


def test_foerderbeitrag_gilt_im_kalenderjahr_2026():
    """Der Erneuerbaren-Förderbeitrag beträgt 2026 0,62 ct/kWh."""
    assert surcharges.RENEWABLE_SUPPORT.rate_on(date(2026, 1, 1)) == 0.62
    assert surcharges.RENEWABLE_SUPPORT.rate_on(date(2026, 6, 5)) == 0.62
    assert surcharges.RENEWABLE_SUPPORT.rate_on(date(2026, 12, 31)) == 0.62


def test_foerderbeitrag_ist_2027_ausgesetzt():
    """2027 gilt ausdrücklich der Satz 0; die Position bleibt ausgewiesen.

    Der Schlüssel darf nicht verschwinden: Vorlagen greifen auf das Attribut
    ``surcharges_eur_kwh.renewable_support`` zu.
    """
    assert surcharges.RENEWABLE_SUPPORT.rate_on(date(2027, 1, 1)) == 0.0
    assert any(satz.applies_on(date(2027, 1, 1)) for satz in surcharges.RENEWABLE_SUPPORT.rates)
    assert surcharges.surcharge_breakdown(date(2027, 1, 1)) == {
        "electricity_tax": 1.5,
        "renewable_support": 0.0,
    }


def test_foerderbeitrag_ist_davor_null():
    """Vor dem hinterlegten Zeitraum gilt kein Satz -> 0."""
    assert surcharges.RENEWABLE_SUPPORT.rate_on(date(2025, 12, 31)) == 0.0


def test_summe_der_abgaben_2026():
    """Summe der Abgaben 2026: 0,1 + 0,62 = 0,72 ct/kWh netto."""
    assert surcharges.total_surcharge_ct_per_kwh(date(2026, 6, 5)) == pytest.approx(0.72)


def test_summe_der_abgaben_2027():
    """Summe der Abgaben 2027: 1,5 + 0 (Förderbeitrag ausgesetzt) = 1,5 ct/kWh netto."""
    assert surcharges.total_surcharge_ct_per_kwh(date(2027, 1, 1)) == pytest.approx(1.5)


def test_aufschluesselung_mit_beiden_positionen():
    """Die Aufschlüsselung listet beide Positionen mit ihren Netto-Sätzen."""
    assert surcharges.surcharge_breakdown(date(2026, 6, 5)) == {
        "electricity_tax": 0.1,
        "renewable_support": 0.62,
    }
