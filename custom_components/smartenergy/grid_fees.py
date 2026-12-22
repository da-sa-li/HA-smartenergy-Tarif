"""Netzentgelte (Netzebene 7, Viertelstundenmessung) für smartTIMES.

Die per-kWh-Netzentgelte hängen vom **Netzgebiet** ab und – über den
Sommer-Nieder-Arbeitspreis (SNAP) und den Winter-Nieder-Arbeitspreis (WiNAP) –
von der **Uhrzeit/Jahreszeit**:

* Netznutzungsentgelt-Arbeitspreis: normaler ``AP``, reduzierter ``SNAP`` im
  Sommer-Mittagsfenster bzw. ``WiNAP`` in den Winternächten (erstmals ab
  1. Oktober 2027).
* Netzverlustentgelt: konstant je Netzgebiet.

Die Sätze eines Netzgebiets sind als **datierte Satzgruppen** (`GridRates` mit
``since``/``until``) hinterlegt – dieselbe Mechanik wie in ``surcharges.py``. Ein
Wechsel unter dem Jahr (z. B. der Übergang auf das neue Entgeltsystem der
Netzebene 7, der je Netzgebiet zu einem anderen Tag greifen kann) braucht damit
kein Release zum Stichtag: Die neue Gruppe steht in der Tabelle und greift am
``since``-Tag von selbst.

Annahmen (vom Anwendungsfall gedeckt): Haushaltskunden liegen auf Netzebene 7
und haben für den smartTIMES-Tarif ohnehin ein Smart Meter mit aktiver
Viertelstundenmessung (IME) – damit gelten SNAP und WiNAP automatisch. Die
Grundlage ist § 7 Abs. 5 SNE-G-V: Beide gelten nur mit gemessenen
Viertelstundenwerten.

Rechtsgrundlage ist seit 1. Jänner 2027 die Systemnutzungsentgelte-Tarife-
Verordnung (SNE-T-V 2027), die die SNE-V 2018 ablöst; die Systematik gibt die
Grundsatzverordnung (SNE-G-V) vor. Zugrunde gelegt wird je Netzgebiet, was für
einen Haushalt gilt:

* **"nicht gemessene Leistung"** (§ 5 Abs. 1 Z 6 lit. bb SNE-T-V): Arbeitspreis
  plus eine Monatspauschale je Zählpunkt.
* **Leistungsmessung für alle** (§ 5 Abs. 2 SNE-T-V): In Kärnten und Klagenfurt
  ab 1. Juli, in Salzburg ab 1. Oktober 2027 tritt an die Stelle der Pauschale
  ein Leistungspreis je kW auf den höchsten Viertelstundenwert des Monats, mit
  einem eigenen Satz für den Anteil über 10 kW. Der Arbeitspreis sinkt dafür.
  Die übrigen Netzgebiete folgen am 1. Jänner 2028, Kleinwalsertal am 1. Juli
  2028 (§ 6 Abs. 3a SNE-G-V idF BGBl. II Nr. 372/2026); deren Sätze gibt es
  erst mit der Tarifverordnung 2028.

Pauschale und Leistungspreis hängen nicht an der einzelnen kWh und fließen daher
**nicht** in den ct/kWh-Preis ein; sie sind hier nur hinterlegt, damit der
Gesamtpreis-Sensor sie als Attribute ausweisen kann.

Alle Sätze sind **netto** in ct; die USt. wird – wie beim Arbeitspreis und den
Abgaben – erst am Ende auf die Summe angewendet (siehe Coordinator).
Werte: Stand 2026 und 2027 (siehe `const.TARIFF_DATA_YEAR` – bei der jährlichen
Aktualisierung der Sätze auch dort das Jahr anheben, sonst meldet
`repairs.py` ein Repair-Issue).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Final

from homeassistant.util import dt as dt_util

# SNAP-Fenster: 1. April – 30. September, täglich 10:00–16:00 Uhr (lokale Zeit),
# inkl. Wochenende. Maßgeblich ist der Beginn des jeweiligen 15-Minuten-Intervalls.
SNAP_MONTHS: Final = range(4, 10)  # April (4) bis einschließlich September (9)
SNAP_START_HOUR: Final = 10
SNAP_END_HOUR: Final = 16


def is_snap(moment: datetime) -> bool:
    """Ob der Sommer-Nieder-Arbeitspreis zu ``moment`` gilt."""
    local = dt_util.as_local(moment)
    return local.month in SNAP_MONTHS and SNAP_START_HOUR <= local.hour < SNAP_END_HOUR


# WiNAP: 1. Oktober – 31. März, je 23:00 bis 05:00 Uhr des Folgetags (lokale
# Zeit; § 7 Abs. 4 SNE-G-V). Die Nacht zählt zu dem Tag, an dem sie beginnt:
# 01.10.2027 02:00 gehört zur Nacht des 30.09. und liegt außerhalb, 01.04.2028
# 04:45 noch zur Nacht des 31.03. und liegt innerhalb. Erstmals gilt der WiNAP
# in der Nacht ab 01.10.2027 (§ 32 Abs. 4 SNE-G-V, § 17 Abs. 2 SNE-T-V 2027).
# Maßgeblich ist wie beim SNAP der Beginn des jeweiligen 15-Minuten-Intervalls.
#
# Für die allerletzte Nacht widersprechen sich die Verordnungen: Die SNE-T-V 2027
# definiert den WiNAP nur "bis 30. März" (§ 2 Abs. 1 Z 7), die Nacht ab 31.03.
# fiele also heraus. Hier gilt die SNE-G-V als Grundsatzverordnung. Praktisch
# entscheidet das erst die Tarifverordnung 2028 – die SNE-T-V 2027 regelt nur
# Entgelte des Jahres 2027, und in dem liegt kein WiNAP-Märzende.
WINAP_FIRST_NIGHT: Final = date(2027, 10, 1)
WINAP_MONTHS: Final = (10, 11, 12, 1, 2, 3)
WINAP_START_HOUR: Final = 23
WINAP_END_HOUR: Final = 5


def is_winap(moment: datetime) -> bool:
    """Ob der Winter-Nieder-Arbeitspreis zu ``moment`` gilt.

    Über die *lokale* Stunde bestimmt, damit das Fenster an den Umstellungstagen
    der Sommerzeit nach Wanduhr gilt (wie ``is_snap``). Eine Prüfung über den
    Monat des Zeitpunkts allein läge an beiden Rändern um fünf Stunden daneben.
    """
    local = dt_util.as_local(moment)
    if local.hour >= WINAP_START_HOUR:
        night = local.date()
    elif local.hour < WINAP_END_HOUR:
        night = local.date() - timedelta(days=1)
    else:
        return False
    return night >= WINAP_FIRST_NIGHT and night.month in WINAP_MONTHS


@dataclass(frozen=True)
class GridRates:
    """Netzentgelte eines Netzgebiets für einen Zeitraum, netto in ct/kWh.

    ``since``/``until`` sind jeweils inklusive; ``None`` bedeutet „unbegrenzt“.
    """

    usage_ap: float  # Netznutzungsentgelt-Arbeitspreis (Regelzeiten)
    usage_snap: float  # Sommer-Nieder-Arbeitspreis (reduziert)
    loss: float  # Netzverlustentgelt
    # Winter-Nieder-Arbeitspreis. Die SNE-T-V führt ihn 2027 in einer gemeinsamen
    # Spalte mit dem SNAP, hinterlegt wird er trotzdem ausdrücklich: Die SNE-G-V
    # schreibt weder eine Höhe noch diese Gleichheit vor. ``None`` heißt „kein
    # Satz verordnet“ (2026) – dann gilt der normale Arbeitspreis.
    usage_winap: float | None = None
    # Entgelte ohne kWh-Bezug, netto in ct – nur zur Ausweisung, sie gehen nicht
    # in ``total_ct_per_kwh`` ein. Je Gruppe gilt entweder die Pauschale (ct je
    # Monat) oder der Leistungspreis (ct je kW und Monat) mit seinen zwei Stufen:
    # Anteil bis einschließlich 10 kW und Anteil darüber.
    flat_per_month: float | None = None
    capacity_to_10_kw: float | None = None
    capacity_above_10_kw: float | None = None
    since: date | None = None
    until: date | None = None

    def applies_on(self, day: date) -> bool:
        """Ob die Satzgruppe an einem bestimmten Kalendertag gilt."""
        if self.since is not None and day < self.since:
            return False
        return self.until is None or day <= self.until


@dataclass(frozen=True)
class GridZone:
    """Netzentgelte eines Netzgebiets (NE 7, IME) als datierte Satzgruppen.

    ``rates`` ist chronologisch sortiert und überschneidungsfrei; es gilt die
    **erste** passende Gruppe nach dem lokalen Kalendertag des Intervalls.
    """

    key: str
    name: str
    rates: tuple[GridRates, ...]

    def __post_init__(self) -> None:
        """Verlangt mindestens eine Satzgruppe."""
        if not self.rates:
            raise ValueError(f"Netzgebiet {self.key}: keine Satzgruppe hinterlegt")

    def rates_on(self, day: date) -> GridRates:
        """Gültige Satzgruppe am ``day``.

        Anders als bei den Abgaben (``Surcharge.rate_on`` liefert 0) darf eine
        Lücke nie still zu „ohne Netzentgelt“ werden: Greift keine Gruppe, gilt
        die Gruppe mit dem kleinsten Abstand zu den inklusiven Grenzen. Vor der
        ersten gilt diese, nach der letzten jene; in einer inneren Lücke gilt die
        nähere der beiden angrenzenden Gruppen, bei Gleichstand die frühere.
        Dass es im Datenjahr keine Lücken gibt, sichert ein Test.
        """
        for group in self.rates:
            if group.applies_on(day):
                return group
        first = self.rates[0]
        if first.since is not None and day < first.since:
            return first
        for previous, following in zip(self.rates, self.rates[1:], strict=False):
            if (
                previous.until is not None
                and following.since is not None
                and previous.until < day < following.since
            ):
                if day - previous.until <= following.since - day:
                    return previous
                return following
        return self.rates[-1]

    def rates_at(self, moment: datetime) -> GridRates:
        """Satzgruppe zum lokalen Kalendertag von ``moment``."""
        return self.rates_on(dt_util.as_local(moment).date())

    def usage_rate(self, moment: datetime) -> float:
        """Gültiger Netznutzungs-Arbeitspreis (AP, SNAP bzw. WiNAP) zu ``moment``.

        SNAP (Sommer, Mittag) und WiNAP (Winter, Nacht) überschneiden sich nie,
        eine Rangfolge ist deshalb nicht nötig.
        """
        group = self.rates_at(moment)
        if is_snap(moment):
            return group.usage_snap
        if group.usage_winap is not None and is_winap(moment):
            return group.usage_winap
        return group.usage_ap

    def breakdown(self, moment: datetime) -> dict[str, float]:
        """Netto-Sätze (ct/kWh) je Netzentgelt-Position."""
        return {
            "grid_usage": self.usage_rate(moment),
            "grid_loss": self.rates_at(moment).loss,
        }

    def total_ct_per_kwh(self, moment: datetime) -> float:
        """Summe der per-kWh-Netzentgelte (netto, ct/kWh) zu ``moment``."""
        return self.usage_rate(moment) + self.rates_at(moment).loss


# Pauschaler Leistungspreis der Netzebene 7 für nicht gemessene Leistung, netto in
# ct je Monat und Zählpunkt, in allen Netzgebieten gleich. 2026: 54 EUR/Jahr;
# 2027: 690 ct/Monat (82,80 EUR/Jahr) – darin steckt das entfallene Messentgelt.
_FLAT_2026: Final = 450.0
_FLAT_2027: Final = 690.0


def _satz_2026(ap: float, snap: float, loss: float) -> GridRates:
    """Satzgruppe bis 31.12.2026 (SNE-V 2018), noch ohne WiNAP."""
    return GridRates(
        ap, snap, loss, flat_per_month=_FLAT_2026, until=date(2026, 12, 31)
    )


def _satz_2027(
    ap: float, snap_winap: float, loss: float, until: date | None = None
) -> GridRates:
    """Satzgruppe ab 01.01.2027 für nicht gemessene Leistung (§ 5 Abs. 1 Z 6 lit. bb)."""
    return GridRates(
        ap,
        snap_winap,
        loss,
        usage_winap=snap_winap,
        flat_per_month=_FLAT_2027,
        since=date(2027, 1, 1),
        until=until,
    )


def _satz_leistung(
    ap: float,
    snap_winap: float,
    loss: float,
    capacity: tuple[float, float],
    since: date,
) -> GridRates:
    """Satzgruppe mit Leistungspreis je kW statt Pauschale (§ 5 Abs. 2).

    ``capacity``: ct je kW und Monat bis bzw. über 10 kW. Das Netzverlustentgelt
    (§ 11) kennt keinen Wechsel unter dem Jahr und ist dasselbe wie davor.
    """
    return GridRates(
        ap,
        snap_winap,
        loss,
        usage_winap=snap_winap,
        capacity_to_10_kw=capacity[0],
        capacity_above_10_kw=capacity[1],
        since=since,
    )


# Netzentgelte der Netzebene 7 je Netzgebiet, netto in ct/kWh, chronologisch.
# Argumente: Arbeitspreis, SNAP (ab 2027 zugleich WiNAP), Netzverlustentgelt.
# Quelle 2027: SNE-T-V 2027 vom 17.12.2026, § 5 Abs. 1 Z 6 lit. bb, § 5 Abs. 2 und
# § 11 lit. b (Spalte NE 7). Die Zeilen "gemessene Leistung" und "unterbrechbar"
# derselben Tabellen gelten für Haushalte nicht.
GRID_ZONES: Final[dict[str, GridZone]] = {
    "burgenland": GridZone(
        "burgenland",
        "Burgenland",
        (
            _satz_2026(8.46, 6.77, 0.000),
            _satz_2027(8.43, 6.74, 0.000),
        ),
    ),
    "kaernten": GridZone(
        "kaernten",
        "Kärnten",
        (
            _satz_2026(9.67, 7.74, 0.368),
            _satz_2027(10.52, 8.42, 0.667, until=date(2027, 6, 30)),
            _satz_leistung(7.79, 6.23, 0.667, (351, 527), since=date(2027, 7, 1)),
        ),
    ),
    "klagenfurt": GridZone(
        "klagenfurt",
        "Klagenfurt",
        (
            _satz_2026(6.90, 5.52, 0.578),
            _satz_2027(6.26, 5.01, 0.629, until=date(2027, 6, 30)),
            _satz_leistung(5.68, 4.54, 0.629, (250, 375), since=date(2027, 7, 1)),
        ),
    ),
    "niederoesterreich": GridZone(
        "niederoesterreich",
        "Niederösterreich",
        (
            _satz_2026(8.79, 7.03, 0.384),
            _satz_2027(7.52, 6.02, 0.269),
        ),
    ),
    "oberoesterreich": GridZone(
        "oberoesterreich",
        "Oberösterreich",
        (
            _satz_2026(6.29, 5.03, 0.528),
            _satz_2027(6.42, 5.14, 0.559),
        ),
    ),
    "linz": GridZone(
        "linz",
        "Linz",
        (
            _satz_2026(5.57, 4.46, 0.487),
            _satz_2027(5.96, 4.77, 0.306),
        ),
    ),
    "salzburg": GridZone(
        "salzburg",
        "Salzburg",
        (
            _satz_2026(6.59, 5.27, 0.357),
            _satz_2027(6.40, 5.12, 0.494, until=date(2027, 9, 30)),
            _satz_leistung(5.18, 4.14, 0.494, (210, 315), since=date(2027, 10, 1)),
        ),
    ),
    "steiermark": GridZone(
        "steiermark",
        "Steiermark",
        (
            _satz_2026(8.82, 7.06, 0.336),
            _satz_2027(8.29, 6.63, 0.346),
        ),
    ),
    "graz": GridZone(
        "graz",
        "Graz",
        (
            _satz_2026(5.17, 4.14, 0.658),
            _satz_2027(5.36, 4.29, 0.707),
        ),
    ),
    "tirol": GridZone(
        "tirol",
        "Tirol",
        (
            _satz_2026(6.81, 5.45, 0.293),
            _satz_2027(6.66, 5.33, 0.514),
        ),
    ),
    "innsbruck": GridZone(
        "innsbruck",
        "Innsbruck",
        (
            _satz_2026(8.03, 6.42, 0.453),
            _satz_2027(8.31, 6.65, 0.612),
        ),
    ),
    "vorarlberg": GridZone(
        "vorarlberg",
        "Vorarlberg",
        (
            _satz_2026(4.96, 3.97, 0.393),
            _satz_2027(4.21, 3.37, 0.487),
        ),
    ),
    "wien": GridZone(
        "wien",
        "Wien",
        (
            _satz_2026(6.98, 5.58, 0.700),
            _satz_2027(6.58, 5.26, 0.588),
        ),
    ),
    "kleinwalsertal": GridZone(
        "kleinwalsertal",
        "Kleinwalsertal",
        (
            _satz_2026(17.73, 14.18, 0.401),
            _satz_2027(16.67, 13.34, 0.350),
        ),
    ),
}


def get_zone(key: str | None) -> GridZone | None:
    """Liefert das Netzgebiet zum Schlüssel (oder ``None``, falls keins gewählt)."""
    if not key:
        return None
    return GRID_ZONES.get(key)
