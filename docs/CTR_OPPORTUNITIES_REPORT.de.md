
# Bericht zu CTR-Optimierungspotenzialen

[English](CTR_OPPORTUNITIES_REPORT.md) | [فارسی](CTR_OPPORTUNITIES_REPORT.fa.md) | **Deutsch**

## 1. Zweck

Der Bericht zu CTR-Optimierungspotenzialen identifiziert und priorisiert Webseiten, die durch eine Verbesserung ihrer Klickrate (Click-through Rate, CTR) zusätzliche organische Suchklicks erzielen könnten.

Der Bericht hilft SEO-Spezialisten und Digital-Marketing-Teams, vier Fragen zu beantworten:

- Welche Seiten besitzen Potenzial zur Verbesserung der CTR?
- Welche Referenz-CTR kann für jede Seite sinnvoll geschätzt werden?
- Wie viele zusätzliche Klicks könnte jede Seite erhalten?
- Welche Optimierungspotenziale sollten zuerst untersucht werden?

Der Bericht unterstützt datenbasierte Entscheidungen. Er garantiert nicht, dass eine bestimmte SEO-Maßnahme die geschätzte Verbesserung tatsächlich erzielt.

## 2. Eingabedaten

Die Analyse verwendet tägliche Daten der Google Search Console auf Seitenebene.

Der aufbereitete Eingabedatensatz ist:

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
| Average position | Gemeldete durchschnittliche Suchposition |

Die CTR wird aus Klicks und Impressionen berechnet, anstatt einzelne CTR-Werte zu mitteln.

## 3. Evaluierungszeitraum

Der Evaluierungszeitraum wird über `User_Inputs.xlsx` konfiguriert.

Der unterstützte Analysezeitraum liegt zwischen 7 und 90 Tagen.

Das System trennt den ausgewählten Evaluierungszeitraum von den vorhergehenden historischen Daten.

Historische Daten unterstützen statistisches Benchmarking, historische Vergleiche und das Machine-Learning-Training.

Der Evaluierungszeitraum wird nicht als Quelle für Trainingszielwerte des produktiv eingesetzten Machine-Learning-Modells verwendet.

## 4. Aggregation auf Seitenebene

Die täglichen Beobachtungen werden für den ausgewählten Evaluierungszeitraum auf Seitenebene aggregiert.

Gesamtzahl der Impressionen:

```text
Total Impressions = Sum of Daily Impressions
```

Gesamtzahl der Klicks:

```text
Total Clicks = Sum of Daily Clicks
```

Beobachtete CTR:

```text
Observed CTR = Total Clicks / Total Impressions
```

Durchschnittliche Suchposition:

```text
Average Position =
    Sum(Daily Position × Daily Impressions)
    / Total Impressions
```

Die Gewichtung nach Impressionen verhindert, dass Beobachtungen mit wenigen Impressionen einen unverhältnismäßig großen Einfluss auf die aggregierten Kennzahlen haben.

## 5. Klassifizierung von Seitentypen

Seiten werden anhand konfigurierbarer URL-Muster klassifiziert.

Die Standardkonfiguration unterstützt folgende Seitentypen:

| Seitentyp | Standard-URL-Muster |
|---|---|
| Produkt (Product) | `/item/` |
| Kategorie (Category) | `/collection/` |
| Artikel (Article) | `/blog/` |
| Sonstige (Other) | URLs ohne Übereinstimmung |

Die Klassifizierung von Seitentypen ist wichtig, da unterschiedliche Seitentypen selbst bei ähnlichen Suchpositionen ein unterschiedliches CTR-Verhalten aufweisen können.

Die URL-Muster werden in folgender Datei konfiguriert:

```text
config/config.toml
```

Benutzer sollten diese Muster an die Struktur ihrer eigenen Website anpassen.

Diagnostische Prüfungen der URL-Qualität helfen außerdem dabei, verdächtige oder inkonsistente URL-Varianten zu identifizieren.

Diagnosen anhand kanonischer URL-Schlüssel (Canonical Keys) führen separate Seitendatensätze nicht automatisch zusammen.

## 6. Methoden zur CTR-Schätzung

SEO Insight kombiniert drei sich ergänzende analytische Methoden.

Jede Methode schätzt die Referenz-CTR aus einer anderen Perspektive.

| Methode | Referenzgrundlage |
|---|---|
| Statistisch (Statistical) | Vergleichbare Seiten und Suchpositionen |
| Historisch (Historical) | Jüngste historische CTR-Leistung |
| Maschinelles Lernen (Machine Learning) | Zusammenhänge zwischen Seitenmerkmalen und CTR |

Jede Methode wird unabhängig bewertet, bevor ihre Schätzung zur endgültigen Auswahl von Optimierungspotenzialen beitragen kann.

### 6.1 Statistische Methode

Die statistische Methode schätzt die Referenz-CTR anhand historischer Leistungsdaten vergleichbarer Seiten der Website.

Die Zielseite wird aus ihrem eigenen Vergleichsbenchmark ausgeschlossen.

Seiten mit ähnlichen durchschnittlichen Suchpositionen erhalten durch eine gaußsche Kerngewichtung (Gaussian Kernel Weighting) einen größeren Einfluss.

Das Gewicht einer Vergleichsseite kombiniert die Ähnlichkeit der Suchposition und die Anzahl historischer Impressionen.

```text
Position Distance =
    (Peer Position - Target Position) / Bandwidth

Kernel Weight =
    exp(-0.5 × Position Distance²)

Peer Weight =
    Kernel Weight × Peer Impressions
```

Die Referenz-CTR wird wie folgt berechnet:

```text
Statistical Expected CTR =
    Sum(Peer Weight × Peer CTR)
    / Sum(Peer Weight)
```

Die Bandbreite (Bandwidth) bestimmt, wie stark Unterschiede in der Suchposition die Gewichte der Vergleichsseiten beeinflussen.

Die Methode schätzt ihren Referenzwert anhand websitespezifischer Daten, anstatt sich auf eine allgemeingültige externe CTR-Kurve zu stützen.

#### Seitentypspezifische Benchmarks

Für Produkt-, Kategorie- und Artikelseiten versucht das System, Vergleichsseiten desselben Seitentyps zu verwenden.

Ein breiterer Vergleichsbenchmark wird beibehalten, wenn der spezialisierte Benchmark keine ausreichende effektive Evidenz aus Vergleichsseiten oder keine gültige untere Unsicherheitsgrenze liefert.

#### Effektive Stichprobengröße der Vergleichsseiten

Die effektive Stichprobengröße der Vergleichsseiten misst, wie breit die Benchmark-Gewichte über die Vergleichsseiten verteilt sind.

```text
Effective Peer Sample Size =
    Sum(Peer Weights)² / Sum(Peer Weights²)
```

Eine große Anzahl verfügbarer Vergleichsseiten bedeutet nicht zwangsläufig, dass der Benchmark zuverlässig ist, wenn sich der größte Teil des Gewichts auf wenige Seiten konzentriert.

Die standardmäßige effektive Mindeststichprobengröße der Vergleichsseiten beträgt 3,0.

#### Statistische Evidenz

Die statistische Methode verwendet:

- Wilson-Score-Konfidenzintervalle für die beobachtete CTR.
- Approximative Unsicherheitsgrenzen des Benchmarks.
- Seitentypspezifische Anforderungen an die Anzahl der Impressionen.
- Anforderungen an die effektive Stichprobengröße der Vergleichsseiten.

Als Evidenz für eine unterdurchschnittliche Leistung muss die obere Grenze der beobachteten CTR unterhalb der unteren Benchmark-Grenze liegen. Zusätzlich müssen die geltenden Anforderungen an die Anzahl der Impressionen erfüllt sein.

Diese konservative Regel hilft dabei, den Einfluss verrauschter Beobachtungen zu reduzieren.

Die Regel zur statistischen Evidenz ist ein operatives Auswahlkriterium und weder ein Nachweis einer kausalen Verbesserung noch eine formal kalibrierte Garantie.

### 6.2 Historische Methode

Die historische Methode schätzt die CTR anhand der jüngsten historischen Leistung jeder Seite.

Für jede tägliche Beobachtung berechnet das System die nach Impressionen gewichtete CTR der vorhergehenden 84 Kalendertage.

```text
Historical CTR =
    Historical Clicks / Historical Impressions
```

Die aktuelle Beobachtung wird aus ihrer eigenen historischen Referenz ausgeschlossen.

Wenn keine seitenspezifische historische CTR verfügbar ist, verwendet das System eine breitere Referenz auf Grundlage der historischen CTR des entsprechenden Seitentyps.

Eine globale historische Referenz steht zur Verfügung, wenn die seitentypspezifische Referenz nicht berechnet werden kann.

Die täglichen historischen CTR-Schätzungen werden unter Verwendung der Impressionen des Evaluierungszeitraums als Gewichte aggregiert.

```text
Historical Expected CTR =
    Sum(Daily Historical CTR × Daily Impressions)
    / Sum(Daily Impressions)
```

Diese Methode hilft dabei, Seiten zu identifizieren, deren aktuelle CTR unter ihrer jüngsten historischen Leistung liegt.

Historische Leistungen sind nicht zwangsläufig reproduzierbar, da sich Suchnachfrage, Zusammensetzung der Suchanfragen, Wettbewerb und Merkmale der Suchergebnisse im Laufe der Zeit verändern können.

### 6.3 Machine-Learning-Methode

Die Machine-Learning-Methode schätzt die CTR anhand von Zusammenhängen, die aus historischen Beobachtungen der Website gelernt wurden.

Das ausgewählte Produktivmodell ist:

```text
HistGradientBoostingRegressor
```

Das Modell verwendet tägliche Beobachtungen auf Seitenebene.

Zu seinen Eingabemerkmalen gehören:

- Tägliche Impressionen
- Durchschnittliche Suchposition
- Seitentyp
- Kalendermerkmale
- Historische CTR
- Historische Impressionen
- Historische durchschnittliche Suchposition
- Historische Aktivität

Historische Merkmale werden anhand rollierender Zeitfenster von 28, 84, 182 und 364 Kalendertagen berechnet.

Das Modell wird anhand von Beobachtungen trainiert, die vor dem ausgewählten Evaluierungszeitraum liegen.

Das ausgewählte produktive Trainingsszenario verwendet eine moderate Filterung anhand der Impressionen und verzichtet bei der Modellanpassung auf eine impressionsbasierte Gewichtung der Trainingsbeispiele.

Die täglichen CTR-Vorhersagen werden auf Seitenebene aggregiert, wobei die Impressionen als Gewichte verwendet werden.

```text
ML Expected CTR =
    Sum(Daily Predicted CTR × Daily Impressions)
    / Sum(Daily Impressions)
```

Machine-Learning-Vorhersagen stellen eine geschätzte CTR unter den beobachteten Bedingungen dar und nicht den kausalen Effekt einer SEO-Optimierung.

Die detaillierte Modellentwicklung und Modellevaluierung sind in der Dokumentation [Maschinelles Lernen](MACHINE_LEARNING.de.md) beschrieben.

## 7. CTR-Differenz und potenzielle zusätzliche Klicks

Für jede analytische Methode berechnet das System die Differenz zwischen der erwarteten und der beobachteten CTR.

```text
CTR Gap = Expected CTR - Observed CTR
```

Die potenziellen zusätzlichen Klicks werden wie folgt berechnet:

```text
Potential Additional Clicks =
    Impressions × Expected CTR - Actual Clicks
```

Wenn die beobachtete CTR der Anzahl der Klicks geteilt durch die Anzahl der Impressionen entspricht, ist dies gleichbedeutend mit:

```text
Potential Additional Clicks =
    Impressions × CTR Gap
```

CTR-Werte werden in diesen Berechnungen als Dezimalanteile dargestellt.

### Beispiel

Betrachten wir eine Seite mit folgenden Leistungskennzahlen:

| Kennzahl | Wert |
|---|---:|
| Impressionen | 10.000 |
| Tatsächliche Klicks | 200 |
| Beobachtete CTR | 2,0 % |
| Erwartete CTR | 3,5 % |
| CTR-Differenz | 1,5 Prozentpunkte |
| Potenzielle zusätzliche Klicks | 150 |

Die geschätzten zusätzlichen Klicks setzen voraus, dass die Anzahl der Impressionen unverändert bleibt.

## 8. Eignungskriterien für Optimierungspotenziale

Eine niedrige beobachtete CTR allein reicht nicht aus, um ein wertvolles Optimierungspotenzial zu identifizieren.

Jede Schätzmethode muss unabhängig sowohl die gemeinsamen Eignungskriterien als auch ihre eigenen methodenspezifischen Anforderungen erfüllen.

### 8.1 Gemeinsame Eignungskriterien

Die aktuellen Standardanforderungen sind:

| Kriterium | Anforderung |
|---|---|
| Beobachtete CTR | Gültiger Wert zwischen 0 und 1 |
| Erwartete CTR | Gültiger Wert zwischen 0 und 1 |
| Impressionen | Größer als null |
| Klicks | Zwischen null und der Anzahl der Impressionen |
| Durchschnittliche Suchposition | Zwischen 1 und 15 |
| Erwartete CTR-Verbesserung | Positiv |
| Mindestverbesserung der CTR | 0,5 Prozentpunkte |
| Mindestanzahl zusätzlicher Klicks | Dynamischer seitentypspezifischer Schwellenwert |

Die Mindestverbesserung der CTR kann über den Parameter `minimum_ctr_improvement` in `User_Inputs.xlsx` konfiguriert werden.

Geben Sie für den mitgelieferten Standardwert `0.5%` oder den entsprechenden numerischen Dezimalanteil `0.005` ein.

Zulässige Werte liegen zwischen 0 % und 100 %, einschließlich beider Grenzen.

Eine positive CTR-Differenz ist weiterhin erforderlich, auch wenn dieser Schwellenwert null beträgt.

Dieser Schwellenwert stellt eine absolute CTR-Differenz von 0,5 Prozentpunkten dar und keine relative Verbesserung von 0,5 %.

### 8.2 Dynamisches Mindestklickpotenzial

Das erforderliche Mindestpotenzial zusätzlicher Klicks wird für jeden Seitentyp separat berechnet.

```text
Minimum Potential Clicks =
    Max(
        Absolute Threshold,
        Ceiling(Page-Type Total Clicks × Relative Threshold)
    )
```

Die mitgelieferte Benutzerarbeitsmappe enthält folgende Standardwerte:

| Parameter | Excel-Wert | Numerischer Wert |
|---|---:|---:|
| `minimum_potential_clicks_ratio` | 0.1% | 0.001 |
| `minimum_potential_clicks_absolute` | 25 | 25 |

Der relative Schwellenwert muss größer als 0 % und darf nicht größer als 100 % sein.

Der absolute Schwellenwert muss eine positive Ganzzahl sein.

Beide Parameter können in `User_Inputs.xlsx` konfiguriert werden.

Der relative Schwellenwert entspricht 0,1 % der tatsächlichen Klicks, die alle analysierten Seiten des entsprechenden Seitentyps während des Evaluierungszeitraums erhalten haben.

Der absolute Schwellenwert verhindert, dass Optimierungspotenziale mit sehr geringen geschätzten zusätzlichen Klicks ausgewählt werden.

#### Beispiel

| Seitentyp | Gesamtklicks | Relativer Schwellenwert | Effektiver Mindestwert |
|---|---:|---:|---:|
| Artikel | 27.598 | 28 | 28 |
| Kategorie | 4.706 | 5 | 25 |
| Produkt | 236 | 1 | 25 |
| Sonstige | 2.119 | 3 | 25 |

Die Schwellenwerte sind operative Einstellungen zur Priorisierung.

Sie stellen weder allgemeingültige SEO-Standards noch unabhängig validierte Maßstäbe für den wirtschaftlichen Wert dar.

### 8.3 Methodenspezifische Anforderungen

| Anforderung | Statistisch | Historisch | Maschinelles Lernen |
|---|---|---|---|
| Gemeinsame Eignungskriterien | Ja | Ja | Ja |
| Statistische Evidenz für die CTR-Differenz | Ja | Nein | Nein |
| Effektive Mindeststichprobengröße der Vergleichsseiten | Ja | Nein | Nein |
| Vollständige Impressionsabdeckung | Nicht anwendbar | Ja | Ja |

Eine vollständige Impressionsabdeckung bedeutet, dass die Referenzschätzungen sämtliche Impressionen abdecken, die im ausgewerteten Ergebnis auf Seitenebene enthalten sind.

Sie bedeutet nicht, dass die Schätzung vollkommen genau ist.

Historische und Machine-Learning-basierte Optimierungspotenziale müssen das Kriterium der statistischen Evidenz für die CTR-Differenz der statistischen Methode nicht erfüllen.

Dadurch kann jede Methode unabhängig Optimierungspotenziale identifizieren.


## 9. Kombination der drei Methoden

Das System bewertet zunächst jede Schätzmethode unabhängig.

Schätzungen, die nicht alle geltenden Eignungskriterien erfüllen, werden von der endgültigen Auswahl ausgeschlossen.

Wenn mehrere Methoden ein geeignetes Optimierungspotenzial für dieselbe Seite identifizieren, wählt das System die niedrigste geeignete erwartete CTR aus.

```text
Final Expected CTR =
    Minimum of Eligible Expected CTR Estimates
```

Die ausgewählte Schätzmethode wird im Bericht dokumentiert.

### Beispiel

Angenommen, eine Seite weist folgende Eigenschaften auf:

- 10.000 Impressionen
- 200 Klicks
- Eine beobachtete CTR von 2,0 %
- Eine durchschnittliche Suchposition, die das Eignungskriterium erfüllt
- Ein erforderliches Mindestpotenzial von 25 zusätzlichen Klicks

Die drei Methoden liefern folgende Ergebnisse:

| Methode | Erwartete CTR | Zusätzliche Klicks | Geeignet |
|---|---:|---:|---|
| Statistisch | 4,0 % | 200 | Ja |
| Historisch | 2,2 % | 20 | Nein |
| Maschinelles Lernen | 3,2 % | 120 | Ja |

Die historische Schätzung wird ausgeschlossen, da sie die Anforderungen an die Mindestverbesserung der CTR oder die Mindestanzahl zusätzlicher Klicks nicht erfüllt.

Die endgültige erwartete CTR beträgt 3,2 % und entspricht der Machine-Learning-Schätzung.

Das ausgewählte Potenzial beträgt 120 zusätzliche Klicks.

Dieser Ansatz vermeidet die Auswahl der optimistischsten geeigneten Schätzung und stellt gleichzeitig sicher, dass eine ungeeignete Schätzung ein ansonsten geeignetes Optimierungspotenzial nicht unterdrücken kann.

Die Strategie zur Auswahl des niedrigsten geeigneten Schätzwerts ist eine konservative Priorisierungsheuristik. Sie stellt keine statistische Konfidenzgrenze dar.

## 10. Priorisierung von Optimierungspotenzialen

Alle geeigneten Optimierungspotenziale bleiben im Bericht erhalten.

Die Seiten werden nach der geschätzten Anzahl potenzieller zusätzlicher Klicks in absteigender Reihenfolge sortiert.

Wenn mehrere Seiten dasselbe geschätzte Potenzial aufweisen, dient die URL der Landingpage als deterministisches sekundäres Sortierkriterium.

Der Bericht verwirft Optimierungspotenziale außerhalb eines kumulativen Abdeckungsschwellenwerts von 80 % nicht automatisch.

Stattdessen wird die kumulative Abdeckung bereitgestellt, um eine flexible Ressourcenverteilung zu unterstützen.

```text
Cumulative Coverage =
    Cumulative Potential Additional Clicks
    / Total Potential Additional Clicks
```

### Beispiel

| Priorität | Seite | Potenzielle zusätzliche Klicks | Kumulative Abdeckung |
|---:|---|---:|---:|
| 1 | Seite A | 500 | 50 % |
| 2 | Seite B | 300 | 80 % |
| 3 | Seite C | 150 | 95 % |
| 4 | Seite D | 50 | 100 % |

Alle vier Seiten bleiben im Bericht verfügbar.

Ein Unternehmen mit begrenzten Ressourcen kann zunächst nur die ersten beiden Seiten untersuchen, die zusammen 80 % des geschätzten Klickpotenzials repräsentieren.

## 11. Berichtsausgaben

Die Analyse unterstützt Excel- und CSV-Ausgaben.

Die analytische Excel-Arbeitsmappe unterstützt Englisch, Persisch und Deutsch.

Die in diesem Dokument verwendeten Arbeitsblattnamen, Spaltentitel und Kategoriebezeichnungen beziehen sich auf den englischen Bericht. Bei Auswahl einer anderen unterstützten Sprache werden die entsprechenden lokalisierten Bezeichnungen angezeigt.

Die CSV-Ausgabe bleibt sprachunabhängig.

```text
reports/seo_opportunities/
├── ctr_opportunities.xlsx
└── ctr_opportunities.csv
```

Die erzeugten Ausgaben hängen von den in `User_Inputs.xlsx` ausgewählten Exportoptionen ab.

### 11.1 Übersichtsarbeitsblatt (Summary)

Das Arbeitsblatt Summary bietet einen Überblick über:

- Evaluierungszeitraum und historische Zeiträume
- Anzahl der analysierten Seiten
- Aktuelle Suchleistung
- Identifizierte Optimierungspotenziale
- Geschätzte zusätzliche Klicks
- Beispielhafte, um Optimierungspotenziale bereinigte Leistungskennzahlen
- Verteilung der Optimierungspotenziale nach Seitentyp

Die um Optimierungspotenziale angepassten Kennzahlen beschreiben ein hypothetisches Szenario, in dem die geschätzten zusätzlichen Klicks realisiert werden, während die Anzahl der Impressionen unverändert bleibt.

Überschriften der Zusammenfassung, Seitentypbezeichnungen, erläuternde Beschreibungen und Datumsbereiche werden lokalisiert.

Numerische Werte innerhalb übersetzter Texte verwenden sprachspezifische Dezimal- und Tausendertrennzeichen.

Numerische Excel-Zellen behalten ihre numerischen Datentypen bei.

### 11.2 Arbeitsblatt für Optimierungspotenziale (Opportunities)

Das Arbeitsblatt Opportunities enthält alle geeigneten Optimierungspotenziale auf Seitenebene.

| Spalte | Beschreibung |
|---|---|
| Pages | URL der Landingpage |
| Position | Durchschnittliche Suchposition |
| Impressions | Impressionen während des Evaluierungszeitraums |
| Clicks | Klicks während des Evaluierungszeitraums |
| CTR | Beobachtete CTR |
| Expected CTR | Ausgewählte geeignete Referenz-CTR |
| Estimation Method | Methode, die die ausgewählte Schätzung liefert |
| Potential Extra Clicks | Geschätzte zusätzliche Klicks |
| Cumulative Coverage | Kumulierter Anteil am gesamten geschätzten Klickpotenzial |

Seiten-URLs werden als anklickbare Hyperlinks dargestellt.

URL-Zellen behalten in allen unterstützten Sprachen, einschließlich Persisch, ihre Leserichtung von links nach rechts bei.

Spaltentitel und Bezeichnungen der Schätzmethoden werden lokalisiert, ohne die zugrunde liegenden analytischen Feldkennungen oder die ausgewählten Schätzmethoden zu verändern.

CTR-Werte werden in Excel mit einer Dezimalstelle angezeigt.

Potenzielle zusätzliche Klicks werden als Ganzzahlen dargestellt.

Die Rundung für die Darstellung bestimmt weder die analytische Eignung noch die Priorisierung.

### 11.3 Gerätespezifische Arbeitsblätter

Die Arbeitsmappe unterstützt folgende Arbeitsblätter:

- Mobile Opportunities
- Desktop Opportunities

Gerätespezifische Optimierungspotenziale erfordern kompatible Eingabedaten auf Geräteebene.

Diese Analysen verwenden den separaten statistischen Workflow zur Identifizierung von Optimierungspotenzialen anstelle der kombinierten Auswahl auf Seitenebene anhand der drei Methoden.

Die drei durch den Benutzer konfigurierbaren Schwellenwerte für die kombinierte Eignungsprüfung steuern diesen unabhängigen gerätespezifischen Workflow nicht.

Der standardmäßige Einstiegspunkt der Anwendung stellt keine separaten gerätespezifischen Dateien bereit.

Daher können diese Arbeitsblätter keine identifizierten Optimierungspotenziale enthalten.

Wenn keine Daten auf Geräteebene verfügbar sind oder keine geeigneten Optimierungspotenziale identifiziert werden, zeigt das Arbeitsblatt eine entsprechende lokalisierte Meldung an.

Die Meldungszelle erstreckt sich über die gesamte Tabellenbreite, um die Lesbarkeit zu verbessern.

Leere gerätespezifische Arbeitsblätter bedeuten nicht, dass die Website kein gerätespezifisches Optimierungspotenzial besitzt.

### 11.4 Methodik und Glossar (Methodology & Glossary)

Dieses Arbeitsblatt erläutert die Berichtsterminologie, analytische Annahmen und die Interpretation der Ergebnisse.

Abschnittsüberschriften, Kennzahlennamen, Definitionen und methodische Beschreibungen werden lokalisiert.

Lange Bezeichnungen und Beschreibungen unterstützen Textumbrüche und geschätzte Zeilenhöhen, um die Lesbarkeit in verschiedenen Sprachen zu verbessern.

Externe CTR-Referenzen werden, sofern enthalten, ausschließlich zur Einordnung bereitgestellt.

Sie werden weder zur Berechnung der ausgewählten erwarteten CTR noch zur kombinierten Eignungsprüfung von Optimierungspotenzialen verwendet.

### 11.5 CSV-Ausgabe

Die CSV-Ausgabe enthält die vollständigen analytischen Ergebnisse auf Seitenebene, einschließlich der Seiten, die nicht als Optimierungspotenziale eingestuft werden.

Sie enthält zusätzliche diagnostische Felder, beispielsweise:

- Statistisch erwartete CTR
- Historisch erwartete CTR
- Durch maschinelles Lernen erwartete CTR
- Statistische Evidenz
- Effektive Stichprobengröße der Vergleichsseiten
- Impressionsabdeckung
- Methodenspezifische Eignung
- Schwellenwert für das Mindestklickpotenzial
- Mindestverbesserung der CTR
- Kombinierte Eignung
- Ausgewählte Schätzmethode

Die CSV-Ausgabe ist für technische Untersuchungen, Validierung und weiterführende Analysen vorgesehen.

### 11.6 Mehrsprachige Excel-Darstellung

Legen Sie `report_language` im Arbeitsblatt `Input Parameters` von `User_Inputs.xlsx` fest.

Ein gültiger, nicht leerer Wert hat Vorrang vor der Entwicklerkonfiguration. Ein leerer oder fehlender Wert verwendet den konfigurierten Ersatzwert.

Die Arbeitsmappe unterstützt folgende Darstellungseinstellungen:

| Sprache | Code | Arbeitsblattrichtung | Datumsformat |
|---|---|---|---|
| Englisch | `en` | Links nach rechts | YYYY-MM-DD |
| Persisch | `fa` | Rechts nach links | YYYY/MM/DD |
| Deutsch | `de` | Links nach rechts | DD.MM.YYYY |

Alle unterstützten Sprachen verwenden gregorianische Datumsangaben.

Die ausgewählte Berichtssprache beeinflusst:

- Arbeitsblattnamen.
- Spaltentitel.
- Überschriften und Beschreibungen der Zusammenfassung.
- Seitentypbezeichnungen.
- Bezeichnungen der Schätzmethoden.
- Inhalte der Methodik und des Glossars.
- Darstellung von Datumsbereichen.
- Meldungen bei leeren Berichten.
- Arbeitsblattrichtung und Textausrichtung.

Die ausgewählte Sprache beeinflusst folgende Aspekte nicht:

- CTR-Schätzung.
- Statistische Evidenz.
- Berechnung historischer Referenzwerte.
- Machine-Learning-Vorhersagen.
- Eignung von Optimierungspotenzialen.
- Ausgewählte Schätzmethoden.
- Reihenfolge der Optimierungspotenziale.
- Kumulative Abdeckung.
- Geschätzte zusätzliche Klicks.
- Ziele der Hyperlinks.

Native numerische Excel-Zellen behalten ihre numerischen Datentypen bei.

Excel kann Dezimal- und Tausendertrennzeichen entsprechend seinen Regionaleinstellungen anzeigen.

 Ausgabedateinamen, CSV-Schemata, Konfigurationsschlüssel und Terminalmeldungen werden nicht lokalisiert.

Weitere Implementierungsdetails finden Sie in der Dokumentation [Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md).

## 12. Fallstudie

Das System wurde auf einen anonymisierten realen E-Commerce-Datensatz angewendet.

Der vollständige Entwicklungsdatensatz umfasste ungefähr:

| Kennzahl | Wert |
|---|---:|
| Datenzeitraum | Juni 2025 bis September 2026 |
| Webseiten | Über 8.000 |
| Impressionen | Über 15 Millionen |
| Klicks | Über 417.000 |

Für den Evaluierungszeitraum September 2026 lieferte das System unter Verwendung der mitgelieferten Standardschwellenwerte für Optimierungspotenziale folgende Ergebnisse:

| Kennzahl | Ergebnis |
|---|---:|
| Analysierte Seiten | 2.359 |
| Identifizierte Optimierungspotenziale | 82 |
| Gesamte Impressionen | 1.078.342 |
| Aktuelle Klicks | 34.659 |
| Geschätzte zusätzliche Klicks | Ungefähr 4.946 |
| Hypothetische Gesamtklicks | Ungefähr 39.605 |
| Aktuelle aggregierte CTR | 3,2 % |
| Hypothetische CTR bei Realisierung der Optimierungspotenziale | 3,7 % |
| Geschätztes relatives Klickwachstum | 14,3 % |

Die aggregierten Kennzahlen werden aus dem Datensatz auf Seitenebene berechnet und können von den Gesamtwerten der Google Search Console auf Property-Ebene abweichen.

Diese Ergebnisse stellen geschätztes Optimierungspotenzial dar und kein gemessenes Wachstum nach einer SEO-Maßnahme.

Die ursprüngliche Identität der Website und geschäftlich sensible Quelldaten sind nicht Bestandteil der öffentlichen Fallstudie.

### 12.1 Validierung mehrsprachiger Berichte

Die Excel-Arbeitsmappe für CTR-Optimierungspotenziale wurde mit identischen Eingabedaten und analytischen Einstellungen auf Englisch, Persisch und Deutsch erstellt.

Jede Arbeitsmappe enthielt fünf Arbeitsblätter.

Die englische Arbeitsmappe wurde unabhängig mit der persischen und der deutschen Arbeitsmappe verglichen.

| Validierungskennzahl | Ergebnis |
|---|---:|
| Unterstützte Sprachen | 3 |
| Erstellte Arbeitsmappen für Optimierungspotenziale | 3 |
| Arbeitsblattvergleiche | 10 |
| Erfolgreiche Arbeitsblattvergleiche | 10 |
| Festgestellte Abweichungen | 0 |

Alle drei Sprachen lieferten folgende Ergebnisse:

| Analytische Kennzahl | Ergebnis |
|---|---:|
| Analysierte Seiten | 2.359 |
| Geeignete Optimierungspotenziale | 82 |
| Geschätzte zusätzliche Klicks | Ungefähr 4.946 |

Der Vergleich überprüfte numerische Werte innerhalb der konfigurierten Vergleichstoleranz, Arbeitsblattstrukturen, Zelldatentypen, verbundene Zellbereiche, Hyperlinkziele, ausgewählte Übersetzungen und geltende Formatierungsanforderungen.

Die gerätespezifischen Arbeitsblätter enthielten im Validierungsdatensatz keine Beobachtungen auf Geräteebene.

Ein automatisierter Vergleich überprüft nicht unabhängig die semantische Korrektheit jeder übersetzten Beschreibung oder die visuelle Lesbarkeit jeder einzelnen Zelle.

### 12.2 Validierung der Benutzereingabekonfiguration

Der aktualisierte Quellcode-Workflow wurde dreimal mit demselben Entwicklungsdatensatz und einem Evaluierungszeitraum von 30 Tagen ausgeführt.

Zwischen den Ausführungen wurden ausschließlich die vier neuen Benutzereingabewerte geändert.

| Kennzahl | Referenzlauf | Geänderte Einstellungen | Wiederhergestellte Standardwerte |
|---|---:|---:|---:|
| Berichtssprache | en | de | en |
| Absoluter Klickschwellenwert | 25 | 75 | 25 |
| Relativer Klickschwellenwert | 0,1 % | 0,3 % | 0,1 % |
| Mindestverbesserung der CTR | 0,5 Prozentpunkte | 1,5 Prozentpunkte | 0,5 Prozentpunkte |
| Analysierte Seiten | 2.359 | 2.359 | 2.359 |
| Geeignete Optimierungspotenziale | 82 | 14 | 82 |
| Geschätzte zusätzliche Klicks | 4.945,78 | 1.881,69 | 4.945,78 |

Die Ausführung mit geänderten Einstellungen behielt die Struktur der diagnostischen CSV-Datei mit 2.359 Zeilen und 49 Spalten bei.

Von den 49 Spalten blieben 38 identisch, während sich 11 Felder zur Eignung, zu Schwellenwerten und zur kombinierten Auswahl änderten.

Die Ausführung nach Wiederherstellung der Standardwerte reproduzierte sämtliche CSV-Werte exakt sowie alle Arbeitsblattnamen und Zellwerte in beiden analytischen Excel-Arbeitsmappen.

Dieser Vergleich demonstriert die Reproduzierbarkeit des aktualisierten Workflows und die erwartete Reaktion auf die kombinierte Änderung der Einstellungen.

Es handelt sich dabei weder um einen Vergleich mit einer ausführbaren Programmversion vor der Änderung noch um einen binären Vergleich oder einen Formatierungsvergleich der Excel-Dateien oder um einen Nachweis tatsächlicher SEO-Verbesserungen.

Eingabedaten auf Geräteebene waren nicht Bestandteil dieser Validierung.


## 13. Geschäftliche Interpretation

Der Bericht hilft Unternehmen dabei, ihre Optimierungsmaßnahmen auf Seiten mit einem größeren geschätzten Potenzial für Traffic-Wachstum zu konzentrieren.

Mögliche weiterführende Maßnahmen umfassen:

- Überprüfung von Seitentiteln und Meta-Beschreibungen.
- Untersuchung der Übereinstimmung mit der Suchintention.
- Analyse konkurrierender Suchergebnisse.
- Verbesserung der Relevanz von Seiteninhalten.
- Überprüfung strukturierter Daten und der Darstellung in Suchergebnissen.
- Untersuchung von Veränderungen der Suchpositionen und der Zusammensetzung der Suchanfragen.

Der Bericht identifiziert Seiten, bei denen eine weiterführende Untersuchung sinnvoll sein könnte. Er bestimmt nicht automatisch, welche konkrete Optimierungsmaßnahme durchgeführt werden sollte.

Das geschätzte Klickwachstum sollte nicht unmittelbar als Wachstum der Conversions, des Umsatzes oder des Gewinns interpretiert werden.

## 14. Einschränkungen

- CTR-Schätzungen basieren auf Beobachtungsdaten.
- Geschätzte zusätzliche Klicks sind nicht garantiert.
- Bei der Berechnung des zusätzlichen Klickpotenzials geht die Analyse von einer unveränderten Anzahl an Impressionen aus.
- Daten auf Seitenebene erfassen die Suchintention auf Ebene einzelner Suchanfragen nicht vollständig.
- Merkmale der Suchergebnisse, Markenbekanntheit und Wettbewerbsbedingungen werden nicht ausdrücklich modelliert.
- Historische Leistungen sind möglicherweise nicht reproduzierbar.
- Machine-Learning-Schätzungen können bestehende unterdurchschnittliche Leistungen in den Trainingsdaten widerspiegeln.
- Statistische Evidenz ist für historische und Machine-Learning-basierte Optimierungspotenziale nicht erforderlich.
- Eine vollständige Impressionsabdeckung belegt nicht die Genauigkeit der Vorhersagen.
- Eignungsschwellenwerte können kleinere, aber wirtschaftlich wertvolle Optimierungspotenziale ausschließen.
- Die aktuelle Priorisierung berücksichtigt Conversion-Raten, Umsatz, Gewinn oder Optimierungskosten nicht unmittelbar.
- Die Standardschwellenwerte müssen möglicherweise für Websites mit unterschiedlichem Traffic-Volumen oder unterschiedlichen Geschäftszielen angepasst werden.
- Native numerische Trennzeichen in Excel hängen von den Regionaleinstellungen ab.
- Alle derzeit unterstützten Datumsformate verwenden den gregorianischen Kalender.
- Spaltenbreiten und berichtsspezifische Zeilenhöhen sind Näherungswerte.
- Zusätzliche Sprachen können individuelle Regeln für Leserichtung und Formatierung erfordern.

Die tatsächliche Wirksamkeit von Optimierungsmaßnahmen sollte anhand nachfolgender Leistungsmessungen und angemessen konzipierter Experimente bewertet werden.

## 15. Konfigurationsreferenz

Entwicklereinstellungen und Standardwerte für fehlende Benutzereingaben sind in folgender Datei definiert:

```text
config/config.toml
```

Standardkonfiguration:

```toml
[ctr_opportunities]

minimum_effective_peers = 3.0
minimum_historical_impressions = 10
minimum_potential_clicks_ratio = 0.001
minimum_potential_clicks_absolute = 25
minimum_ctr_improvement = 0.005
preserve_hash_routes = false
```

Die Einstellung für die Mindestanzahl historischer Impressionen gilt für deskriptive historische Vergleichszeiträume innerhalb der statistischen Analyse.

Sie ist von der Methode zur Schätzung der historischen CTR anhand rollierender Zeitfenster getrennt.

Seitentypmuster und Einstellungen zur URL-Qualität werden in den entsprechenden Konfigurationsabschnitten definiert.

Der Evaluierungszeitraum, die Berichts- und Exportauswahl, die Berichtssprache sowie die drei Schwellenwerte für kombinierte Optimierungspotenziale werden über `User_Inputs.xlsx` gesteuert.

Diese Einstellungen befinden sich im Arbeitsblatt `Input Parameters`, wobei die Parameternamen in Spalte A und die Werte in Spalte B stehen.

| Optionaler Benutzerparameter | Mitgelieferter Standardwert | Zulässige Werte |
|---|---|---|
| `report_language` | en | Installierter Sprachcode (en, fa und de werden mitgeliefert) |
| `minimum_potential_clicks_absolute` | 25 | Positive Ganzzahl |
| `minimum_potential_clicks_ratio` | 0.1% | Größer als 0 % bis einschließlich 100 % |
| `minimum_ctr_improvement` | 0.5% | 0 % bis 100 %, einschließlich beider Grenzen |

Ein gültiger, nicht leerer Wert in der Arbeitsmappe hat Vorrang vor dem entsprechenden Konfigurationswert.

Fehlende oder leere optionale Werte greifen auf die Entwicklerkonfiguration zurück. Dadurch bleibt die Kompatibilität mit älteren Arbeitsmappen erhalten, die lediglich sechs Parameter enthalten.

Ungültige, nicht leere Werte führen zu einem Eingabevalidierungsfehler, anstatt stillschweigend auf einen Ersatzwert zurückzugreifen.

Prozentangaben können als Excel-Prozentwerte oder numerische Dezimalanteile eingegeben werden. Beispielsweise entspricht `0.001` einem Wert von `0.1%`.

Die effektive Konfiguration wird im Arbeitsspeicher ermittelt, ohne die TOML-Datei zu verändern.

Die drei Schwellenwerte gelten für die kombinierte Eignungsprüfung von Optimierungspotenzialen auf Seitenebene. Sie gelten nicht für den CTR-Leistungsbericht, das Machine-Learning-Training oder die unabhängige gerätespezifische Analyse.

Andere analytische Einstellungen verbleiben in der Entwicklerkonfiguration.

Dieselben Regeln zur Auflösung von Benutzerüberschreibungen gelten sowohl bei der Ausführung der Hauptanwendung als auch bei der eigenständigen Ausführung des Moduls für Optimierungspotenziale.

### 15.1 Konfiguration der Berichtssprache

Die Berichtssprache wird über `report_language` in `User_Inputs.xlsx` ausgewählt.

Der gemeinsame Berichtsabschnitt in `config/config.toml` stellt den Ersatzwert bereit, wenn der optionale Wert in der Arbeitsmappe fehlt oder leer ist:

```toml
[reporting]
report_language = "en"
```

Unterstützte Sprachcodes:

| Sprache | Konfigurationswert |
|---|---|
| Englisch | `"en"` |
| Persisch | `"fa"` |
| Deutsch | `"de"` |

Englisch ist die Standardsprache.

Die Einstellung gilt für beide analytischen Excel-Berichte, den Bericht zu CTR-Optimierungspotenzialen und den CTR-Leistungsbericht.

Die Berichtssprache ist unabhängig von den analytischen Einstellungen für Optimierungspotenziale.

Die ausgewählte Sprache muss einem installierten Übersetzungskatalog entsprechen.

Die Übersetzungskataloge befinden sich unter:

```text
src/presentation/translations/
```

Zusätzliche Sprachen erfordern vollständige Übersetzungskataloge mit kompatiblen Formatierungsplatzhaltern.

Fehlende Übersetzungsschlüssel werden nicht stillschweigend durch englische Texte ersetzt.

Führen Sie die Anwendung nach einer Änderung der Spracheinstellung erneut aus, um die lokalisierte Arbeitsmappe zu erstellen.

Bestehende Arbeitsmappen werden nicht automatisch übersetzt.

## 16. Implementierungsreferenz

| Datei | Verantwortungsbereich |
|---|---|
| `run_ctr_opportunities.py` | Koordination der Analyse und Erstellung der Ausgaben |
| `src/analysis/seo_opportunities/ctr/core.py` | Statistisches Benchmarking und CTR-Analyse |
| `src/analysis/seo_opportunities/ctr/benchmark.py` | Unterstützung der Benchmark-Referenzen |
| `src/analysis/seo_opportunities/ctr/prioritization.py` | Kombinierte Eignungsprüfung, Auswahl der Schätzwerte und Priorisierung |
| `src/analysis/seo_opportunities/ctr/url_quality.py` | Diagnostische Prüfungen der URL-Qualität |
| `src/analysis/seo_opportunities/ctr/reporting.py` | Aufbereitung und Lokalisierung der Berichtsdaten |
| `src/analysis/machine_learning/prediction.py` | Historische und Machine-Learning-basierte CTR-Schätzung |
| `src/reporting/definitions/ctr_opportunities.py` | Definition der Berichtsspalten |
| `src/reporting/exporters/excel.py` | Erstellung von Excel-Arbeitsmappen |
| `src/presentation/localization.py` | Abruf von Übersetzungen und sprachspezifische Formatierung |
| `src/presentation/translations/` | JSON-Übersetzungskataloge |
| `src/reporting/styles.py` | Sprachabhängige Excel-Formatierung |
| `src/user_inputs/manager.py` | Verarbeitung und Validierung der Arbeitsmappeneingaben |
| `User_Inputs.xlsx` | Benutzerseitige Berichtsauswahl, Berichtssprache und Schwellenwerte für Optimierungspotenziale |
| `config/settings.py` | Ermittlung der effektiven Konfiguration und der gemeinsamen Berichtssprache |
| `config/config.toml` | Analytische Entwicklerkonfiguration und Standardwerte für fehlende Benutzereingaben |
| `config/reporting.toml` | Konfiguration der Berichtsformatierung |

## 17. Weiterführende Dokumentation

- [Architektur und Datenfluss](ARCHITECTURE_AND_DATA_FLOW.de.md)
- [Maschinelles Lernen](MACHINE_LEARNING.de.md)
- [CTR-Leistungsbericht](CTR_PERFORMANCE_REPORT.de.md)
- [Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md)
- [Benutzerhandbuch](USER_GUIDE.de.md)
