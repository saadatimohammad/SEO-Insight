
# Architektur und Datenfluss

[English](ARCHITECTURE_AND_DATA_FLOW.md) | [فارسی](ARCHITECTURE_AND_DATA_FLOW.fa.md) | **Deutsch**

## 1. Überblick

SEO Insight ist eine modulare Python-Anwendung, die Daten aus der Google Search Console in handlungsrelevante Erkenntnisse zur Optimierung der organischen Suchleistung umwandelt.

Das System kombiniert:

- Data Engineering und Datenvalidierung
- Statistische CTR-Benchmarking-Verfahren
- Historische CTR-Analyse
- Machine-Learning-basierte CTR-Schätzung
- Identifikation und Priorisierung von Optimierungspotenzialen
- Automatisierte Berichterstellung

Die Architektur trennt Datenaufbereitung, analytische Berechnungen, maschinelles Lernen, Konfiguration und Berichtsdarstellung voneinander, um Wartbarkeit, Testbarkeit und zukünftige Erweiterungen zu unterstützen.

## 2. Systemarchitektur

```mermaid
flowchart TD
    A[Google Search Console] --> B[Looker-Studio-Exporte]
    B --> C[Rohe Eingabedateien]
    C --> D[Datenaufbereitung und Validierung]
    D --> E[Aufbereitete Seitendaten]
    D --> F[Datenvalidierungsbericht]

    E --> G[Statistische Analyse]
    E --> H[Historische Analyse]
    E --> I[Maschinelles Lernen]

    G --> J[Analyse der CTR-Optimierungspotenziale]
    H --> J
    I --> J

    G --> K[CTR-Leistungsanalyse]
    H --> K
    I --> K

    J --> L[Berichtsschicht]
    K --> L

    L --> M[Bericht zu CTR-Optimierungspotenzialen]
    L --> N[CTR-Leistungsbericht]

    O[Benutzereingaben und Konfiguration] -.-> D
    O -.-> G
    O -.-> H
    O -.-> I
    O -.-> J
    O -.-> K
    O -.-> L
```

## 3. Datenquellen

Die Anwendung verarbeitet Leistungsdaten aus der Google Search Console, die über Looker Studio exportiert wurden.

Die Datenaufbereitungsarchitektur unterstützt drei Datensatztypen:

| Datensatz | Typische Dimensionen | Aufbereitete Datei | Verwendung in aktuellen CTR-Analysen |
|---|---|---|---|
| Website (Site) | Datum, Land, Gerät | `site_clean.csv` | Nein |
| Seiten (Pages) | Landingpage, Datum | `pages_clean.csv` | Ja |
| Suchanfragen (Queries) | Suchanfrage, Datum, Land, Gerät | `queries_clean.csv` | Nein |

Die aktuellen analytischen Workflows arbeiten mit Daten auf Seitenebene.

Die wichtigsten Kennzahlen sind:

- Impressionen (Impressions)
- Klicks (Clicks)
- Klickrate (Click-through Rate, CTR)
- Durchschnittliche Position in den Suchergebnissen (Average Position)

Die CTR wird berechnet, indem die Anzahl der Klicks durch die Anzahl der Impressionen geteilt wird.

Unterschiedliche Aggregationsebenen in der Google Search Console können zu unterschiedlichen Gesamtwerten führen. Datensätze auf Website-, Seiten- und Suchanfragenebene sollten nicht wahllos miteinander kombiniert werden.

## 4. Datenaufbereitungsschicht

Die Datenaufbereitungsschicht wandelt rohe Eingabedateien in standardisierte und validierte Datensätze um.

### Eingabeverzeichnisse

```text
data/raw/data_studio/
├── site/
├── pages/
└── queries/
```

### Verarbeitungsablauf

1. Kompatible Eingabedateien identifizieren.
2. Datensätze in überschaubaren Blöcken laden.
3. Spaltennamen und Datentypen standardisieren.
4. Die Struktur der Datensätze validieren.
5. Fehlende und ungültige Werte verarbeiten.
6. Datumsangaben und numerische Kennzahlen validieren.
7. Doppelte Datensätze über mehrere Eingabedateien hinweg erkennen.
8. Abgelehnte Datensätze gegebenenfalls separieren.
9. Bereinigte Datensätze speichern.
10. Einen Datenvalidierungsbericht erstellen.

Die blockweise Verarbeitung reduziert den Arbeitsspeicherbedarf während des Einlesens der Daten. Nachfolgende analytische Operationen können vollständige aufbereitete Datensätze in den Arbeitsspeicher laden.

### Aufbereitete Datensätze

```text
data/processed/
├── site_clean.csv
├── pages_clean.csv
└── queries_clean.csv
```

Der standardmäßige Anwendungsworkflow aktualisiert ausschließlich `pages_clean.csv`, da die aktuell implementierten CTR-Analysen keine Datensätze auf Website- oder Suchanfragenebene benötigen.

### Hauptkomponenten

| Komponente | Verantwortungsbereich |
|---|---|
| `src/data/schemas.py` | Datensatzschemata |
| `src/data/preparation/combiner.py` | Identifikation von Eingabedateien |
| `src/data/preparation/chunk_loader.py` | Blockweises Laden von Daten |
| `src/data/preparation/data_cleaning.py` | Datenbereinigung und Standardisierung |
| `src/data/preparation/pipeline.py` | Koordination der Datenaufbereitung |
| `src/data/validation/structure_validation.py` | Validierung der Datensatzstruktur |
| `src/data/validation/validation.py` | Datenvalidierung |
| `src/data/validation/validation_report.py` | Erstellung des Validierungsberichts |

## 5. Analytische Architektur

SEO Insight schätzt Referenzwerte für die CTR mithilfe von drei sich ergänzenden analytischen Methoden.

### 5.1 Statistische Analyse

Die statistische Methode schätzt die Referenz-CTR anhand vergleichbarer Seiten der Website.

Die Analyse berücksichtigt:

- Seitentyp
- Durchschnittliche Position in den Suchergebnissen
- Nach Impressionen gewichtete CTR
- Gaußsche Kernglättung (Gaussian Kernel Smoothing)
- Effektive Stichprobengröße vergleichbarer Seiten
- Statistische Evidenz für eine unterdurchschnittliche CTR-Leistung

Seiten mit ähnlichen Rankingpositionen erhalten bei der Schätzung des Referenzwerts ein höheres Gewicht.

Die Zielseite wird aus ihrem eigenen Vergleichsbenchmark ausgeschlossen.

Wilson-Score-Konfidenzintervalle und Schätzungen der Benchmark-Unsicherheit unterstützen die Bewertung von CTR-Differenzen.

Die statistische Methode liefert einen beobachtungsbasierten Referenzwert anhand vergleichbarer Seiten und keinen garantierten Optimierungszielwert.

### 5.2 Historische Analyse

Die historische Methode schätzt die Referenz-CTR anhand der jüngsten Leistung jeder einzelnen Seite.

Die historische CTR wird anhand impressionsgewichteter Beobachtungen innerhalb eines rollierenden Referenzzeitfensters von 84 Tagen berechnet.

Wenn keine seitenspezifische historische CTR verfügbar ist, verwendet die Methode einen Referenzwert für den jeweiligen Seitentyp. Wenn dieser Referenzwert nicht berechnet werden kann, steht ein übergeordneter Referenzwert zur Verfügung.

Historische Merkmale und Referenzwerte schließen die aktuelle Beobachtung aus.

Diese Methode hilft dabei, Seiten zu identifizieren, deren aktuelle CTR unter ihrer jüngsten historischen Leistung liegt.

### 5.3 Maschinelles Lernen

Die Machine-Learning-Methode schätzt die CTR anhand von Zusammenhängen, die aus historischen Website-Daten gelernt wurden.

Das ausgewählte Produktivmodell ist:

`HistGradientBoostingRegressor`

Die Machine-Learning-Pipeline umfasst:

- Aufbereitung täglicher Daten auf Seitenebene
- Entwicklung historischer Merkmale (Feature Engineering)
- Chronologische Aufteilung der Daten
- Filterung des Trainingsdatensatzes anhand von Eignungskriterien
- Vorverarbeitung numerischer Merkmale
- Kodierung kategorialer Merkmale
- Modelltraining
- Modellevaluierung
- Tägliche CTR-Schätzung
- Aggregation der Vorhersagen auf Seitenebene

Historische Merkmale verwenden folgende rollierende Zeitfenster:

| Zeitfenster | Dauer |
|---|---:|
| Kurzfristig | 28 Tage |
| Mittelfristig | 84 Tage |
| Langfristig | 182 Tage |
| Erweitert | 364 Tage |

Bei der Berechnung historischer Merkmale werden ausschließlich Beobachtungen vor dem aktuellen Datum verwendet.

Das Modell wird anhand von Daten trainiert, die vor dem ausgewählten Evaluierungszeitraum liegen.

Tägliche CTR-Vorhersagen werden auf Seitenebene aggregiert, wobei die Impressionen als Gewichte verwendet werden.

Das Modell schätzt die CTR unter den beobachteten Bedingungen. Es prognostiziert nicht den kausalen Effekt einer bestimmten SEO-Maßnahme.

## 6. Identifikation von Optimierungspotenzialen

Die drei analytischen Methoden liefern separate Schätzungen der Referenz-CTR, sofern ausreichend gültige Daten verfügbar sind.

Jede Methode wird unabhängig anhand der jeweils geltenden Eignungskriterien für Optimierungspotenziale bewertet.

Zu diesen Kriterien gehören:

- Gültige Referenz-CTR
- Positive CTR-Verbesserung
- Maximale durchschnittliche Position in den Suchergebnissen
- Mindestverbesserung der CTR
- Mindestpotenzial zusätzlicher Klicks
- Methodenspezifische Anforderungen an statistische Evidenz oder Abdeckung

Die geschätzten potenziellen zusätzlichen Klicks werden wie folgt berechnet:

```text
Potential Additional Clicks =
    Impressions × (Expected CTR - Observed CTR)
```

Die CTR-Werte werden in dieser Berechnung als Dezimalanteile dargestellt.

Wenn mehrere Methoden ein qualifiziertes Optimierungspotenzial für dieselbe Seite identifizieren, wählt das System den niedrigsten qualifizierten Schätzwert aus, um die Abhängigkeit von übermäßig optimistischen Schätzungen zu reduzieren.

Alle identifizierten qualifizierten Optimierungspotenziale bleiben erhalten und werden anhand ihrer geschätzten potenziellen zusätzlichen Klicks priorisiert.

Die kumulierte Abdeckung der Optimierungspotenziale hilft Benutzern dabei, zu bestimmen, welcher Anteil des gesamten geschätzten Potenzials mit den verfügbaren Ressourcen bearbeitet werden kann.

Die drei benutzerkonfigurierbaren Schwellenwerte für die kombinierte Auswahl von Optimierungspotenzialen auf Seitenebene werden aus `User_Inputs.xlsx` ermittelt. Die technische Konfiguration dient als Rückfalloption.

Diese Schwellenwerte verändern weder die zugrunde liegenden CTR-Schätzungen noch den separaten gerätespezifischen statistischen Workflow.

Detaillierte Eignungsregeln und analytische Annahmen sind in der Methodik zur Analyse der CTR-Optimierungspotenziale dokumentiert.

## 7. CTR-Leistungsanalyse

Die CTR-Leistungsanalyse bietet einen umfassenderen Überblick über die organische Suchleistung auf Seitenebene.

Im Gegensatz zum Bericht zu CTR-Optimierungspotenzialen, der sich auf qualifizierte Optimierungsmöglichkeiten konzentriert, unterstützt der Leistungsbericht die Bewertung sowohl leistungsstarker als auch leistungsschwacher Seiten.

Die Analyse kombiniert:

- Aktuelle Kennzahlen des Evaluierungszeitraums
- Historische Leistungsvergleiche
- Statistische Benchmarks vergleichbarer Seiten
- Machine-Learning-basierte CTR-Schätzungen

Diese Trennung ermöglicht es Benutzern, die allgemeine Leistung unabhängig von den Eignungskriterien für Optimierungspotenziale zu untersuchen.

## 8. Ausführungsablauf der Anwendung

Der Haupteinstiegspunkt der Anwendung ist:

```bash
python main.py
```

Die Ausführungsreihenfolge lautet:

1. Benutzereinstellungen aus `User_Inputs.xlsx` laden.
2. Ermitteln, welche analytischen Berichte ausgewählt wurden.
3. Die Anwendung beenden, ohne bestehende Berichte zu verändern, wenn keine Analyse ausgewählt wurde.
4. Den erforderlichen Seitendatensatz aufbereiten.
5. Den Datenvalidierungsbericht erstellen.
6. Das ausgewählte Machine-Learning-Modell trainieren.
7. CTR-Vorhersagen erzeugen und aggregieren.
8. Die Analyse der CTR-Optimierungspotenziale ausführen, sofern sie ausgewählt wurde, und ihre effektive Konfiguration anhand der validierten Benutzereinstellungen und technischen Standardwerte ermitteln.
9. Die CTR-Leistungsanalyse ausführen, sofern sie ausgewählt wurde, und die gemeinsame Berichtssprache anhand derselben Prioritätsregeln ermitteln.
10. Die angeforderten analytischen Berichte exportieren.

Das Machine-Learning-Modell wird während der standardmäßigen Anwendungsausführung einmal trainiert.

Seine Vorhersagen auf Seitenebene werden von beiden analytischen Workflows gemeinsam verwendet, um unnötiges wiederholtes Training und wiederholte Vorhersagen zu vermeiden.

Der Haupteinstiegspunkt übergibt dasselbe validierte `UserSettings`-Objekt an die ausgewählten Ausführungsmodule.

Eigenständig ausgeführte Berichtsmodule laden die Arbeitsmappe, wenn keine Benutzereinstellungen übergeben werden.

### Einstiegspunkte der Anwendung

| Datei | Verantwortungsbereich |
|---|---|
| `main.py` | Zentrale Koordination der Anwendung |
| `run_ctr_ml.py` | Machine-Learning-Training und CTR-Schätzung |
| `run_ctr_opportunities.py` | Analyse und Export von CTR-Optimierungspotenzialen |
| `run_ctr_performance.py` | CTR-Leistungsanalyse und Export |
| `compare_ctr_methods.py` | Vergleichende Evaluierung von CTR-Schätzmethoden |
| `compare_statistical_methods.py` | Evaluierung alternativer statistischer Benchmarks |

Die Vergleichsskripte dienen analytischen Experimenten und Evaluierungen.

Sie sind für die reguläre Berichterstellung nicht erforderlich.


## 9. Berichtsarchitektur

Die Berichtsschicht ist von den analytischen Berechnungen getrennt.

Zu ihren Verantwortungsbereichen gehören:

- Berichtsdefinitionen
- Konfiguration von Spalten und Arbeitsblättern
- Formatierung der numerischen Darstellung
- Prozentformatierung
- URL-Darstellung und Hyperlinks
- Anpassung der Excel-Spaltenbreiten
- Erstellung von Excel-Arbeitsmappen

Die Berichtsschicht stellt analytische Ergebnisse dar, ohne das Machine-Learning-Modell erneut zu trainieren oder die zugrunde liegenden SEO-Schätzungen neu zu berechnen.

### Primäre Ausgabedateien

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

Die Erstellung analytischer Berichte und die Auswahl der unterstützten Exportoptionen hängen von der Benutzerkonfiguration ab.

Die Excel-Berichte stellen formatierte Ausgaben für geschäftliche Anwender bereit, während CSV-Ausgaben weiterführende analytische Untersuchungen ermöglichen.

Die gerätespezifische Analyse von Optimierungspotenzialen benötigt kompatible Eingabedaten auf Geräteebene. Der standardmäßige Einstiegspunkt der Anwendung stellt keine separaten gerätespezifischen Dateien bereit.

## 10. Konfigurationsarchitektur

SEO Insight trennt benutzerseitige Einstellungen von der technischen Konfiguration.

### Benutzerkonfiguration

`User_Inputs.xlsx`

Diese Arbeitsmappe steuert die verfügbaren benutzerseitigen Einstellungen, einschließlich:

- Analysezeitraum
- Auswahl des Berichts zu CTR-Optimierungspotenzialen
- Auswahl des CTR-Leistungsberichts
- Unterstützte Exportoptionen für Berichte
- Berichtssprache (`report_language`)
- Absolute Mindestanzahl zusätzlicher Klicks (`minimum_potential_clicks_absolute`)
- Relative Mindestanzahl zusätzlicher Klicks (`minimum_potential_clicks_ratio`)
- Absolute Mindestverbesserung der CTR (`minimum_ctr_improvement`)

### Technische Konfiguration

| Datei | Verantwortungsbereich |
|---|---|
| `config/config.toml` | Technische analytische Einstellungen und Ersatzwerte für Benutzerüberschreibungen |
| `config/reporting.toml` | Einstellungen für Berichtsgestaltung und Formatierung |
| `config/settings.py` | Laden der Konfiguration, Ermittlung der effektiven Konfiguration und Projekteinstellungen |
| `src/user_inputs/manager.py` | Lesen der Arbeitsmappe und Validierung der Benutzereingaben |

Die Klassifizierung von Seitentypen basiert auf konfigurierbaren URL-Mustern.

Technische Einstellungen wie die Unterstützung durch vergleichbare Seiten, historische Impressionen, URL-Richtlinien, Seitentypmuster und Machine-Learning-Einstellungen verbleiben in der technischen Konfiguration.

### Ermittlung der effektiven Konfiguration

Die sechs ursprünglichen Parameter der Arbeitsmappe bleiben erforderlich. Die vier zusätzlichen Parameter sind aus Gründen der Abwärtskompatibilität optional.

| Optionaler Parameter der Arbeitsmappe | Mitgelieferter Standardwert | Zulässige Werte |
|---|---|---|
| `report_language` | `en` | Installierter Sprachcode (`en`, `de`, `fa` in der Standarddistribution) |
| `minimum_potential_clicks_absolute` | 25 | Positive Ganzzahl |
| `minimum_potential_clicks_ratio` | 0.1% | Größer als 0 % und maximal 100 % |
| `minimum_ctr_improvement` | 0.5% | 0 % bis 100 %, interpretiert als absolute CTR-Differenz |

Die Funktion `load_user_settings()` validiert die Werte der Arbeitsmappe und normalisiert Prozentangaben in Dezimalanteile.

Fehlende oder leere optionale Werte werden zu `None`. Ungültige, nicht leere Werte führen zu einem Eingabevalidierungsfehler.

Die Funktion `get_effective_config()` in `config/settings.py` erstellt eine tiefe Kopie der technischen Konfiguration und wendet ausschließlich Benutzerüberschreibungen an, deren Werte nicht `None` entsprechen.

Sie verändert weder die ursprüngliche Konfiguration noch schreibt sie Werte in die TOML-Datei.

```mermaid
flowchart TD
    A[User_Inputs.xlsx] --> B[UserSettings laden und validieren]
    C[config/config.toml] --> D[Effektive Konfiguration ermitteln]
    B --> D
    D --> E[Kombinierte Schwellenwerte für Optimierungspotenziale auf Seitenebene]
    D --> F[Berichtssprache ermitteln]
    F --> G[Beide analytischen Excel-Berichte]
```

Die Berichtssprache wird in folgender Prioritätsreihenfolge ermittelt:

1. Überschreibung durch die Arbeitsmappe.
2. Einstellung `reporting.report_language`.
3. Ältere Einstellung `ctr_opportunities.report_language`.
4. Standardwert `en`.

Wenn die drei Schwellenwertüberschreibungen fehlen, werden die entsprechenden Werte aus der technischen Konfiguration verwendet.

Das Ausführungsmodul für Optimierungspotenziale übergibt die effektiven Schwellenwerte an die kombinierte Eignungsprüfung und Priorisierung.

Das Ausführungsmodul für die Leistungsanalyse verwendet die effektive Berichtssprache, wendet jedoch die Schwellenwerte für Optimierungspotenziale nicht an.

Keines der beiden Ausführungsmodule verändert durch diese vier Überschreibungen die zugrunde liegende Konfiguration des Modelltrainings.

Die Vergleichsskripte für Entwickler behalten ihren bisherigen Workflow auf Grundlage der technischen Konfiguration bei.

## 11. Projektstruktur

Die folgende Struktur hebt die wichtigsten Komponenten der Anwendung hervor.

```text
SEO Insight/
├── config/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── reports/
├── src/
│   ├── analysis/
│   │   ├── ctr_performance/
│   │   ├── machine_learning/
│   │   ├── seo_opportunities/
│   │   │   └── ctr/
│   │   └── seo_performance/
│   ├── data/
│   │   ├── preparation/
│   │   └── validation/
│   ├── presentation/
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

Einige lokale Verzeichnisse und generierte Artefakte sind nicht Bestandteil der Versionskontrolle.

## 12. Tests und Qualitätssicherung

Die automatisierte Testsuite deckt mehrere Anwendungsschichten ab, einschließlich:

- Einlesen von Daten
- Datenbereinigung
- Datenvalidierung
- Erkennung doppelter Datensätze
- Bewertung der URL-Qualität
- Statistisches CTR-Benchmarking
- Berechnung historischer Merkmale
- Zeitliche Aufteilung von Datensätzen
- Aufbereitung von Machine-Learning-Datensätzen
- Modellvorverarbeitung
- Modelltraining und Modellevaluierung
- Eignungsprüfung von Optimierungspotenzialen
- Priorisierung von Optimierungspotenzialen
- Berichtserstellung
- Excel-Formatierung
- Validierung von Benutzereingaben
- Konfigurationsvalidierung
- Optionale Überschreibungen durch die Arbeitsmappe und Kompatibilität mit älteren Arbeitsmappen
- Verarbeitung von Prozentangaben, Sprachvalidierung und Ablehnung ungültiger Eingaben
- Priorität der effektiven Konfiguration und Unverändertheit der ursprünglichen Konfiguration
- Integration eigenständiger Berichtsmodule und des Haupteinstiegspunkts der Anwendung

Führen Sie die Testsuite aus dem Hauptverzeichnis des Projekts aus:

```bash
python -m pytest -q
```

Ergebnisse des zuletzt dokumentierten vollständigen Testlaufs:

| Kennzahl | Ergebnis |
|---|---:|
| Erfolgreiche Tests | 1.001 |
| Erfolgreiche Untertests | 7 |
| Fehlgeschlagene Tests | 0 |

Die neuen Testdateien für Konfigurationsüberschreibungen und Integration enthalten 71 beziehungsweise 5 erfolgreiche Tests.

Die Validierung anhand realer Daten bestätigte außerdem, dass Änderungen der drei Schwellenwerte die kombinierte Auswahl von Optimierungspotenzialen beeinflussten, während die Anzahl der ausgewerteten Seiten und die zugrunde liegenden Referenzschätzungen unverändert blieben.

Durch die Wiederherstellung der ursprünglichen Arbeitsmappeneinstellungen wurden sämtliche 2.359 Zeilen und 49 Spalten der als Referenz verwendeten CSV-Datei zu Optimierungspotenzialen exakt reproduziert.

Auch die Arbeitsblattnamen und Zellwerte beider analytischer Excel-Arbeitsmappen wurden exakt reproduziert.

Sowohl für den Referenzlauf als auch für den Lauf nach Wiederherstellung der ursprünglichen Einstellungen wurde die aktualisierte Implementierung verwendet.

Es handelte sich weder um einen Vergleich mit einer früheren Softwareversion noch um einen Test auf binäre Übereinstimmung oder identische Formatierung.

Automatisierte Tests unterstützen die Zuverlässigkeit der Software, weisen jedoch nicht die kausale Wirksamkeit von SEO-Empfehlungen nach.

## 13. Datenschutz

Ursprüngliche URLs, Suchanfragen und geschäftliche Leistungsdaten können sensible Unternehmensinformationen enthalten.

Bei der Arbeit mit anonymisierten Datensätzen:

- URL-Kennungen sollten über verschiedene Dateien und Datumsangaben hinweg konsistent bleiben.
- Suchanfragenkennungen sollten über verschiedene Exporte hinweg konsistent bleiben.
- Private Zuordnungsdateien für die Anonymisierung müssen außerhalb öffentlicher Repositorys aufbewahrt werden.
- Die Seitentypkonfiguration muss den anonymisierten URL-Strukturen entsprechen.
- Generierte Berichte und Notebook-Ausgaben sollten vor der Veröffentlichung überprüft werden.

Das Ersetzen von Suchanfragen durch anonyme Kennungen erhält die numerische Aggregation, entfernt jedoch Informationen, die für direkte lexikalische Analysen, Analysen markenbezogener Suchanfragen und Analysen der Suchintention erforderlich sind.

Benutzer sind dafür verantwortlich, kompatible Datensätze bereitzustellen, zu deren Verarbeitung sie berechtigt sind.

## 14. Aktuelle Einschränkungen

- CTR-Schätzungen sind beobachtungsbasiert und nicht kausal.
- Geschätzte zusätzliche Klicks stellen keine garantierten Ergebnisse dar.
- Die Zuverlässigkeit der Benchmarks hängt von der Datenqualität und Datenverfügbarkeit ab.
- Analysen auf Seitenebene können die Suchintention auf Ebene einzelner Suchanfragen nicht vollständig berücksichtigen.
- Merkmale der Suchergebnisse und Wettbewerbsbedingungen werden nicht ausdrücklich modelliert.
- Unterschiedliche Aggregationsebenen können zu unterschiedlichen Gesamtwerten der Kennzahlen führen.
- Die vollständige analytische Verarbeitung großer Datensätze kann erheblichen Arbeitsspeicher erfordern.
- Die aktuelle Priorisierung konzentriert sich auf potenzielle zusätzliche Klicks und nicht auf die Optimierung von Conversions oder Umsätzen.
- Datenbankintegration und zusätzliche Exportinfrastruktur sind nicht Bestandteil des aktuellen produktiven Workflows.

## 15. Erweiterbarkeit

Die modulare Architektur unterstützt zukünftige Erweiterungen, einschließlich:

- Zusätzliche SEO-Analysemodule
- Zusätzliche Machine-Learning-Modelle
- Analyse von Optimierungspotenzialen auf Suchanfragenebene
- Gerätespezifische Analysen
- Integration analytischer Datenbanken
- Business-Intelligence-Dashboards
- Integration von Google Analytics 4
- Conversion- und Umsatzanalysen
- Priorisierung von Optimierungspotenzialen anhand des geschäftlichen Werts

Neue Analysemodule sollten weiterhin von der Berichtsformatierung und Exportlogik getrennt bleiben.

Zukünftige Funktionen sollten erst nach ihrer Integration und Validierung als implementierte Funktionen dokumentiert werden.
