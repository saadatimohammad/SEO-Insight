
# SEO Insight

### Datenbasierte Identifikation von SEO-Optimierungspotenzialen durch statistische Analyse und maschinelles Lernen

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas)](https://pandas.pydata.org/)
[![Scikit-learn](https://img.shields.io/badge/Scikit--learn-Machine%20Learning-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Tests](https://img.shields.io/badge/Tests-1001%20Passed-brightgreen)](#automated-tests)

[English](README.md) | [فارسی](README.fa.md) | **Deutsch**

## Überblick

SEO Insight ist eine Python-basierte Analyseanwendung, die Daten aus der Google Search Console in konkrete Optimierungspotenziale zur Verbesserung der organischen Suchleistung umwandelt.

Die Anwendung kombiniert statistische Vergleichsanalysen, historische Leistungsanalysen und maschinelles Lernen, um Webseiten zu identifizieren, die durch eine Verbesserung ihrer Klickrate (Click-Through Rate, CTR) zusätzliche Klicks erzielen könnten.

Anstatt allgemeine CTR-Benchmarks zu verwenden oder Tausende von Webseiten manuell zu überprüfen, nutzt SEO Insight websitespezifische Daten, um Referenzwerte für die CTR zu schätzen, relevante Optimierungspotenziale zu identifizieren und Seiten anhand ihres geschätzten Potenzials für zusätzliche organische Klicks zu priorisieren.

Das Projekt wurde als Data-Science-Abschlussprojekt an der WBS Coding School entwickelt und verbindet praktische SEO-Erfahrung mit Data Engineering, statistischer Analyse, maschinellem Lernen und Softwareentwicklung.

## Die geschäftliche Herausforderung

Viele Webseiten erhalten weniger organische Klicks, als sie potenziell erzielen könnten.

Die manuelle Identifikation dieser Seiten wird mit zunehmender Größe einer Website immer schwieriger.

Herkömmliche Ansätze basieren häufig auf:

- Festen CTR-Schwellenwerten.
- Allgemeinen externen CTR-Benchmarks.
- Manuellen Tabellenanalysen.
- Priorisierung anhand der Impressionen.
- Einzelbewertungen von Webseiten.

Diese Ansätze berücksichtigen möglicherweise Unterschiede zwischen Seitentypen, Rankingpositionen, historischen Leistungsdaten und websitespezifischem Suchverhalten nicht ausreichend.

SEO Insight begegnet dieser Herausforderung mit einem automatisierten und konfigurierbaren Analyseprozess.

## Die Lösung

SEO Insight identifiziert drei sich ergänzende Szenarien zur Verbesserung der CTR.

| Szenario | Analysemethode |
|---|---|
| Eine Seite erhält weniger Klicks als vergleichbare Seiten | Statistische Vergleichsanalyse |
| Eine Seite liegt unter ihrer bisherigen historischen CTR | Historische Analyse |
| Eine Seite liegt unter der anhand ihrer Merkmale geschätzten CTR | Maschinelles Lernen |

Jede Methode schätzt unabhängig eine Referenz-CTR und bewertet das mögliche Verbesserungspotenzial.

Wenn mehrere Methoden für dieselbe Seite ein qualifiziertes Optimierungspotenzial identifizieren, wird der niedrigste qualifizierte Schätzwert ausgewählt, um übermäßig optimistische Schätzungen zu vermeiden.

Anschließend werden alle qualifizierten Optimierungspotenziale anhand der geschätzten zusätzlichen Klicks priorisiert.

## Fallstudie: Eine reale E-Commerce-Website

SEO Insight wurde anhand anonymisierter Google-Search-Console-Daten einer realen E-Commerce-Website entwickelt und evaluiert.

### Entwicklungsdatensatz

| Kennzahl | Wert |
|---|---:|
| Datenzeitraum | Juni 2025 bis September 2026 |
| Eindeutige Webseiten | 8.044 |
| Tägliche Beobachtungen | 606.151 |
| Impressionen | 15.474.295 |
| Organische Klicks | 417.235 |

### Ergebnisse der Potenzialanalyse

Die folgenden Ergebnisse wurden für September 2026 ermittelt.

| Kennzahl | Ergebnis |
|---|---:|
| Analysierte Seiten | 2.359 |
| Identifizierte Optimierungspotenziale | 82 |
| Gesamte Impressionen | 1.078.342 |
| Aktuelle monatliche Klicks | 34.659 |
| Geschätzte zusätzliche monatliche Klicks | 4.946 |
| Beispielhafte potenzielle monatliche Klicks | 39.605 |
| Aktuelle aggregierte CTR | 3,2 % |
| Beispielhafte potenzielle CTR | 3,7 % |
| Geschätzter relativer Klickzuwachs | **14,3 %** |

Diese Ergebnisse deuten darauf hin, dass eine relativ kleine Teilmenge der Webseiten ein erhebliches Potenzial zur Verbesserung des organischen Traffics aufweisen kann.

Der geschätzte Zuwachs stellt ein analytisches Potenzialszenario dar und keinen gemessenen Trafficzuwachs nach der Umsetzung einer SEO-Maßnahme.

Die Berechnungen setzen unveränderte Impressionen voraus.

Die aggregierten Kennzahlen basieren auf Daten auf Seitenebene und können von den Gesamtwerten auf Property-Ebene in der Google Search Console abweichen.

## Hauptfunktionen

### Data Engineering

- Automatisierte Verarbeitung von Google-Search-Console-Exporten.
- Blockweises Einlesen von Eingabedateien.
- Datenbereinigung und Standardisierung.
- Validierung der Datenstruktur und numerischer Werte.
- Erkennung von Duplikaten.
- Erstellung von Datenvalidierungsberichten.
- Diagnose der URL-Qualität.
- Konfigurierbare Klassifizierung von Seitentypen.

### Statistische Analyse

- Websitespezifische CTR-Vergleichswerte.
- Gewichtung mittels Gauß-Kernel.
- Impressionsgewichtete Vergleiche ähnlicher Seiten.
- Berücksichtigung ähnlicher Rankingpositionen.
- Seitentypspezifische Referenzmodelle.
- Berechnung der effektiven Stichprobengröße vergleichbarer Seiten.
- Wilson-Konfidenzintervalle.
- Prüfung statistischer Evidenz.

### Historische Analyse

- Historische CTR-Schätzung anhand eines rollierenden 84-Tage-Fensters.
- Impressionsgewichtete historische Kennzahlen.
- Ersatzreferenzen auf Seitentyp- und Website-Ebene.
- Nicht überlappende historische Vergleichszeiträume.
- Historische minimale, mediane und maximale CTR.
- Historische Leistungsvergleiche bei vergleichbaren Rankingpositionen.

### Maschinelles Lernen

- Tägliche Regressionsanalyse auf Seitenebene.
- 22 Eingabemerkmale vor der Kodierung kategorialer Variablen.
- Vier rollierende historische Zeitfenster.
- Chronologische Trainings-, Validierungs- und Testdatensätze.
- Vermeidung zeitlicher Datenlecks.
- Evaluierung von vier Regressionsalgorithmen.
- Drei Szenarien zur Auswahl geeigneter Trainingsdaten.
- Gewichtete und ungewichtete Trainingsexperimente.
- 24 Experimente zur Modellentwicklung.
- Histogram Gradient Boosting als ausgewähltes Produktivmodell.
- Impressionsgewichtete Modellevaluierung.
- Automatisiertes Training des Produktivmodells.

### Identifikation von Optimierungspotenzialen

- Unabhängige Eignungsprüfung für alle drei Schätzmethoden.
- Konfigurierbare Mindestverbesserung der CTR.
- Dynamische seitentypspezifische Mindestschwellenwerte für zusätzliche Klicks.
- Methodenspezifische Anforderungen an Evidenz und Datenabdeckung.
- Konservative Auswahl qualifizierter Referenzschätzungen.
- Berechnung geschätzter zusätzlicher Klicks.
- Priorisierung von Optimierungspotenzialen.
- Kumulierte Abdeckung des Optimierungspotenzials.

### Automatisierte Berichterstellung

- Bericht zu CTR-Optimierungspotenzialen.
- CTR-Leistungsbericht.
- Datenvalidierungsbericht.
- Detaillierte analytische CSV-Ausgaben.
- Anklickbare Hyperlinks zu Webseiten.
- Automatische Anpassung der Excel-Spaltenbreiten.
- Konfigurierbare Berichtsgestaltung.
- Arbeitsblätter mit Methodik und Glossar.
- Excel-basierte Benutzerkonfiguration ohne Änderung des Quellcodes.
- Benutzerdefinierte Berichtssprache und Schwellenwerte für CTR-Optimierungspotenziale.
- Validierte Benutzereingaben mit Rückgriff auf die Entwicklerkonfiguration.
- Mehrsprachige analytische Excel-Berichte auf Englisch, Persisch und Deutsch.
- Sprachabhängige Arbeitsblattausrichtung, Datumsformatierung und Textdarstellung.
- Erweiterbare JSON-basierte Übersetzungskataloge.

## Systemarchitektur

```mermaid
flowchart TD
    A[Google Search Console Data] --> B[Data Preparation and Validation]
    B --> C[Cleaned Page Data]
    B --> D[Data Validation Report]

    C --> E[Statistical Benchmarking]
    C --> F[Historical Analysis]
    C --> G[Machine Learning]

    E --> H[CTR Opportunities Analysis]
    F --> H
    G --> H

    E --> I[CTR Performance Analysis]
    F --> I
    G --> I

    H --> J[Reporting Layer]
    I --> J

    J --> K[CTR Opportunities Report]
    J --> L[CTR Performance Report]
```

Die Anwendung trennt Datenaufbereitung, analytische Berechnungen, maschinelles Lernen, Konfiguration und Berichtsdarstellung in eigenständige Module.

Diese modulare Architektur unterstützt die Wartbarkeit, automatisierte Tests und zukünftige analytische Erweiterungen.

Weitere Informationen:

[Architektur und Datenfluss](docs/ARCHITECTURE_AND_DATA_FLOW.de.md)

## Analytische Methodik

### 1. Statistische Vergleichsanalyse

Die Referenz-CTR wird anhand vergleichbarer Seiten derselben Website geschätzt.

Seiten mit ähnlichen Rankingpositionen erhalten durch die Gewichtung mittels Gauß-Kernel einen größeren Einfluss.

Die historische Anzahl der Impressionen beeinflusst ebenfalls die Gewichtung der Vergleichsseiten.

Die statistische Methode verwendet die effektive Stichprobengröße und Unsicherheitsschätzungen, um zu beurteilen, ob eine relevante CTR-Differenz vorliegt.

### 2. Historische CTR-Schätzung

Die Referenz-CTR wird anhand der jüngeren historischen Leistung der jeweiligen Seite geschätzt.

Die primäre Referenz basiert auf einem rollierenden 84-Tage-Fenster.

Wenn keine seitenspezifische historische CTR verfügbar ist, verwendet das System umfassendere historische Referenzwerte auf Basis des Seitentyps oder der gesamten Website.

### 3. Maschinelles Lernen

Die Machine-Learning-Komponente schätzt die CTR anhand aktueller Suchleistungsmerkmale und historischer Merkmale.

Das ausgewählte Modell ist `HistGradientBoostingRegressor`.

Das Modell lernt Zusammenhänge zwischen der CTR und Merkmalen wie:

- Impressionen.
- Durchschnittliche Suchposition.
- Seitentyp.
- Kalendermerkmale.
- Historische CTR.
- Historische Impressionen.
- Historische Rankingpositionen.
- Historische Seitenaktivität.

Historische Merkmale werden anhand rollierender Zeitfenster von 28, 84, 182 und 364 Tagen berechnet.

Das Modell wird ausschließlich mit Beobachtungen trainiert, die vor dem ausgewählten Evaluierungszeitraum liegen.

### 4. Auswahl von Optimierungspotenzialen

Jede Methode wird unabhängig anhand der jeweils geltenden Eignungskriterien bewertet.

Die geschätzten potenziellen zusätzlichen Klicks werden wie folgt berechnet:

```text
Potential Additional Clicks =
    Impressions × (Expected CTR - Observed CTR)
```

Wenn mehrere Methoden ein qualifiziertes Optimierungspotenzial identifizieren, wird die niedrigste qualifizierte erwartete CTR ausgewählt.

```text
Final Expected CTR =
    Minimum of Eligible Expected CTR Estimates
```

Alle qualifizierten Optimierungspotenziale bleiben erhalten und werden anhand ihres geschätzten Potenzials für zusätzliche Klicks sortiert.

Die kumulierte Abdeckung unterstützt Benutzer bei der Zuweisung ihrer verfügbaren Optimierungsressourcen.

Detaillierte Methodik:

[Bericht zu CTR-Optimierungspotenzialen](docs/CTR_OPPORTUNITIES_REPORT.de.md)

## Entwicklung des Machine-Learning-Modells

Im Rahmen der Modellentwicklung wurden vier Regressionsalgorithmen evaluiert.

| Modell | Zweck |
|---|---|
| Linear Regression | Lineares Basismodell |
| Ridge Regression | Regularisiertes lineares Basismodell |
| Random Forest | Nichtlineares Ensemble aus Entscheidungsbäumen |
| Histogram Gradient Boosting | Effizientes nichtlineares Boosting-Modell |

Das experimentelle Design kombinierte:

- Vier Regressionsalgorithmen.
- Drei Szenarien zur Auswahl geeigneter Trainingsdaten.
- Zwei Strategien zur Gewichtung von Stichproben.

```text
4 Models × 3 Training Scenarios × 2 Weighting Strategies
= 24 Experiments
```

Der Datensatz wurde chronologisch aufgeteilt.

| Datensatz | Zielanteil |
|---|---:|
| Training | 70 % |
| Validierung | 15 % |
| Test | 15 % |

Die primäre Kennzahl für die Modellauswahl war der impressionsgewichtete mittlere absolute Fehler.

### Ausgewähltes Produktivmodell

| Parameter | Konfiguration |
|---|---|
| Algorithmus | Histogram Gradient Boosting |
| Trainingsszenario | Moderate Filterung anhand der Impressionen |
| Stichprobengewichtung | Während des Trainings deaktiviert |
| Historische Zeitfenster | 28, 84, 182, 364 Tage |
| Random State | 42 |

### Abschließende Testevaluierung

Das ausgewählte Modell wurde mit den historischen und statistischen Methoden zur CTR-Schätzung verglichen.

| Kennzahl | Historische Methode | Maschinelles Lernen | Statistische Methode |
|---|---:|---:|---:|
| MAE | 0.018996 | 0.019530 | 0.033090 |
| RMSE | 0.069023 | 0.066102 | 0.074352 |
| Weighted MAE | 0.012867 | **0.012681** | 0.032470 |
| Weighted RMSE | 0.029602 | **0.028556** | 0.053601 |
| R² | 0.120484 | **0.193354** | -0.020577 |

Das Machine-Learning-Modell erzielte den niedrigsten gewichteten MAE im abschließenden Testdatensatz.

Sein gewichteter MAE lag etwa 1,45 % unter dem der historischen Methode und 60,94 % unter dem der statistischen Methode.

Die historische Methode erzielte jedoch einen niedrigeren gewichteten MAE im Validierungsdatensatz sowie einen niedrigeren ungewichteten MAE in beiden Evaluierungsdatensätzen.

Die statistische Methode verfolgt einen anderen analytischen Zweck, indem sie CTR-Referenzwerte auf Basis vergleichbarer Seiten schätzt.

Diese Ergebnisse beschreiben die Qualität der CTR-Schätzung und nicht die Genauigkeit vorhergesagter tatsächlicher SEO-Verbesserungen.

Die statistische Signifikanz der beobachteten Unterschiede wurde nicht nachgewiesen.

Weitere Informationen zum experimentellen Design, zu den Evaluierungsergebnissen und Einschränkungen:

[Maschinelles Lernen](docs/MACHINE_LEARNING.de.md)

## Berichte

### Bericht zu CTR-Optimierungspotenzialen

Dieser Bericht identifiziert und priorisiert qualifizierte Seiten mit geschätztem CTR-Verbesserungspotenzial.

Das primäre Arbeitsblatt für Optimierungspotenziale enthält folgende Spalten:

| Spalte | Beschreibung |
|---|---|
| Pages | URL der Webseite |
| Position | Durchschnittliche Suchposition |
| Impressions | Impressionen in den Suchergebnissen |
| Clicks | Aktuelle organische Klicks |
| CTR | Beobachtete Klickrate |
| Expected CTR | Ausgewählte qualifizierte Referenz-CTR |
| Estimation Method | Methode, die den ausgewählten Schätzwert liefert |
| Potential Extra Clicks | Geschätzte zusätzliche Klicks |
| Cumulative Coverage | Kumulierter Anteil des geschätzten Klickpotenzials |

Die Arbeitsmappe enthält außerdem eine Zusammenfassung, gerätespezifische Arbeitsblätter und eine Dokumentation der Methodik.

Gerätespezifische Arbeitsblätter erfordern separate kompatible Eingabedaten auf Geräteebene.

[Dokumentation des Berichts zu CTR-Optimierungspotenzialen](docs/CTR_OPPORTUNITIES_REPORT.de.md)

### CTR-Leistungsbericht

Dieser Bericht bietet einen umfassenden analytischen Überblick über alle gültigen ausgewerteten Seiten.

Der Bericht enthält 28 analytische Felder, die folgende Bereiche abdecken:

- Aktuelle Suchleistung.
- Historische Leistung.
- Vergleiche nach Seitentyp.
- Vergleiche von Seiten mit ähnlichen Rankingpositionen.
- Statistische Referenz-CTR.
- Historisch erwartete CTR.
- Durch maschinelles Lernen geschätzte CTR.
- CTR-Differenzen.
- Impressionsabdeckung der Machine-Learning-Schätzungen.

Im Gegensatz zum Bericht über CTR-Optimierungspotenziale verwendet der Leistungsbericht keine Eignungsfilter für Optimierungspotenziale.

[Dokumentation des CTR-Leistungsberichts](docs/CTR_PERFORMANCE_REPORT.de.md)

### Datenvalidierungsbericht

Dieser Bericht enthält Informationen über die Qualität der Eingabedaten und die Ergebnisse der Datenverarbeitung.

Er unterstützt Benutzer dabei, ungültige Datensätze, doppelte Beobachtungen, fehlende Werte und andere Probleme der Datenaufbereitung zu untersuchen, bevor sie die analytischen Ergebnisse interpretieren.

## Technologie-Stack

| Technologie | Zweck |
|---|---|
| Python | Anwendungsentwicklung |
| Pandas | Datenverarbeitung und Datenanalyse |
| NumPy | Numerische Berechnungen |
| Scikit-learn | Maschinelles Lernen und Datenvorverarbeitung |
| SciPy | Wissenschaftliche und statistische Berechnungen |
| OpenPyXL | Erstellung von Excel-Berichten |
| Pytest | Automatisierte Tests |
| TOML | Technische Konfiguration |
| Git | Versionskontrolle |
| Google Search Console | Datenquelle |
| Looker Studio | Export der Quelldaten |

## Schnellstart

SEO Insight unterstützt zwei Ausführungsarten:

- Python-basierte Ausführung aus dem Quellcode.
- Portable Windows-Ausführung mit einer paketierten Anwendung.

Die portable Anwendung ist für die Ausführung ohne separate Python-Installation vorgesehen. Das mehrsprachige Windows-Paket muss vor der öffentlichen Veröffentlichung neu erstellt und validiert werden.

Die folgenden Anweisungen beschreiben die Ausführung aus dem Quellcode.

### 1. Projekt beziehen

Klonen Sie das Repository über seine GitHub-HTTPS-URL:

```bash
git clone <repository-url>
```

Alternativ können Sie das ZIP-Archiv des Repositorys herunterladen und entpacken.

Wechseln Sie anschließend in das Hauptverzeichnis des Projekts.

### 2. Virtuelle Umgebung erstellen

Python 3.13 wird empfohlen.

Windows:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux und macOS:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

### 3. Abhängigkeiten installieren

```bash
python -m pip install -r requirements.txt
```

### 4. Eingabedaten vorbereiten

Exportieren Sie tägliche Google-Search-Console-Daten auf Seitenebene.

Der erforderliche Datensatz enthält folgende Felder:

```text
landing_page
date
impressions
clicks
CTR
avg_position
```

Legen Sie kompatible Eingabedateien im folgenden Verzeichnis ab:

```text
data/raw/data_studio/pages/
```

Erstellen Sie das Verzeichnis bei Bedarf.

### 5. Seitentypen konfigurieren

Überprüfen Sie die websitespezifischen URL-Muster in:

```text
config/config.toml
```

Passen Sie die Muster für Produkt-, Kategorie- und Artikelseiten an die Struktur Ihrer Website an.

### 6. Benutzereingaben konfigurieren

Öffnen Sie die folgende Datei im Hauptverzeichnis des Projekts:

```text
User_Inputs.xlsx
```

Verwenden Sie das Arbeitsblatt `Input Parameters`, um die Analyse zu konfigurieren, ohne den Python-Quellcode oder technische Konfigurationsdateien zu ändern.

| Parameter | Standardwert | Beschreibung |
|---|---|---|
| `analysis_period_days` | 30 | Evaluierungszeitraum zwischen 7 und 90 Tagen |
| `run_ctr_opportunities_analysis` | Yes | Analyse der CTR-Optimierungspotenziale aktivieren |
| `run_ctr_performance_analysis` | Yes | CTR-Leistungsanalyse aktivieren |
| `export_ctr_opportunities_excel` | Yes | Excel-Bericht zu CTR-Optimierungspotenzialen exportieren |
| `export_ctr_opportunities_csv` | Yes | Diagnostische CSV-Datei zu CTR-Optimierungspotenzialen exportieren |
| `export_ctr_performance_excel` | Yes | CTR-Leistungsbericht als Excel-Datei exportieren |
| `report_language` | en | Sprache der analytischen Excel-Berichte |
| `minimum_potential_clicks_absolute` | 25 | Mindestanzahl geschätzter zusätzlicher Klicks |
| `minimum_potential_clicks_ratio` | 0.1% | Relativer Mindestschwellenwert für zusätzliche Klicks |
| `minimum_ctr_improvement` | 0.5% | Mindestverbesserung der CTR in Prozentpunkten |

Die vier optionalen Parameter überschreiben die entsprechenden Standardwerte in `config/config.toml`.

Wenn ein optionaler Parameter fehlt oder sein Wert leer ist, verwendet die Anwendung die entsprechende Entwicklerkonfiguration.

Ungültige Benutzereingaben werden mit Validierungsfehlern zurückgewiesen.

Technische Einstellungen, einschließlich Machine-Learning-Parametern, Datenbankkonfiguration, URL-Normalisierung und Seitentypklassifizierung, verbleiben in der Entwicklerkonfiguration.

#### Schwellenwerte für CTR-Optimierungspotenziale

Die Schwellenwerte bestimmen, welche Seiten für die Aufnahme in das primäre Arbeitsblatt für CTR-Optimierungspotenziale qualifiziert sind.

- Der absolute Mindestschwellenwert für zusätzliche Klicks muss eine positive ganze Zahl sein.
- Der relative Mindestschwellenwert muss größer als 0 % sein und darf 100 % nicht überschreiten.
- Die Mindestverbesserung der CTR muss zwischen 0 % und 100 % einschließlich beider Grenzen liegen.

Der effektive Mindestschwellenwert für zusätzliche Klicks entspricht für jeden Seitentyp dem größeren der folgenden Werte:

- Dem konfigurierten absoluten Mindestschwellenwert für zusätzliche Klicks.
- Dem konfigurierten relativen Schwellenwert, angewendet auf die beobachteten Klicks des jeweiligen Seitentyps im Evaluierungszeitraum.

Eine Mindestverbesserung der CTR von 0,5 % entspricht beispielsweise einem absoluten Anstieg um 0,5 Prozentpunkte, etwa von 2 % auf 2,5 %.

Diese Einstellungen beeinflussen die Eignung und Priorisierung von Optimierungspotenzialen, ohne die zugrunde liegenden statistischen, historischen oder Machine-Learning-basierten CTR-Schätzungen zu verändern.

Der CTR-Leistungsbericht verwendet diese Eignungsschwellenwerte nicht. Die separate gerätespezifische Analyse wird durch diese drei Überschreibungen ebenfalls nicht beeinflusst.

### 7. Berichtssprache konfigurieren

Legen Sie den Parameter `report_language` in `User_Inputs.xlsx` fest.

| Sprache | Konfigurationswert | Arbeitsblattausrichtung | Datumsformat |
|---|---|---|---|
| Englisch | `en` | Von links nach rechts | YYYY-MM-DD |
| Persisch | `fa` | Von rechts nach links | YYYY/MM/DD |
| Deutsch | `de` | Von links nach rechts | DD.MM.YYYY |

Englisch ist die Standardsprache.

Die ausgewählte Sprache gilt für beide analytischen Excel-Berichte:

- Bericht zu CTR-Optimierungspotenzialen.
- CTR-Leistungsbericht.

Arbeitsblattnamen, Spaltenüberschriften, Abschnittsüberschriften, kategoriale Bezeichnungen, Methodikbeschreibungen und Berichtsmeldungen werden lokalisiert.

Numerische Werte, analytische Berechnungen, Eignungskriterien für Optimierungspotenziale, Seitenreihenfolge und Hyperlink-Ziele bleiben unabhängig von der ausgewählten Sprache.

Datumswerte entsprechen in allen unterstützten Sprachen dem gregorianischen Kalender. Numerische Excel-Zellen behalten ihren ursprünglichen numerischen Datentyp. Die Darstellung von Dezimal- und Tausendertrennzeichen hängt von den Regionaleinstellungen in Excel ab.

Der Datenvalidierungsbericht, CSV-Schemata, Ausgabedateinamen, Konfigurationsschlüssel und Terminalmeldungen werden nicht lokalisiert.

Weitere Sprachen können durch vollständige Übersetzungskataloge im folgenden Verzeichnis ergänzt werden:

```text
src/presentation/translations/
```

Technische Einzelheiten finden Sie unter [Berichtsarchitektur](docs/REPORTING_ARCHITECTURE.de.md).

Speichern und schließen Sie `User_Inputs.xlsx`, bevor Sie die Anwendung ausführen.

### 8. Anwendung ausführen

```bash
python main.py
```

### 9. Erstellte Berichte überprüfen

```text
reports/
├── data_validation_report.xlsx
├── seo_opportunities/
│   ├── ctr_opportunities.xlsx
│   └── ctr_opportunities.csv
├── ctr_performance/
│   └── ctr_performance_analysis.xlsx
└── ctr_ml/
    └── ctr_ml_analysis.csv
```

Die erzeugten Ausgaben hängen von den ausgewählten Analysen und Exporteinstellungen ab.

Vollständige Installationsanweisungen, Konfigurationsdetails, Anforderungen an Eingabedaten und Hinweise zur Fehlerbehebung finden Sie im:

[Benutzerhandbuch](docs/USER_GUIDE.de.md)

## Projektstruktur

```text
SEO Insight/
├── config/
├── data/
├── docs/
├── reports/
├── src/
│   ├── analysis/
│   │   ├── ctr_performance/
│   │   ├── machine_learning/
│   │   └── seo_opportunities/
│   ├── data/
│   │   ├── preparation/
│   │   └── validation/
│   ├── presentation/
│   │   ├── localization.py
│   │   └── translations/
│   │       ├── en.json
│   │       ├── fa.json
│   │       └── de.json
│   ├── reporting/
│   │   ├── definitions/
│   │   └── exporters/
│   └── user_inputs/
├── tests/
├── main.py
├── run_ctr_ml.py
├── run_ctr_opportunities.py
├── run_ctr_performance.py
├── compare_ctr_methods.py
├── compare_statistical_methods.py
├── User_Inputs.xlsx
├── requirements.txt
├── README.md
├── README.fa.md
└── README.de.md
```

Diese Struktur zeigt die wichtigsten Komponenten der Anwendung.

Private Datenverzeichnisse und generierte analytische Ausgaben sind von der öffentlichen Versionskontrolle ausgeschlossen.

## Dokumentation

| Dokument | Beschreibung |
|---|---|
| [Benutzerhandbuch](docs/USER_GUIDE.de.md) | Installation, Konfiguration, Ausführung und Fehlerbehebung |
| [Architektur und Datenfluss](docs/ARCHITECTURE_AND_DATA_FLOW.de.md) | Systemarchitektur und Verarbeitungsablauf |
| [Bericht zu CTR-Optimierungspotenzialen](docs/CTR_OPPORTUNITIES_REPORT.de.md) | Potenzialschätzung, Eignung und Priorisierung |
| [CTR-Leistungsbericht](docs/CTR_PERFORMANCE_REPORT.de.md) | Leistungskennzahlen und vergleichende Analysen |
| [Maschinelles Lernen](docs/MACHINE_LEARNING.de.md) | Feature Engineering, Experimente, Modellauswahl und Evaluierung |
| [Berichtsarchitektur](docs/REPORTING_ARCHITECTURE.de.md) | Berichtsdefinitionen, Formatierung und Exportinfrastruktur |

<a name="automated-tests"></a>

## Automatisierte Tests

Das Projekt umfasst eine umfangreiche automatisierte Testsuite, die folgende Bereiche abdeckt:

- Datenaufbereitung und Datenvalidierung.
- Statistische CTR-Vergleichsanalysen.
- Historisches Feature Engineering.
- Vermeidung zeitlicher Datenlecks.
- Datenvorverarbeitung für maschinelles Lernen.
- Modelltraining und Modellevaluierung.
- Eignung und Priorisierung von Optimierungspotenzialen.
- Berichterstellung.
- Excel-Formatierung.
- Vollständigkeit der Übersetzungskataloge und Konsistenz der Platzhalter.
- Mehrsprachige Berichterstellung und Arbeitsblattausrichtung.
- Lokalisierte Datumsformate und Erhaltung ursprünglicher Excel-Datentypen.
- Validierung der Konfiguration und Benutzereingaben.
- Excel-basierte Konfigurationsüberschreibungen und deren Vorrang.
- Abwärtskompatibilität mit früheren Arbeitsmappen für Benutzereingaben.
- Rückgriff auf Standardwerte bei fehlenden oder leeren optionalen Parametern.
- Validierung von Prozentwerten, Sprachen und Schwellenwerten.
- Integration der Benutzereinstellungen bei separater und kombinierter Berichtsausführung.
- Erhaltung der Entwicklerkonfiguration bei Überschreibungen durch Benutzer.

Führen Sie die vollständige Testsuite aus:

```bash
python -m pytest -q
```

Zuletzt dokumentierte Testergebnisse:

| Kennzahl | Ergebnis |
|---|---:|
| Erfolgreiche Tests | 1.001 |
| Erfolgreiche Untertests | 7 |
| Fehlgeschlagene Tests | 0 |

### Validierung mehrsprachiger Berichte

Die analytischen Excel-Berichte auf Englisch, Persisch und Deutsch wurden anhand desselben realen Eingabedatensatzes und derselben analytischen Konfiguration erstellt.

| Validierungskennzahl | Ergebnis |
|---|---:|
| Unterstützte Sprachen | 3 |
| Erstellte analytische Arbeitsmappen | 6 |
| Arbeitsblattvergleiche | 14 |
| Festgestellte Abweichungen | 0 |

Der Vergleich überprüfte numerische Werte, native Datumswerte, Zelldatentypen, Arbeitsblattstrukturen, verbundene Zellbereiche, Hyperlink-Ziele, ausgewählte Übersetzungen und geltende Formatierungsanforderungen.

Alle drei Sprachversionen lieferten 2.359 analysierte Seiten, 82 qualifizierte Optimierungspotenziale und ungefähr 4.946 geschätzte zusätzliche Klicks.

Die gerätespezifischen Arbeitsblätter enthielten in diesem Validierungsdatensatz keine Beobachtungen auf Geräteebene. Automatisierte Vergleiche weisen nicht unabhängig die semantische Qualität jeder Übersetzung oder die visuelle Lesbarkeit jeder einzelnen Zelle nach.

### Validierung der Benutzereinstellungen

Die Excel-basierten Konfigurationsüberschreibungen wurden anhand des realen Evaluierungsdatensatzes in drei Anwendungsausführungen validiert.

| Kennzahl | Standardeinstellungen | Geänderte Einstellungen | Wiederhergestellte Einstellungen |
|---|---:|---:|---:|
| Absoluter Mindestschwellenwert für potenzielle Klicks | 25 | 75 | 25 |
| Relativer Mindestschwellenwert für potenzielle Klicks | 0,1 % | 0,3 % | 0,1 % |
| Mindestverbesserung der CTR | 0,5 Prozentpunkte | 1,5 Prozentpunkte | 0,5 Prozentpunkte |
| Analysierte Seiten | 2.359 | 2.359 | 2.359 |
| Qualifizierte Optimierungspotenziale | 82 | 14 | 82 |
| Geschätzte zusätzliche Klicks | 4.945,78 | 1.881,69 | 4.945,78 |
| ML-Impressionsabdeckung | 100 % | 100 % | 100 % |

Die geänderten Schwellenwerte beeinflussten die Eignung und Priorisierung der Optimierungspotenziale, während die zugrunde liegenden analytischen Schätzungen unverändert blieben.

Nach der Wiederherstellung der Standardeinstellungen wurden folgende Vergleiche durchgeführt:

| Validierung | Ergebnis |
|---|---|
| Dimensionen der diagnostischen CSV-Datei | 2.359 Zeilen und 49 Spalten |
| Exakter Vergleich der diagnostischen CSV-Daten | Erfolgreich |
| Arbeitsblattnamen und Zellwerte des Berichts zu CTR-Optimierungspotenzialen | Identisch |
| Arbeitsblattnamen und Zellwerte des CTR-Leistungsberichts | Identisch |

Diese Ergebnisse bestätigen die Reproduzierbarkeit bei Wiederherstellung der ursprünglichen Benutzereinstellungen für den ausgewerteten Datensatz.

Die Vergleiche verwenden die erste Ausführung der aktualisierten Anwendung als Referenz. Die Excel-Vergleiche umfassen Arbeitsblattnamen und Zellwerte, nicht jedoch die vollständige Formatierung der Arbeitsmappen oder die binäre Gleichheit der Dateien.

Automatisierte Tests unterstützen die Zuverlässigkeit der Software und die Überprüfung der korrekten Implementierung.

Sie weisen jedoch nicht unabhängig die kausale Wirksamkeit von SEO-Empfehlungen nach.

## Geschäftlicher Mehrwert

SEO Insight unterstützt Unternehmen dabei, ihre vorhandenen Optimierungsressourcen auf Webseiten mit größerem geschätztem Potenzial zur Verbesserung des organischen Traffics zu konzentrieren.

Mögliche Vorteile sind:

- Reduzierung des manuellen SEO-Analyseaufwands.
- Konsistentere Identifikation von Optimierungspotenzialen.
- Datenbasierte Priorisierung von Optimierungsmaßnahmen.
- Bessere Zuweisung vorhandener Marketingressourcen.
- Verbessertes Verständnis der Suchleistung auf Seitenebene.
- Identifikation von Möglichkeiten zur Gewinnung zusätzlicher organischer Besucher.

Die Anwendung identifiziert Bereiche, in denen weitere SEO-Untersuchungen sinnvoll sein können.

Sie nimmt keine automatischen Änderungen an Webseiten vor und garantiert weder zusätzlichen Traffic noch zusätzliche Conversions oder Umsätze.

## Datenschutz

Das Projekt wurde anhand anonymisierter Leistungsdaten einer realen Website entwickelt.

Das öffentliche Repository enthält keine:

- Ursprünglichen privaten Google-Search-Console-Exporte.
- Privaten verarbeiteten Datensätze.
- Vertraulichen Zuordnungsdaten zur Identifikation der Website.
- Generierten Berichte mit geschäftlich sensiblen Informationen.
- Lokalen Entwicklungsumgebungen.

Benutzer müssen eigene kompatible Datensätze bereitstellen und sicherstellen, dass sie zur Verarbeitung dieser Daten berechtigt sind.

## Einschränkungen

- CTR-Schätzungen basieren auf Beobachtungsdaten und sind nicht kausal.
- Geschätzte zusätzliche Klicks setzen unveränderte Impressionen voraus.
- Die Machine-Learning-Leistung wurde anhand einer einzelnen Website evaluiert.
- Das Modell berücksichtigt weder den Text von Suchanfragen noch die Suchintention ausdrücklich.
- Merkmale der Suchergebnisse und das Verhalten von Wettbewerbern werden nicht ausdrücklich modelliert.
- Historische CTR-Werte sind möglicherweise nicht reproduzierbar.
- Die Vorhersageunsicherheit der Machine-Learning-Schätzungen ist derzeit nicht kalibriert.
- Schwellenwerte für Optimierungspotenziale müssen möglicherweise an unterschiedliche Websites angepasst werden.
- Die aktuelle Priorisierung konzentriert sich auf potenzielle zusätzliche Klicks und nicht auf die Optimierung von Conversions oder Umsätzen.
- Tatsächliche SEO-Verbesserungen müssen nach der Umsetzung von Änderungen evaluiert werden.

## Roadmap

Mögliche zukünftige Erweiterungen umfassen:

- Identifikation von Optimierungspotenzialen auf Suchanfragenebene.
- Erweiterte gerätespezifische Analysen.
- Optimierung der Machine-Learning-Hyperparameter.
- Kalibrierte Vorhersageunsicherheit.
- Evaluierung anhand mehrerer unabhängiger Websites.
- Integration einer MySQL-Datenbank.
- Business-Intelligence-Dashboards.
- Integration von Google Analytics 4.
- Conversion- und Umsatzanalysen.
- Priorisierung von Optimierungspotenzialen anhand ihres geschäftlichen Werts.
- Kontrollierte Evaluierung tatsächlicher SEO-Maßnahmen.

Diese Punkte stellen mögliche zukünftige Entwicklungen dar und sind keine bereits implementierten Funktionen.

## Mitwirkende

| Name | Rolle |
|---|---|
| Mohammad Saadati | Hauptentwickler |
| Aruna Dineshkumar | Projektmitarbeiterin |

Entwickelt als Data-Science-Abschlussprojekt an der WBS Coding School.

## Lizenz

Die Lizenz für die öffentliche Veröffentlichung wird in der Datei `LICENSE` des Repositorys festgelegt.
