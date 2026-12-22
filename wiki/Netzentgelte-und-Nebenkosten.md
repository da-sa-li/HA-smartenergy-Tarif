Der **Gesamtpreis**-Sensor (`…_gesamtpreis`) addiert zum reinen Arbeitspreis alle in Österreich anfallenden variablen Nebenkosten. Diese Seite erklärt, woraus sich der Gesamtpreis zusammensetzt.

> Alle Nebenkosten werden **netto** verrechnet; die **USt. (20 %)** wird einmal am Ende auf die **Summe** angewendet – nicht auf jede Position einzeln.

# Bundeseinheitliche Steuern und Abgaben

| Position | Satz (netto) | Hinweis |
|---|---|---|
| [Elektrizitätsabgabe](https://www.usp.gv.at/themen/steuern-finanzen/weitere-steuern-und-abgaben/verbrauchsteuern_und_energieabgaben/elektrizitaetsabgabe.html) | 1,5 ct/kWh (:label: **bis 31.12.2026 auf 0,1 ct/kWh gesenkt**, ab 01.01.2027 wieder Regelsatz) | Elektrizitätsabgabegesetz, BGBl. Nr. 201/1996 |
| [Erneuerbaren-Förderbeitrag](https://www.e-control.at/konsumenten/oekostrom-foerdersystem) | 0 ct/kWh (:label: **2027 ausgesetzt**; 2026: 0,62 ct/kWh) | 2026: Erneuerbaren-Förderbeitragsverordnung 2026, BGBl. II Nr. 301/2025. 2027: EAG-Novelle, vom Nationalrat am 10.12.2026 beschlossen |

Diese Sätze gelten unabhängig vom Netzgebiet und sind in der Integration als datierte Tabelle hinterlegt – künftige Satzänderungen (z. B. die Elektrizitätsabgabe ab 2027) greifen automatisch, ohne dass ein Integrations-Update nötig ist.

# Netzgebietsabhängige Netzentgelte

Für das bei der Einrichtung gewählte **Netzgebiet** werden die per-kWh-[Netzentgelte](https://www.e-control.at/industrie/strom/strompreis/systemnutzungsentgelte) auf **Netzebene 7** mit **Viertelstundenmessung (IME)** berücksichtigt:

- **Netznutzungsentgelt-Arbeitspreis** (normal, im SNAP-Fenster bzw. ab Oktober 2027 im WiNAP-Fenster reduziert)
- **Netzverlustentgelt** (konstant)

„Kein Netzgebiet“ lässt beide Positionen weg. Das korrekte Netzgebiet steht im **Netzzugangsvertrag** des Netzbetreibers.

## Sätze 2027

Seit 1. Jänner 2027 gilt die **Systemnutzungsentgelte-Tarife-Verordnung 2027 (SNE-T-V 2027)**. Alle Sätze netto in ct/kWh, Variante „nicht gemessene Leistung“:

| Netzgebiet | Arbeitspreis | SNAP / WiNAP | Netzverlust |
|---|---|---|---|
| Burgenland | 8,43 | 6,74 | 0,000 |
| Kärnten (bis 30.06.2027) | 10,52 | 8,42 | 0,667 |
| Klagenfurt (bis 30.06.2027) | 6,26 | 5,01 | 0,629 |
| Niederösterreich | 7,52 | 6,02 | 0,269 |
| Oberösterreich | 6,42 | 5,14 | 0,559 |
| Linz | 5,96 | 4,77 | 0,306 |
| Salzburg (bis 30.09.2027) | 6,40 | 5,12 | 0,494 |
| Steiermark | 8,29 | 6,63 | 0,346 |
| Graz | 5,36 | 4,29 | 0,707 |
| Tirol | 6,66 | 5,33 | 0,514 |
| Innsbruck | 8,31 | 6,65 | 0,612 |
| Vorarlberg | 4,21 | 3,37 | 0,487 |
| Wien | 6,58 | 5,26 | 0,588 |
| Kleinwalsertal | 16,67 | 13,34 | 0,350 |

Dazu kommt überall eine **Monatspauschale** von 6,90 EUR netto (8,28 EUR brutto) je Zählpunkt. Sie war 2026 mit 4,50 EUR netto niedriger; dafür entfällt 2027 das Messentgelt. Als Fixkosten steckt sie nicht im Gesamtpreis.

## Leistungspreis in Kärnten, Klagenfurt und Salzburg

In drei Netzgebieten beginnt noch 2027 die neue Verrechnung nach Leistung. Der Arbeitspreis sinkt dort, die Monatspauschale entfällt, und an ihre Stelle tritt ein **Leistungspreis** je kW. Bemessen wird er am **höchsten Viertelstundenwert des Monats**, mit einem höheren Satz für den Anteil über 10 kW:

| Netzgebiet | ab | Arbeitspreis | SNAP / WiNAP | Leistungspreis bis 10 kW | über 10 kW |
|---|---|---|---|---|---|
| Kärnten | 1. Juli 2027 | 7,79 ct/kWh | 6,23 ct/kWh | 3,51 EUR/kW | 5,27 EUR/kW |
| Klagenfurt | 1. Juli 2027 | 5,68 ct/kWh | 4,54 ct/kWh | 2,50 EUR/kW | 3,75 EUR/kW |
| Salzburg | 1. Oktober 2027 | 5,18 ct/kWh | 4,14 ct/kWh | 2,10 EUR/kW | 3,15 EUR/kW |

Die Leistungspreise sind netto und gelten **je Monat**, verrechnet werden mindestens 2 kW. Das Netzverlustentgelt bleibt gleich. Die Umstellung greift in der Integration am Stichtag von selbst.

Die übrigen Netzgebiete folgen am **1. Jänner 2028**, Kleinwalsertal am **1. Juli 2028** (SNE-G-V in der Fassung BGBl. II Nr. 372/2026). Deren Sätze legt erst die Tarifverordnung 2028 fest.

> [!IMPORTANT]
> Der **Leistungspreis steckt nicht im Gesamtpreis**. Er hängt an der Monatsspitze und nicht an der einzelnen kWh, die Integration kennt den Verbrauch aber nicht. In diesen drei Netzgebieten fällt der Gesamtpreis-Sensor am Stichtag also um den gesunkenen Arbeitspreis, und das Energie-Dashboard weist entsprechend niedrigere Kosten aus. **Die Rechnung ändert sich anders als der Gesamtpreis**, denn der Leistungspreis ersetzt zugleich die Monatspauschale von 6,90 EUR netto. Teurer als die Pauschale ist er in Salzburg ab einer Monatsspitze von rund 3,3 kW, in Klagenfurt ab rund 2,8 kW und in Kärnten immer (mindestens 7,02 EUR netto für 2 kW).
>
> Beispiel Kärnten: Eine Monatsspitze von 12 kW kostet 10 × 3,51 + 2 × 5,27 = 45,64 EUR netto. Mehrere „Günstige Stunde“-Sensoren schalten ihre Verbraucher bevorzugt in dieselben Stunden und können so die Spitze erhöhen. Mit Leistungspreis lohnt es sich, große Verbraucher (Wallbox, Boiler, Wärmepumpe) nacheinander statt gleichzeitig laufen zu lassen.

Pauschale und Leistungspreis des gewählten Netzgebiets stehen als [Attribute am Gesamtpreis-Sensor](Sensoren-und-Attribute#gesamtpreis-sensor).

## :label: Sommer-Nieder-Arbeitspreis (SNAP)

Der **[Sommer-Nieder-Arbeitspreis (SNAP)](https://www.e-control.at/sommer-nieder-arbeitspreis)** senkt den Netz-Arbeitspreis vom **1. April bis 30. September**, täglich von **10:00–16:00 Uhr**. 2026 und 2027 beträgt die Ermäßigung **20 %**; die Höhe legt die Tarifverordnung jedes Jahr neu fest. Das Attribut `snap_active` am Gesamtpreis-Sensor zeigt, ob er gerade gilt.

## :label: Winter-Nieder-Arbeitspreis (WiNAP) – ab 1. Oktober 2027

Seit der Systemnutzungsentgelte-Grundsatzverordnung (SNE-G-V, § 7 Abs. 4) gibt es auf Netzebene 7 einen zweiten reduzierten Arbeitspreis: den **Winter-Nieder-Arbeitspreis (WiNAP)** vom **1. Oktober bis 31. März** des Folgejahres, jeweils von **23:00 bis 05:00 Uhr** des Folgetags. Er gilt **erstmals ab 1. Oktober 2027**; der Winter 2026/27 hat noch keinen WiNAP.

- Die Ermäßigung beträgt 2027 wie beim SNAP **20 %**, die Sätze sind dieselben (siehe Tabellen oben).
- Jede Nacht zählt zu dem Tag, an dem sie um 23:00 Uhr beginnt. In der Nacht auf den 1. Oktober 2027 gilt der WiNAP also noch nicht.
- Am Ende des Winters sind sich die Verordnungen uneinig: Die SNE-G-V nennt den 31. März, die SNE-T-V 2027 den 30. März. Die Integration rechnet mit dem **31. März**. Betroffen wäre erstmals die Nacht auf den 1. April 2028, und für die gilt bereits die Tarifverordnung 2028.
- Wie beim SNAP gilt die **Ortszeit** (Wanduhr) – auch in den Nächten der Zeitumstellung (31.10.2027 und 26.03.2028).
- Das Attribut `winap_active` am Gesamtpreis-Sensor zeigt, ob das WiNAP-Fenster gerade gilt.
- SNAP (Sommer, Mittag) und WiNAP (Winter, Nacht) überschneiden sich nie.

# smartCONTROL: Abwicklungsgebühr

Bei **smartCONTROL** kommt zusätzlich die **Abwicklungsgebühr** (1,2 ct/kWh netto / 1,44 ct/kWh brutto) hinzu. Sie folgt derselben Netto-Konvention und erscheint als eigene Position `handling_fee`.

# smartNIGHT: Peak-Aufschlag

Bei **smartNIGHT** liegt der Arbeitspreis von **07:00 bis 23:00 Uhr** um **30 %** über dem Off-Peak-Preis; außerhalb dieses Fensters gilt der Off-Peak-Preis von smartTIMES. Der Aufschlag trifft ausschließlich den **Arbeitspreis** – Abgaben und Netzentgelte samt SNAP und WiNAP gelten unverändert und erscheinen daher auch nicht als eigene Position in der Aufschlüsselung. Eine Abwicklungsgebühr gibt es bei smartNIGHT nicht.

> Das SNAP-Fenster (10:00–16:00 Uhr) liegt vollständig innerhalb der Peak-Zeit. In Netzgebieten mit hohem Netz-Arbeitspreis kann die SNAP-Ermäßigung den Peak-Aufschlag daher übersteigen – dann ist der Sommermittag günstiger als die Nacht. Der „Günstige Stunde“-Sensor richtet sich nach dem **Gesamtpreis** und bildet das automatisch ab.

> Ab Oktober 2027 liegt der WiNAP (23:00–05:00 Uhr) vollständig im Off-Peak (23:00–07:00 Uhr). Mit gewähltem Netzgebiet zerfällt der Off-Peak im Winter damit in zwei Preisstufen: 05:00–07:00 Uhr ist teurer als die Stunden davor.

# Aufschlüsselung als Sensor-Attribute

Der Gesamtpreis-Sensor liefert die Zusammensetzung zusätzlich als Attribute (`working_price_eur_kwh`, `surcharges_eur_kwh`, `surcharges_total_eur_kwh`, `total_eur_kwh`, …) – die vollständige Referenz steht unter [Sensoren und Attribute](Sensoren-und-Attribute#gesamtpreis-sensor). Die Preise je kWh sind in **EUR/kWh** angegeben, die Monatspauschale in **EUR/Monat** und der Leistungspreis in **EUR/kW und Monat**; die ct/kWh dieser Seite sind die Einheit, in der die Tarifblätter und die API rechnen.

# Jährliche Aktualisierung

Netzentgelte (und der Förderbeitrag) ändern sich **jährlich**. Die in der Integration hinterlegten Werte sind **„Stand 2027“** – für 2028 braucht es ein Integrations-Update. Wechsel, die schon feststehen (Leistungspreis und WiNAP im Lauf des Jahres 2027), greifen dagegen von selbst.
