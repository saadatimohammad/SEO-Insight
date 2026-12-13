
# CTR-Leistungsbericht

[English](CTR_PERFORMANCE_REPORT.md) | [فارسی](CTR_PERFORMANCE_REPORT.fa.md) | **Deutsch**

## 1. Zweck

Der CTR-Leistungsbericht bietet einen umfassenden Überblick über die organische Suchleistung auf Seitenebene.

Im Gegensatz zum Bericht zu CTR-Optimierungspotenzialen, der geeignete Optimierungspotenziale identifiziert und priorisiert, umfasst der CTR-Leistungsbericht alle gültigen Seiten mit positiven Impressionen während des Evaluierungszeitraums.

Der Bericht hilft SEO-Spezialisten und Digital-Marketing-Teams bei der Beantwortung folgender Fragen:

- Wie entwickelt sich die aktuelle Leistung jeder Seite?
- Wie verhält sich die aktuelle CTR im Vergleich zur historischen Leistung?
- Wie schneidet eine Seite im Vergleich zu vergleichbaren Seiten ab?
- Liegt die aktuelle CTR über oder unter den statistischen Erwartungen?
- Wie verhält sich die aktuelle Leistung im Vergleich zu Machine-Learning-Schätzungen?
- Sind ausreichend historische Informationen und Vergleichsdaten verfügbar?

Der Bericht unterstützt die Untersuchung der Leistung und nicht die automatische Auswahl von Optimierungspotenzialen.

## 2. Eingabedaten

Die Analyse verwendet aufbereitete tägliche Google-Search-Console-Daten auf Seitenebene.

```text
data/processed/pages_clean.csv
```

Die wichtigsten Eingabefelder sind:

| Feld | Beschreibung |
|---|---|
| Landing page | URL der Webseite |
| Date | Beobachtungsdatum |
| Impressions | Impressionen in den Suchergebnissen |
| Clicks | Organische Suchklicks |
| Average position | Durchschnittliche gemeldete Suchposition |

Vor der Berechnung der Leistungskennzahlen auf Seitenebene führt die Analyse eine Datenvalidierung und eine Filterung anhand der URL-Qualität durch.

## 3. Evaluierungszeitraum

Der Evaluierungszeitraum wird über folgende Datei konfiguriert:

```text
User_Inputs.xlsx
```

Der unterstützte Analysezeitraum liegt zwischen 7 und 90 Tagen.

Der Evaluierungszeitraum endet am letzten verfügbaren Datum des geeigneten Datensatzes.

Frühere Beobachtungen werden für historische Vergleiche und die Schätzung statistischer Referenzwerte verwendet.

Das Machine-Learning-Training verwendet Beobachtungen, die vor dem Evaluierungszeitraum liegen.

Bei der standardmäßigen Ausführung der Anwendung wird derselbe Evaluierungszeitraum für die Analyse der CTR-Optimierungspotenziale und die CTR-Leistungsanalyse verwendet.

## 4. Aufnahme von Seiten in den Bericht

Der Bericht enthält gültige Seiten mit positiven Impressionen während des Evaluierungszeitraums.

Seiten werden unabhängig davon aufgenommen, ob ihre beobachtete CTR:

- Über der statistischen Referenz liegt.
- Unter der statistischen Referenz liegt.
- Über der historischen Leistung liegt.
- Unter der historischen Leistung liegt.
- Über der Machine-Learning-Schätzung liegt.
- Unter der Machine-Learning-Schätzung liegt.

Der Bericht wendet die Schwellenwerte der kombinierten Eignungsprüfung für Optimierungspotenziale nicht an.

Die drei vom Benutzer auswählbaren Schwellenwerte (`minimum_potential_clicks_absolute`, `minimum_potential_clicks_ratio` und `minimum_ctr_improvement`) beeinflussen die primäre Analyse der CTR-Optimierungspotenziale, nicht jedoch den Leistungsbericht.

Eine Änderung dieser Schwellenwerte filtert weder die Seiten des Leistungsberichts noch verändert sie deren Referenzschätzungen.

Folglich können auch Seiten mit unzureichendem Potenzial für zusätzliche Klicks, geringen CTR-Abweichungen oder Positionen außerhalb des Auswahlbereichs für Optimierungspotenziale im Leistungsbericht erscheinen.

Nicht verfügbare Vergleichsschätzungen werden durch leere Zellen anstelle von Nullwerten dargestellt.

## 5. Aktuelle Leistungskennzahlen

Tägliche Beobachtungen werden auf Seitenebene aggregiert.

### Gesamte Impressionen

```text
Total Impressions =
    Sum(Daily Impressions)
```

### Gesamte Klicks

```text
Total Clicks =
    Sum(Daily Clicks)
```

### Beobachtete CTR

```text
Observed CTR =
    Total Clicks / Total Impressions
```

Die CTR wird aus den aggregierten Klicks und Impressionen berechnet und nicht durch Mittelwertbildung der täglichen CTR-Werte.

### Durchschnittliche Suchposition

```text
Average Position =
    Sum(Daily Position × Daily Impressions)
    / Total Impressions
```

Die Gewichtung nach Impressionen stellt sicher, dass Beobachtungen mit einer höheren Sichtbarkeit in den Suchergebnissen einen größeren Einfluss auf die aggregierte Position haben.

Ein niedrigerer numerischer Wert der Suchposition entspricht im Allgemeinen einer besseren Platzierung.

## 6. Seitenklassifizierung

Seiten werden anhand konfigurierbarer URL-Muster klassifiziert.

Folgende Seitentypen werden unterstützt:

- Produkt (Product)
- Kategorie (Category)
- Artikel (Article)
- Sonstige (Other)

Die Seitenklassifizierung ermöglicht Vergleiche zwischen Seiten mit potenziell ähnlichem Verhalten in der Suche.

Die Klassifizierungsregeln werden in folgender Datei konfiguriert:

```text
config/config.toml
```

Benutzer sollten die URL-Muster an die Struktur ihrer Website anpassen.

## 7. Analyse der historischen Leistung

Die historische Leistung wird anhand aufeinanderfolgender, nicht überlappender historischer Zeitfenster bewertet.

Jedes historische Zeitfenster hat dieselbe kalendarische Länge wie der ausgewählte Evaluierungszeitraum.

Die Zeitfenster werden ausgehend vom Beginn des Evaluierungszeitraums rückwärts in die Vergangenheit festgelegt.

Beispielsweise bei einem Evaluierungszeitraum von 30 Tagen:

```text
Older History
      |
      v
Historical Window 3
      |
Historical Window 2
      |
Historical Window 1
      |
Evaluation Period
```

Der Evaluierungszeitraum überschneidet sich nicht mit diesen historischen Zeitfenstern.

### 7.1 Vollständige historische Zeitfenster

Das älteste unvollständige Kalenderzeitfenster wird ausgeschlossen.

Dadurch wird verhindert, dass ein kürzerer historischer Zeitraum einem vollständigen Zeitraum mit der Länge des Evaluierungszeitraums gleichgesetzt wird.

Ein vollständiges Kalenderzeitfenster setzt nicht voraus, dass für jede einzelne Seite an jedem Tag Beobachtungen vorliegen.

### 7.2 Mindestanzahl historischer Impressionen

Ein historisches Zeitfenster einer Seite muss die konfigurierte Mindestanforderung an Impressionen erfüllen.

Der Standardmindestwert beträgt 10 Impressionen pro historischem Zeitfenster.

Diese Anforderung reduziert den Einfluss historischer Beobachtungen mit sehr geringer Sichtbarkeit.

Sie garantiert jedoch keine statistische Zuverlässigkeit.

### 7.3 CTR eines historischen Zeitfensters

Für jedes gültige historische Zeitfenster gilt:

```text
Historical Window CTR =
    Window Clicks / Window Impressions
```

Die historische Suchposition wird unter Verwendung einer Gewichtung nach Impressionen berechnet.

### 7.4 Historische Mindest-CTR

Die niedrigste CTR unter den gültigen historischen Zeitfenstern der Seite.

```text
Historical Minimum CTR =
    Minimum(Valid Historical Window CTRs)
```

### 7.5 Historische Median-CTR

Der Median der CTR-Werte aus den gültigen historischen Zeitfenstern der Seite.

```text
Historical Median CTR =
    Median(Valid Historical Window CTRs)
```

Diese Kennzahl beschreibt die typische Leistung innerhalb der historischen Zeitfenster.

Sie entspricht nicht der nach Impressionen gewichteten CTR aller zusammengefassten historischen Beobachtungen.

### 7.6 Historische Höchst-CTR

Die höchste CTR unter den gültigen historischen Zeitfenstern der Seite.

```text
Historical Maximum CTR =
    Maximum(Valid Historical Window CTRs)
```

Die historische Höchst-CTR repräsentiert eine zuvor beobachtete Leistung.

Sie belegt nicht, dass dieselbe CTR erneut erreicht werden kann.

### 7.7 Beste historische CTR bei vergleichbarer Suchposition

Historische Zeitfenster gelten hinsichtlich ihrer Suchposition als vergleichbar, wenn ihre durchschnittliche Suchposition um höchstens zwei Positionen von der aktuellen durchschnittlichen Suchposition abweicht.

```text
Absolute(
    Historical Position - Current Position
) <= 2
```

Die höchste CTR unter diesen gültigen historischen Zeitfenstern mit vergleichbarer Suchposition wird im Bericht ausgewiesen.

Dadurch wird eine historische Referenz bereitgestellt, die Unterschiede in der Suchposition teilweise berücksichtigt.

Veränderungen in der Zusammensetzung der Suchanfragen, der Wettbewerbssituation oder den Merkmalen der Suchergebnisse werden dabei nicht kontrolliert.

### 7.8 Anzahl historischer Zeitfenster

Zwei ergänzende Felder beschreiben die Verfügbarkeit historischer Evidenz:

| Feld | Beschreibung |
|---|---|
| Valid Historical Windows | Anzahl historischer Zeitfenster, die die Mindestanforderung an Impressionen erfüllen |
| Rank-Comparable Windows | Anzahl gültiger historischer Zeitfenster innerhalb der zulässigen Positionstoleranz |

Die Zeitfenster mit vergleichbarer Suchposition sind eine Teilmenge der gültigen historischen Zeitfenster.

## 8. Beobachtungsdaten der Seiten

Der Bericht enthält das erste und letzte Beobachtungsdatum jeder Seite.

### Erstes Beobachtungsdatum (First Seen Date)

Das früheste Datum, an dem die Seite im bereitgestellten geeigneten Datensatz positive Impressionen erhalten hat.

### Letztes Beobachtungsdatum (Last Seen Date)

Das späteste Datum, an dem die Seite im bereitgestellten geeigneten Datensatz positive Impressionen erhalten hat.

Diese Datumsangaben beschreiben den verfügbaren Datensatz.

Sie entsprechen nicht zwangsläufig:

- Dem Veröffentlichungsdatum der Seite.
- Dem Datum der erstmaligen Indexierung durch Google.
- Dem Datum der letzten Indexierung durch Google.
- Dem Datum der Entfernung der Seite.


## 9. Aktuelle Vergleiche mit vergleichbaren Seiten

Der Bericht bietet deskriptive Vergleiche mit anderen Seiten innerhalb desselben Evaluierungszeitraums.

Diese Vergleiche sind von der historischen statistischen CTR-Schätzmethode unabhängig.

### 9.1 CTR von Seiten desselben Typs

Die aggregierte CTR aller analysierten Seiten, die demselben Seitentyp angehören.

```text
Same-Type CTR =
    Total Same-Type Clicks
    / Total Same-Type Impressions
```

Die Zielseite ist in dieser Aggregation enthalten.

Die Berechnung berücksichtigt keine Unterschiede in der Suchposition.

### 9.2 CTR vergleichbarer Seiten desselben Typs mit ähnlicher Suchposition

Diese Kennzahl vergleicht die Zielseite mit anderen Seiten desselben Typs und ähnlichen Suchpositionen.

Für die Auswahl der Vergleichsseiten gelten folgende Anforderungen:

- Identischer Seitentyp.
- Durchschnittliche Suchposition mit einer Abweichung von höchstens zwei Positionen gegenüber der Zielseite.
- Ausschluss der Zielseite.
- Erfüllung der erforderlichen Mindestanzahl an Vergleichsseiten.

Die Referenz-CTR wird wie folgt berechnet:

```text
Peer CTR =
    Total Peer Clicks
    / Total Peer Impressions
```

Die standardmäßige Mindestanzahl an Vergleichsseiten beträgt drei.

Wenn nicht genügend Vergleichsseiten verfügbar sind, bleibt der Schätzwert nicht verfügbar.

### 9.3 Websiteweite CTR vergleichbarer Seiten mit ähnlicher Suchposition

Diese Kennzahl vergleicht die Zielseite mit anderen analysierten Seiten über alle Seitentypen hinweg.

Es gelten folgende Anforderungen:

- Durchschnittliche Suchposition mit einer Abweichung von höchstens zwei Positionen gegenüber der Zielseite.
- Ausschluss der Zielseite.
- Erfüllung der erforderlichen Mindestanzahl an Vergleichsseiten.

Die CTR wird aus den aggregierten Klicks und Impressionen der Vergleichsseiten berechnet.

Dieser breiter angelegte Vergleich bietet zusätzlichen Kontext, wenn die Vergleichsmöglichkeiten innerhalb desselben Seitentyps begrenzt sind.

### 9.4 Gesamte Website-CTR

Die allgemeine Referenz-CTR wird aus allen analysierten Seiten berechnet.

```text
Site CTR =
    Total Analyzed Page Clicks
    / Total Analyzed Page Impressions
```

Die Zielseite ist in dieser Berechnung enthalten.

Diese Referenz repräsentiert die auf Seitenebene aggregierte Suchleistung und kann von der CTR auf Property-Ebene in der Google Search Console abweichen.

Sie wird weder an die Suchposition noch an den Seitentyp angepasst.

## 10. CTR-Schätzmethoden

Der Bericht stellt drei separate Schätzwerte für die Referenz-CTR bereit.

| Methode | Berichtsspalte |
|---|---|
| Statistisch | Expected CTR (Historical Peers) |
| Historisch | Historical Expected CTR |
| Maschinelles Lernen | ML Expected CTR |

Diese Schätzwerte werden unabhängig voneinander dargestellt.

Im Gegensatz zum Bericht zu CTR-Optimierungspotenzialen wählt der Leistungsbericht nicht den niedrigsten geeigneten Schätzwert als endgültiges Optimierungsziel aus.

### 10.1 Statistisch erwartete CTR

Die statistische Methode schätzt die Referenz-CTR anhand anderer Seiten aus dem historischen Datensatz.

Die Berechnung verwendet:

- Historische CTR der Vergleichsseiten.
- Historisches Impressionsvolumen.
- Ähnlichkeit der Suchpositionen.
- Gaußsche Kernel-Gewichtung (Gaussian Kernel Weighting).
- Effektive Stichprobengröße der Vergleichsseiten.

Die Zielseite wird aus ihrer eigenen historischen Referenz auf Basis von Vergleichsseiten ausgeschlossen.

Für Produkt-, Kategorie- und Artikelseiten versucht das System, eine historische Referenz desselben Seitentyps zu verwenden.

Eine breiter angelegte Referenz wird verwendet, wenn die spezialisierte Referenz keinen gültigen Schätzwert mit ausreichender effektiver Unterstützung durch Vergleichsseiten liefert.

Der Leistungsbericht erfordert nicht das Kriterium der statistischen Evidenz für eine CTR-Abweichung, das bei der Eignungsprüfung von Optimierungspotenzialen verwendet wird.

Ein statistischer Schätzwert kann daher auch dann angezeigt werden, wenn die Seite nicht als statistisches Optimierungspotenzial eingestuft wird.

### 10.2 Referenzmodell

Das Feld Reference Model gibt an, welche statistische Referenz verwendet wurde.

| Wert | Bedeutung |
|---|---|
| `same_type` | Historische Referenz auf Basis vergleichbarer Seiten desselben Typs |
| `general` | Breiter angelegte historische Referenz über verschiedene Seitentypen hinweg |
| `insufficient` | Unzureichende effektive Unterstützung durch Vergleichsseiten |

Die standardmäßige minimale effektive Stichprobengröße der Vergleichsseiten beträgt drei.

Die effektive Stichprobengröße berücksichtigt die Verteilung der statistischen Gewichte und entspricht nicht zwangsläufig der Anzahl verfügbarer Vergleichsseiten.

### 10.3 Historisch erwartete CTR

Die historische Schätzmethode verwendet die rollierende CTR auf Seitenebene aus den vorangegangenen 84 Kalendertagen.

Für jede tägliche Beobachtung während des Evaluierungszeitraums gilt:

```text
Historical CTR =
    Historical Clicks / Historical Impressions
```

Die aktuelle Beobachtung wird aus ihrer eigenen historischen Referenz ausgeschlossen.

Wenn keine seitenspezifische historische CTR verfügbar ist, verwendet die Methode folgende Ersatzreferenzen:

1. Historische CTR des entsprechenden Seitentyps.
2. Gesamte historische CTR.

Die Ersatzreferenzen verwenden Daten aus der Zeit vor dem Evaluierungszeitraum.

Die täglichen historischen Schätzwerte werden unter Verwendung der Impressionen des Evaluierungszeitraums als Gewichte aggregiert.

```text
Historical Expected CTR =
    Sum(Daily Historical CTR × Daily Impressions)
    / Sum(Daily Impressions)
```

Dieser Schätzwert unterscheidet sich von den Kennzahlen für die historische Mindest-CTR, Median-CTR, Höchst-CTR und beste historische CTR bei vergleichbarer Suchposition.

Diese deskriptiven Kennzahlen verwenden separate, nicht überlappende Zeitfenster mit derselben Länge wie der Evaluierungszeitraum.

### 10.4 Durch maschinelles Lernen erwartete CTR

Die Machine-Learning-Methode verwendet das ausgewählte Produktionsmodell:

```text
HistGradientBoostingRegressor
```

Das Modell schätzt die tägliche CTR anhand der Merkmale der aktuellen Beobachtung und historischer rollierender Merkmale.

Die historischen Merkmalszeitfenster umfassen:

- 28 Kalendertage.
- 84 Kalendertage.
- 182 Kalendertage.
- 364 Kalendertage.

Die täglichen Schätzwerte werden in erwartete Klicks umgerechnet und auf Seitenebene aggregiert.

```text
ML Expected CTR =
    Sum(Daily Expected Clicks)
    / Covered Impressions
```

Das Modell schätzt die CTR unter den beobachteten Bedingungen.

Es prognostiziert nicht die kausale Wirkung einer bestimmten SEO-Maßnahme.

Eine detaillierte Beschreibung der Machine-Learning-Methodik ist in folgender Dokumentation verfügbar:

[Maschinelles Lernen](MACHINE_LEARNING.de.md)

## 11. Machine-Learning-Abdeckung

Die Machine-Learning-Abdeckung beschreibt den Anteil der Impressionen des Evaluierungszeitraums, für den Modellschätzungen verfügbar sind.

### 11.1 ML-Impressionsabdeckung

```text
ML Impression Coverage =
    ML Covered Impressions
    / Total Evaluation Impressions
```

Interpretation:

| Abdeckung | Bedeutung |
|---|---|
| 100 % | Alle Impressionen des Evaluierungszeitraums sind abgedeckt |
| Zwischen 0 % und 100 % | Nur ein Teil der Impressionen des Evaluierungszeitraums ist abgedeckt |
| 0 % | Keine Impressionen des Evaluierungszeitraums sind abgedeckt |

Die Abdeckung ist kein Maß für die Modellgenauigkeit.

### 11.2 Tatsächliche CTR der durch das ML-Modell abgedeckten Beobachtungen

Bei unvollständiger Machine-Learning-Abdeckung kann die beobachtete CTR der abgedeckten Beobachtungen von der beobachteten CTR des gesamten Evaluierungszeitraums abweichen.

Der Bericht stellt daher ein separates Feld mit der Bezeichnung ML Actual CTR bereit.

```text
ML Actual CTR =
    Covered Actual Clicks
    / Covered Impressions
```

Dadurch wird sichergestellt, dass die beobachtete und die geschätzte CTR auf Basis desselben Beobachtungsumfangs verglichen werden.

### 11.3 CTR-Abweichung gegenüber der ML-Schätzung

```text
CTR Difference vs ML =
    ML Actual CTR - ML Expected CTR
```

Die Verwendung der beobachteten CTR der abgedeckten Beobachtungen verhindert, dass eine Modellschätzung mit unvollständiger Abdeckung mit einer nicht vergleichbaren beobachteten CTR des gesamten Zeitraums verglichen wird.

## 12. Kennzahlen für CTR-Abweichungen

Der Leistungsbericht stellt vorzeichenbehaftete Differenzen zwischen der beobachteten CTR und den Referenz-CTR-Werten bereit.

Die allgemeine Berechnung lautet:

```text
CTR Difference =
    Observed CTR - Reference CTR
```

Interpretation:

| Differenz | Bedeutung |
|---|---|
| Positiv | Die beobachtete CTR liegt über der Referenz |
| Null | Die beobachtete CTR entspricht der Referenz |
| Negativ | Die beobachtete CTR liegt unter der Referenz |

Für Machine-Learning-Vergleiche wird ML Actual CTR anstelle der beobachteten CTR des gesamten Evaluierungszeitraums verwendet.

### Prozentpunkte

CTR-Abweichungen stellen absolute Differenzen zwischen Raten dar.

Beispiel:

```text
Observed CTR = 2.0%
Reference CTR = 3.5%

CTR Difference = -1.5 percentage points
```

Dies entspricht keiner relativen Abweichung von -1,5 %.

Obwohl Excel diese Felder im Prozentformat darstellt, erfolgt ihre analytische Interpretation in Prozentpunkten.

### Unterschied zur CTR-Lücke bei Optimierungspotenzialen

Der Leistungsbericht und der Bericht zu Optimierungspotenzialen verwenden unterschiedliche Subtraktionsrichtungen.

Leistungsbericht:

```text
Observed CTR - Reference CTR
```

Analyse der Optimierungspotenziale:

```text
Expected CTR - Observed CTR
```

Eine negative Leistungsabweichung kann daher einer positiven CTR-Lücke in der Analyse der Optimierungspotenziale entsprechen.

Eine negative Leistungsabweichung allein belegt jedoch nicht, dass die Eignungskriterien für ein Optimierungspotenzial erfüllt sind.

## 13. Berichtsausgabe

Die erzeugte Excel-Arbeitsmappe wird unter folgendem Pfad gespeichert:

```text
reports/ctr_performance/ctr_performance_analysis.xlsx
```

Die Arbeitsmappe unterstützt drei Berichtssprachen:

| Sprachcode | Sprache |
|---|---|
| `en` | Englisch |
| `de` | Deutsch |
| `fa` | Persisch |

Die Berichtssprache wird über `report_language` in `User_Inputs.xlsx` ausgewählt. Die gemeinsame Berichtskonfiguration stellt einen Ersatzwert bereit, wenn der Parameter in der Arbeitsmappe fehlt oder leer ist.

Das Ausgabeverzeichnis und der Dateiname der Arbeitsmappe bleiben in allen Sprachen unverändert.

Die Erstellung des Berichts in einer anderen Sprache ersetzt die vorhandene Arbeitsmappe unter demselben Ausgabepfad.

Die Arbeitsmappe enthält zwei Arbeitsblätter. Die folgende Tabelle verwendet deren englische Referenznamen:

| Arbeitsblatt | Zweck |
|---|---|
| All Pages | Leistungskennzahlen und Referenzschätzungen auf Seitenebene |
| Methodology & Glossary | Felddefinitionen, Berechnungen, Interpretation und analytischer Kontext |

Arbeitsblattnamen und benutzerseitig sichtbare Berichtsinhalte werden entsprechend der ausgewählten Sprache lokalisiert.

Die Lokalisierung verändert weder den analytischen Umfang noch die Berichtsstruktur oder die berechneten Ergebnisse.

## 14. Vollständige Spaltenreferenz

Das Arbeitsblatt All Pages enthält die folgenden 28 Spalten.

Die nachstehenden Spaltennamen sind die englischen Referenzbezeichnungen, die in dieser technischen Dokumentation verwendet werden.

Die angezeigten Spaltentitel werden in die ausgewählte Berichtssprache übersetzt.

Spaltenreihenfolge, interne Feldkennungen, analytische Definitionen und numerische Werte bleiben unverändert.

Kategoriale Werte in den Spalten Page Type und Reference Model werden ebenfalls lokalisiert. Englische Berichte behalten die ursprünglichen englischen kategorialen Werte bei.

| Nr. | Spalte | Beschreibung |
|---:|---|---|
| 1 | Pages | URL der Landingpage |
| 2 | Position | Nach Impressionen gewichtete Suchposition des Evaluierungszeitraums |
| 3 | Impressions | Gesamte Impressionen des Evaluierungszeitraums |
| 4 | Clicks | Gesamte Klicks des Evaluierungszeitraums |
| 5 | CTR | Beobachtete CTR des Evaluierungszeitraums |
| 6 | Expected CTR (Historical Peers) | Statistische Referenz-CTR |
| 7 | Historical Expected CTR | Rollierende historische Referenz-CTR |
| 8 | ML Expected CTR | Machine-Learning-Referenz-CTR |
| 9 | Page Type | URL-basierte Seitenklassifizierung |
| 10 | First Seen Date | Frühestes Beobachtungsdatum mit positiven Impressionen |
| 11 | Last Seen Date | Spätestes Beobachtungsdatum mit positiven Impressionen |
| 12 | Historical Minimum CTR | Niedrigste CTR eines gültigen historischen Zeitfensters |
| 13 | Historical Median CTR | Median der CTR-Werte gültiger historischer Zeitfenster |
| 14 | Historical Maximum CTR | Höchste CTR eines gültigen historischen Zeitfensters |
| 15 | Best Rank-Comparable Historical CTR | Höchste gültige historische CTR bei vergleichbarer Suchposition |
| 16 | Valid Historical Windows | Anzahl geeigneter historischer Zeitfenster |
| 17 | Rank-Comparable Windows | Anzahl geeigneter Zeitfenster mit vergleichbarer Suchposition |
| 18 | Same-Type CTR | Aggregierte CTR aller analysierten Seiten desselben Typs |
| 19 | CTR Difference vs Same-Type | Beobachtete CTR abzüglich der CTR desselben Seitentyps |
| 20 | Same-Type Rank-Matched Peer CTR | CTR anderer Seiten desselben Typs mit ähnlichen Suchpositionen |
| 21 | Site Rank-Matched Peer CTR | CTR anderer analysierter Seiten mit ähnlichen Suchpositionen |
| 22 | CTR Difference vs Site | Beobachtete CTR abzüglich der gesamten CTR der analysierten Seiten |
| 23 | Reference Model | Verwendetes statistisches Referenzmodell |
| 24 | CTR Difference vs Expected | Beobachtete CTR abzüglich der statistisch erwarteten CTR |
| 25 | ML Actual CTR | Beobachtete CTR der durch das ML-Modell abgedeckten Beobachtungen |
| 26 | CTR Difference vs ML | ML Actual CTR abzüglich ML Expected CTR |
| 27 | ML Impression Coverage | Anteil der durch ML-Schätzungen abgedeckten Impressionen |
| 28 | CTR Difference vs Historical Median | Beobachtete CTR abzüglich der historischen Median-CTR |

Der Bericht wird nach den Impressionen des Evaluierungszeitraums in absteigender Reihenfolge sortiert.

Diese Sortierung bietet einen an der Sichtbarkeit orientierten Überblick und keine Rangfolge nach Optimierungspriorität.


## 15. Methodik und Glossar

Das Arbeitsblatt Methodology & Glossary stellt Informationen zu folgenden Themen bereit:

- Start- und Enddatum der Evaluierung.
- Länge des Evaluierungszeitraums.
- Konstruktion historischer Zeitfenster.
- Mindestanforderungen an historische Impressionen.
- Toleranz für ähnliche Suchpositionen.
- Mindestanforderungen an Vergleichsseiten.
- Analytischer Kontext.
- Definitionen der Berichtsfelder.
- Berechnung der Kennzahlen.
- Interpretation und Einschränkungen.

Das Glossar ermöglicht es Benutzern, den Bericht zu interpretieren, ohne die zugrunde liegende Python-Implementierung lesen zu müssen.

### 15.1 Lokalisierte Methodik und lokalisiertes Glossar

Das Methodik-Arbeitsblatt wird in der ausgewählten Berichtssprache erstellt.

Die lokalisierten Inhalte umfassen:

- Überschriften der Arbeitsblätter und Abschnitte.
- Bezeichnungen der Analyseübersicht.
- Deskriptive Werte der Analyseübersicht.
- Überschriften des Spaltenverzeichnisses.
- Definitionen der Kennzahlen.
- Beschreibungen der Berechnungen.
- Interpretationshinweise.
- Lesehinweise.
- Meldungen zu nicht verfügbaren Werten.

Stabile interne Abschnittskennungen bleiben bei der Vorbereitung des Glossars erhalten.

Die in der analytischen Übersicht angezeigten Evaluierungsdaten verwenden die sprachspezifische Datumsdarstellung.

Numerische Analysewerte und Definitionen der Kennzahlen bleiben in allen Sprachen gleichwertig.

## 16. Excel-Formatierung

Der Bericht verwendet die gemeinsame Excel-Berichtsinfrastruktur.

Die Formatierung umfasst:

- Anklickbare Hyperlinks zu Seiten-URLs.
- Ganzzahlige Darstellung von Klicks und Impressionen.
- Prozentuale Darstellung der CTR-Kennzahlen mit einer Dezimalstelle.
- Prozentformatierung für Abdeckung und Ratendifferenzen.
- Automatische Berechnung der Spaltenbreiten.
- Leere Zellen für nicht verfügbare Vergleichswerte.

### 16.1 Sprachspezifische Darstellung

Die gemeinsame Berichtsinfrastruktur wendet sprachspezifische Darstellungseinstellungen an.

Englische und deutsche Berichte verwenden eine Arbeitsblattausrichtung von links nach rechts.

Persische Berichte verwenden eine Arbeitsblattausrichtung von rechts nach links.

Die Berichtsschicht unterstützt außerdem eine sprachspezifische Datumsdarstellung.

Die Werte von First Seen Date und Last Seen Date bleiben als native Excel-kompatible Datumswerte erhalten. Datumszeichenfolgen im ISO-Format werden vor dem Export in Python-Datumsobjekte umgewandelt.

Numerische Werte bleiben numerisch und werden nicht in übersetzten Text umgewandelt.

Nicht verfügbare Vergleichsschätzungen bleiben in allen unterstützten Sprachen als leere Zellen erhalten.

Seiten-URLs und Hyperlink-Ziele bleiben unverändert.

Die Rundung für die Darstellung verändert die zugrunde liegenden analytischen Berechnungen nicht.

Die Berichtsschicht ist für die Darstellung und nicht für die CTR-Schätzung durch Modelle verantwortlich.

Weitere Informationen sind in folgender Dokumentation verfügbar:

[Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md)

## 17. Ausführung

### Standardmäßiger Anwendungsablauf

Führen Sie die Hauptanwendung aus dem Stammverzeichnis des Projekts aus:

```bash
python main.py
```

Aktivieren Sie den CTR-Leistungsbericht und dessen Excel-Export in `User_Inputs.xlsx`.

Wählen Sie den gewünschten Wert für `report_language` im Arbeitsblatt `Input Parameters` von `User_Inputs.xlsx` aus und speichern Sie die Arbeitsmappe vor der Ausführung.

Dieselbe gemeinsame Sprachkonfiguration wird sowohl für den CTR-Leistungsbericht als auch für den Bericht zu CTR-Optimierungspotenzialen verwendet.

Bei der standardmäßigen Ausführung der Anwendung:

1. Der erforderliche Seitendatensatz wird aufbereitet.
2. Ein Datenvalidierungsbericht wird erstellt.
3. Historische und Machine-Learning-Schätzwerte werden berechnet.
4. Vorhersagen auf Seitenebene werden an die Leistungsanalyse übergeben.
5. Berichtsdefinitionen, kategoriale Werte und Glossarinhalte werden lokalisiert.
6. Die Excel-Arbeitsmappe wird in der ausgewählten Sprache erstellt.

Wenn beide CTR-Berichte ausgewählt sind, werden die historischen und Machine-Learning-Vorhersagen von beiden Analyseabläufen gemeinsam verwendet.

Dadurch wird unnötiges mehrfaches Modelltraining vermieden.

### Unabhängige Ausführung

Der Bericht kann auch direkt erstellt werden:

```bash
python run_ctr_performance.py
```

Die unabhängige Ausführung setzt einen bereits aufbereiteten Seitendatensatz voraus.

Das eigenständige Ausführungsskript liest `User_Inputs.xlsx` und bestimmt die Berichtssprache anhand derselben Überschreibungs- und Rückfallregeln wie der standardmäßige Anwendungsablauf.

Ein separates Sprachargument ist nicht erforderlich.

Wenn keine gemeinsam genutzten Vorhersagen bereitgestellt werden, ruft das Ausführungsskript den Machine-Learning-Ablauf auf, um die erforderlichen Schätzwerte zu erzeugen.

Das eigenständige Ausführungsskript ersetzt nicht den Ablauf zur Aufbereitung der Rohdaten.

## 18. Konfiguration

Die wichtigsten analytischen Einstellungen sind in folgender Datei verfügbar:

```text
config/config.toml
```

Die Leistungsanalyse verwendet Einstellungen aus dem Konfigurationsabschnitt `ctr_opportunities`.

Zu den relevanten Einstellungen gehören:

| Einstellung | Standardwert | Zweck |
|---|---:|---|
| `minimum_historical_impressions` | 10 | Mindestanzahl an Impressionen für ein gültiges historisches Zeitfenster |
| `minimum_effective_peers` | 3 | Mindestunterstützung durch Vergleichsseiten für das Ausführungsskript der Leistungsanalyse |
| `page_type_patterns` | Website-spezifisch | Seitenklassifizierung |
| `url_quality` | Konfigurierte Richtlinie | Filterung anhand der URL-Qualität |

Das Ausführungsskript der Leistungsanalyse verwendet die Einstellung zur Unterstützung durch Vergleichsseiten als ganzzahligen Mindestwert sowohl für die deskriptive Anzahl der Vergleichsseiten als auch für die effektive statistische Stichprobengröße.

Diese beiden Größen haben unterschiedliche analytische Bedeutungen.

Die Toleranz von zwei Positionen für die Ähnlichkeit der Suchpositionen ist in der Leistungsanalyse implementiert.

Der Evaluierungszeitraum wird über folgende Datei gesteuert:

```text
User_Inputs.xlsx
```

Das Erscheinungsbild der Excel-Berichte wird über folgende Datei konfiguriert:

```text
config/reporting.toml
```

### 18.1 Konfiguration der Berichtssprache

Legen Sie `report_language` in Spalte B des Arbeitsblatts `Input Parameters` in `User_Inputs.xlsx` fest.

| Wert | Sprache |
|---|---|
| `en` | Englisch |
| `de` | Deutsch |
| `fa` | Persisch |

Die bereitgestellte Arbeitsmappe verwendet standardmäßig Englisch. Sprachcodes werden in Kleinbuchstaben normalisiert und anhand der installierten Übersetzungskataloge validiert.

Die effektive Konfiguration wird durch `get_effective_config()` in `config/settings.py` erstellt, ohne die ursprüngliche Entwicklerkonfiguration zu verändern. Anschließend wird die Sprache durch `get_report_language()` bestimmt.

Die Reihenfolge zur Bestimmung der Sprache lautet:

1. Gültiger, nicht leerer Wert von `report_language` in `User_Inputs.xlsx`.
2. `reporting.report_language` in `config/config.toml`.
3. Ältere Einstellung `ctr_opportunities.report_language` in `config/config.toml`.
4. Standardsprache (`en`).

Ein Beispiel für den Rückfallwert in der Entwicklerkonfiguration:

```toml
[reporting]
report_language = "en"
```

Ein fehlender oder leerer Sprachparameter in der Arbeitsmappe erhält den Rückfall auf die Konfiguration aufrecht, einschließlich der Kompatibilität mit älteren Arbeitsmappen.

Ein nicht leerer, ungültiger oder nicht verfügbarer Sprachwert führt zu einem Validierungsfehler der Benutzereingaben, anstatt stillschweigend auf einen Ersatzwert zurückzugreifen.

Die Spracheinstellung steuert ausschließlich die Darstellung des Berichts. Sie verändert weder die analytische Konfiguration noch die Aufnahme von Seiten, historische Zeitfenster, statistische Schätzwerte oder Machine-Learning-Vorhersagen.

Die drei in der Arbeitsmappe verfügbaren Schwellenwerte für Optimierungspotenziale werden nicht zur Filterung des Leistungsberichts verwendet.

Technische Einstellungen zur Unterstützung durch Vergleichsseiten, zu historischen Mindestimpressionen, zur URL-Qualität und zur Seitenklassifizierung verbleiben in `config/config.toml`.

## 19. Beispielinterpretation

Betrachten Sie eine Seite mit folgenden Leistungskennzahlen:

| Kennzahl | Wert |
|---|---:|
| Impressionen | 10.000 |
| Klicks | 200 |
| Beobachtete CTR | 2,0 % |
| Historische Median-CTR | 2,8 % |
| Historisch erwartete CTR | 3,0 % |
| Statistisch erwartete CTR | 3,5 % |
| ML Expected CTR | 3,2 % |
| ML Actual CTR | 2,0 % |
| ML-Impressionsabdeckung | 100 % |

Die aktuelle Leistung der Seite liegt unter allen drei geschätzten Referenz-CTR-Werten.

Ihre Abweichung von der statistischen Referenz beträgt:

```text
2.0% - 3.5% = -1.5 percentage points
```

Ihre Abweichung von der Machine-Learning-Referenz beträgt:

```text
2.0% - 3.2% = -1.2 percentage points
```

Diese Ergebnisse deuten darauf hin, dass eine weiterführende Untersuchung der Seite sinnvoll sein könnte.

Der Leistungsbericht stellt jedoch nicht fest, ob die Seite sämtliche Eignungskriterien für Optimierungspotenziale erfüllt.

Der Bericht zu CTR-Optimierungspotenzialen führt diese zusätzliche Bewertung durch.

## 20. Geschäftliche Anwendungsbereiche

Der CTR-Leistungsbericht unterstützt unter anderem folgende Aktivitäten:

- Überwachung der Suchleistung auf Seitenebene.
- Untersuchung rückläufiger CTR-Werte.
- Identifizierung von Seiten, deren Leistung über historischen Referenzwerten liegt.
- Vergleich der Leistung von Produkt-, Kategorie- und Artikelseiten.
- Untersuchung von Unterschieden zwischen statistischen und Machine-Learning-Schätzungen.
- Prüfung der Verfügbarkeit historischer Evidenz.
- Untersuchung von Seiten, die aus dem Bericht zu Optimierungspotenzialen ausgeschlossen wurden.
- Unterstützung umfassenderer SEO-Leistungsaudits.

Der Bericht stellt analytischen Kontext bereit, anstatt konkrete SEO-Änderungen vorzuschreiben.

## 21. Zusammenhang mit dem Bericht zu CTR-Optimierungspotenzialen

Die beiden Berichte erfüllen sich ergänzende Zwecke.

| Merkmal | CTR-Leistungsbericht | Bericht zu CTR-Optimierungspotenzialen |
|---|---|---|
| Hauptzweck | Untersuchung der Leistung | Identifizierung von Optimierungspotenzialen |
| Primärer Seitenumfang | Alle gültigen evaluierten Seiten | Geeignete Optimierungspotenziale |
| Deskriptive historische Kennzahlen | Umfassend | Unterstützende Analyse |
| Statistische Referenz | Ja | Ja |
| Rollierende historische Schätzung | Ja | Ja |
| Machine-Learning-Schätzung | Ja | Ja |
| Filterung nach Eignungskriterien für Optimierungspotenziale | Nein | Ja |
| Kombinierte Auswahl des niedrigsten Schätzwerts | Nein | Ja |
| Priorisierung nach zusätzlichen Klicks | Nein | Ja |
| Kumulative Abdeckung der Optimierungspotenziale | Nein | Ja |
| Primäre Sortierung | Impressionen | Potenzielle zusätzliche Klicks |

Der CTR-Leistungsbericht stellt einen umfassenderen analytischen Kontext bereit.

Der Bericht zu CTR-Optimierungspotenzialen überführt ausgewählte analytische Schätzwerte in eine handlungsorientierte Priorisierung potenzieller Verbesserungen.

Keiner der beiden Berichte garantiert, dass die geschätzten Verbesserungen tatsächlich erreicht werden.


## 22. Einschränkungen

- CTR-Vergleiche basieren auf Beobachtungen und belegen keine kausalen Zusammenhänge.
- Historische Leistungen sind möglicherweise nicht reproduzierbar.
- Historische Zeitfenster können unterschiedliche Zusammensetzungen von Suchanfragen und Suchbedingungen enthalten.
- Der Abgleich ähnlicher Suchpositionen kontrolliert nicht alle Faktoren, die die CTR beeinflussen.
- Die aggregierte CTR desselben Seitentyps und die gesamte Website-CTR schließen die Zielseite ein.
- Mindestanforderungen an die Anzahl der Vergleichsseiten garantieren keine statistisch zuverlässigen Vergleiche.
- Die im Leistungsbericht dargestellten statistischen Schätzwerte erfüllen nicht zwangsläufig die Evidenzanforderungen für Optimierungspotenziale.
- Machine-Learning-Schätzungen können bestehende Minderleistungen reproduzieren.
- Eine vollständige Impressionsabdeckung garantiert keine Vorhersagegenauigkeit.
- Daten auf Seitenebene bilden die Suchintention auf Ebene einzelner Suchanfragen nicht vollständig ab.
- Merkmale der Suchergebnisse und das Verhalten von Wettbewerbern werden nicht ausdrücklich modelliert.
- Unterschiedliche Aggregationsebenen in der Google Search Console können zu unterschiedlichen Gesamtwerten führen.
- Das erste und letzte Beobachtungsdatum belegen weder Veröffentlichungs- noch Indexierungsdaten.
- Der Bericht misst weder Conversions noch Umsatz oder Gewinn direkt.

Eine Seite, deren Leistung unter einem Referenzwert liegt, sollte in ihrem umfassenderen SEO- und Geschäftskontext untersucht werden.

## 23. Implementierungsreferenz

| Datei | Verantwortlichkeit |
|---|---|
| `run_ctr_performance.py` | Orchestrierung der Leistungsanalyse und Excel-Export |
| `src/analysis/ctr_performance/core.py` | Aggregation auf Seitenebene, historische Zeitfenster und Vergleiche mit ähnlichen Seiten |
| `src/analysis/seo_opportunities/ctr/core.py` | Gemeinsame CTR-Aggregation und statistische Schätzung |
| `src/analysis/seo_opportunities/ctr/url_quality.py` | Filterung anhand der URL-Qualität |
| `src/analysis/machine_learning/prediction.py` | Historische Schätzung und Machine-Learning-Schätzung |
| `run_ctr_ml.py` | Orchestrierung des Machine-Learning-Ablaufs |
| `src/reporting/definitions/ctr_performance.py` | Kanonische Berichtsspalten, Formatierungstypen und Glossar |
| `src/reporting/definitions/performance_localization.py` | Lokalisierte Berichtsdefinitionen, kategoriale Datensätze, Datumswerte und Glossarinhalte |
| `src/presentation/localization.py` | Gemeinsamer Übersetzungsabruf und sprachspezifische Darstellung |
| `src/user_inputs/manager.py` | Einlesen und Validierung der Arbeitsmappeneingaben |
| `config/settings.py` | Überschreibungen der effektiven Konfiguration und gemeinsame Bestimmung der Berichtssprache |
| `src/reporting/exporters/excel.py` | Erstellung der Excel-Arbeitsmappe |
| `src/reporting/styles.py` | Gemeinsame Excel-Formatierung und Berechnung der Spaltenbreiten |
| `config/config.toml` | Analytische Konfiguration |
| `config/reporting.toml` | Berichtskonfiguration |

## 24. Tests

Die Leistungsanalyse und die gemeinsame analytische Infrastruktur werden durch automatisierte Tests abgedeckt.

Zu den relevanten Testbereichen gehören:

- Aggregation auf Seitenebene.
- Konstruktion historischer Zeitfenster.
- Historische Mindestimpressionen.
- Historische Zeitfenster mit vergleichbarer Suchposition.
- Auswahl der Vergleichsseiten.
- Ausschluss der Zielseite.
- Schätzung statistischer Referenzwerte.
- Fehlende Vergleichswerte.
- Integration von Machine-Learning-Vorhersagen.
- Impressionsabdeckung.
- Definitionen der Berichtsspalten.
- Excel-Formatierung.
- Gemeinsame Konfiguration der Berichtssprache.
- Kompatibilität mit älteren Sprachkonfigurationen.
- Überschreibung der Sprachkonfiguration durch Arbeitsmappeneingaben und Rückfall auf die Konfiguration.
- Validierung optionaler Arbeitsmappeneinstellungen.
- Konsistente Weitergabe von Einstellungen bei standardmäßiger und unabhängiger Ausführung.
- Normalisierung und Validierung von Sprachcodes.
- Lokalisierung des Leistungsberichts.
- Lokalisierte Berichtsdefinitionen und kategoriale Werte.
- Lokalisierte Methodik- und Glossarinhalte.
- Erhaltung numerischer Werte und nativer Datumswerte.
- Sprachspezifische Excel-Darstellung.

Zu den speziellen Testdateien für die Lokalisierung gehören:

| Testdatei | Verantwortlichkeit |
|---|---|
| `tests/test_localization.py` | Gemeinsame Lokalisierungsinfrastruktur |
| `tests/test_report_language_config.py` | Sprachkonfiguration, Prioritätsreihenfolge und Validierung |
| `tests/test_performance_localization.py` | Lokalisierung des Leistungsberichts |
| `tests/test_excel_localization.py` | Lokalisierter Excel-Export und Datenerhaltung |
| `tests/test_user_input_overrides.py` | Validierung der Arbeitsmappeneingaben, Priorität der Überschreibungen und Rückfallregeln |
| `tests/test_user_input_integration.py` | Weitergabe der Einstellungen bei standardmäßiger und unabhängiger Ausführung |

Führen Sie die vollständige Testsuite des Projekts mit folgendem Befehl aus:

```bash
python -m pytest -q
```

Beim zuletzt dokumentierten vollständigen Testlauf des Projekts wurden 1.001 bestandene Tests und 7 bestandene Subtests gemeldet.

### 24.1 Validierung der Benutzereingabekonfiguration

Nach der Implementierung der Überschreibungen durch Arbeitsmappeneingaben wurden drei Ausführungen mit demselben realen Datensatz und einem Evaluierungszeitraum von 30 Tagen durchgeführt.

| Einstellung oder Ergebnis | Erster Lauf | Geänderte Einstellungen | Wiederhergestellte Einstellungen |
|---|---:|---:|---:|
| Berichtssprache | `en` | `de` | `en` |
| Mindestanzahl absoluter zusätzlicher Klicks | 25 | 75 | 25 |
| Minimales relatives Klickpotenzial | 0,1 % | 0,3 % | 0,1 % |
| Minimale CTR-Verbesserung | 0,5 Prozentpunkte | 1,5 Prozentpunkte | 0,5 Prozentpunkte |
| Seiten im Leistungsbericht | 2.359 | 2.359 | 2.359 |
| Geeignete Optimierungspotenziale im separaten Bericht zu Optimierungspotenzialen | 82 | 14 | 82 |

Mit den geänderten Einstellungen wurde eine deutschsprachige Arbeitsmappe des Leistungsberichts erstellt, während die Anzahl der Seiten unverändert blieb.

Nach der Wiederherstellung der ursprünglichen Einstellungen bestätigte ein exakter Vergleich der Arbeitsblattnamen und Zellwerte, die mit `data_only=True` eingelesen wurden, dass die Arbeitsmappe des Leistungsberichts mit der ursprünglichen Arbeitsmappe übereinstimmte.

Der erste Lauf wurde nach der Implementierung der Überschreibungsfunktion durchgeführt.

Dieser Vergleich bestätigt die Reproduzierbarkeit bei der Wiederherstellung der Einstellungen, nicht jedoch die Gleichwertigkeit mit einer Softwareversion vor der Änderung.

Er belegt nicht:

- Die binäre Identität der Arbeitsmappen.
- Die Gleichwertigkeit der Formeln oder Formatierungen.
- Die exakte numerische Gleichwertigkeit zwischen der mit geänderten Einstellungen erzeugten deutschen Arbeitsmappe und der ursprünglichen englischen Arbeitsmappe.

Automatisierte Tests überprüfen das Verhalten der Implementierung und nicht die kausale Wirksamkeit von SEO-Empfehlungen.

## 25. Weiterführende Dokumentation

- [Architektur und Datenfluss](ARCHITECTURE_AND_DATA_FLOW.de.md)
- [Bericht zu CTR-Optimierungspotenzialen](CTR_OPPORTUNITIES_REPORT.de.md)
- [Maschinelles Lernen](MACHINE_LEARNING.de.md)
- [Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md)
- [Benutzerhandbuch](USER_GUIDE.de.md)
