
# Berichtsarchitektur

[English](REPORTING_ARCHITECTURE.md) | [فارسی](REPORTING_ARCHITECTURE.fa.md) | **Deutsch**

## 1. Überblick

SEO Insight trennt analytische Berechnungen von der Darstellung der Berichte.

Die analytische Schicht ist für folgende Aufgaben verantwortlich:

- Datenaggregation
- CTR-Schätzung
- Statistische Referenzwertbestimmung
- Historische Vergleiche
- Machine-Learning-Vorhersagen
- Prüfung der Eignung von Optimierungspotenzialen
- Priorisierung von Optimierungspotenzialen

Die Berichtsschicht ist für folgende Aufgaben verantwortlich:

- Berichtsstruktur
- Arbeitsblattdefinitionen
- Spaltenreihenfolge
- Anzeigeformatierung
- URL-Darstellung
- Sprachauswahl und Übersetzung
- Sprachabhängige Arbeitsblattrichtung
- Lokalisierte Datums- und Textformatierung
- Erstellung von Excel-Arbeitsmappen

Diese Trennung ermöglicht die unabhängige Weiterentwicklung analytischer Methoden und der Berichtsdarstellung.

Änderungen an der Excel-Formatierung dürfen keine Auswirkungen auf analytische Berechnungen, die Eignung von Optimierungspotenzialen oder Modellvorhersagen haben.

## 2. Architektur

```mermaid
flowchart TD
    A[Prepared Data] --> B[Analytical Layer]
    B --> C[Analytical Results]
    C --> D[Report Data Preparation]
    D --> E[Report Definitions]
    E --> F[Reporting Engine]
    F --> G[Excel Exporter]
    G --> H[Excel Workbook]

    I[Reporting Configuration] --> G
    J[Shared Styles] --> G
    K[Display Formatters] --> G

    U[User_Inputs.xlsx] --> V[Validated User Settings]
    W[Technical Configuration] --> X[Effective Configuration]
    V --> X
    X --> N[Resolved Report Language]
    N --> O[Translator]
    P[JSON Translation Catalogs] --> O
    O --> D
    O --> E
    O --> G

    C --> L[Analysis-Specific CSV Export]
    L --> M[CSV Output]
```

Die gemeinsame Reporting-Engine unterstützt derzeit die Erstellung von Excel-Arbeitsmappen.

Die implementierten CSV-Ausgaben werden durch die jeweiligen analytischen Arbeitsabläufe und nicht durch den generischen CSV-Exporter erzeugt.

## 3. Berichtskomponenten

Die zentrale Reporting-Infrastruktur befindet sich unter:

```text
src/reporting/
├── definitions/
│   ├── ctr_opportunities.py
│   └── ctr_performance.py
├── exporters/
│   ├── excel.py
│   ├── csv.py
│   ├── parquet.py
│   ├── database.py
│   └── api.py
├── engine.py
├── formatters.py
├── schemas.py
└── styles.py
```

### Verantwortlichkeiten der Komponenten

| Komponente | Verantwortlichkeit |
|---|---|
| `schemas.py` | Gemeinsame Spalten- und Arbeitsblattdefinitionen |
| `engine.py` | Einstiegspunkt der Excel-Reporting-Engine |
| `formatters.py` | Anzeigeorientierte Wertkonvertierungen |
| `styles.py` | Gemeinsame Excel-Formatvorlagen und Spaltenbreitenberechnung |
| `definitions/ctr_opportunities.py` | Spaltendefinitionen des Berichts zu CTR-Optimierungspotenzialen |
| `definitions/ctr_performance.py` | Definitionen und Glossar des CTR-Leistungsberichts |
| `exporters/excel.py` | Erstellung von Excel-Arbeitsmappen und Arbeitsblättern |
| `exporters/csv.py` | Für einen zukünftigen generischen CSV-Export vorgesehen |
| `exporters/parquet.py` | Für einen zukünftigen Parquet-Export vorgesehen |
| `exporters/database.py` | Für einen zukünftigen Datenbankexport vorgesehen |
| `exporters/api.py` | Für eine zukünftige API-Integration vorgesehen |

Das Vorhandensein eines Exportermoduls bedeutet nicht zwangsläufig, dass dessen Funktionalität bereits implementiert wurde.

### 3.1 Lokalisierungskomponenten

Die gemeinsame Lokalisierungsinfrastruktur befindet sich unter:

```text
src/presentation/
├── localization.py
└── translations/
    ├── en.json
    ├── fa.json
    └── de.json
```

Die berichtsspezifische Lokalisierung verwendet außerdem:

```text
src/reporting/definitions/performance_localization.py
src/analysis/seo_opportunities/ctr/reporting.py
```

| Komponente | Verantwortlichkeit |
|---|---|
| `localization.py` | Sprachvalidierung, Laden von Übersetzungen, Leserichtung und lokalisierte Formatierung |
| `translations/en.json` | Englischer Übersetzungskatalog |
| `translations/fa.json` | Persischer Übersetzungskatalog |
| `translations/de.json` | Deutscher Übersetzungskatalog |
| `performance_localization.py` | Lokalisierte Definitionen, Datensätze und Glossar des Leistungsberichts |
| `ctr/reporting.py` | Lokalisierung des Berichts zu CTR-Optimierungspotenzialen und berichtsspezifische Darstellung |
| `src/user_inputs/manager.py` | Einlesen und Validieren der Eingaben aus der Arbeitsmappe |
| `config/settings.py` | Effektive Konfiguration und gemeinsame Ermittlung der Berichtssprache |

Die Lokalisierungsschicht implementiert keine analytischen Berechnungen oder Machine-Learning-Algorithmen.

## 4. Datenverträge der Berichtsschicht

Die Berichtsschicht verwendet leichtgewichtige, unveränderliche Datendefinitionen.

Diese Definitionen werden mithilfe von Python-Datenklassen (Dataclasses) implementiert.

### 4.1 Spaltendefinition

Eine Spaltendefinition beschreibt, wie ein analytisches Feld in einem Bericht dargestellt werden soll.

| Attribut | Zweck |
|---|---|
| `key` | Feldbezeichner im bereitgestellten Berichtsdatensatz |
| `title` | Angezeigte Spaltenüberschrift |
| `kind` | Anzeige- und Formatierungstyp |
| `width` | Optionale explizite Spaltenbreite |
| `precision` | Optionale numerische Anzeigegenauigkeit |

Beispiel:

```python
Column(
    key="CTR",
    title="CTR",
    kind="percent",
    precision=1,
)
```

Die Spaltendefinition berechnet die CTR nicht.

Sie beschreibt, wie ein bereits berechneter Wert dargestellt werden soll.

Der Feldschlüssel bleibt sprachübergreifend unverändert.

Die angezeigte Überschrift kann übersetzt werden, ohne den zugehörigen analytischen Feldbezeichner zu ändern.

### 4.2 Arbeitsblattdefinition

Eine Arbeitsblattdefinition enthält:

- Arbeitsblattname
- Geordnete Sammlung von Spaltendefinitionen

Beispiel:

```python
Sheet(
    name="Example Report",
    columns=(
        Column("Pages", "Pages", "url"),
        Column("Clicks", "Clicks", "integer"),
        Column("CTR", "CTR", "percent", precision=1),
    ),
)
```

Die Spaltenreihenfolge wird durch die Arbeitsblattdefinition und nicht durch die Reihenfolge der Felder im analytischen Datensatz bestimmt.

Dadurch entsteht eine vorhersehbare Berichtsstruktur.

## 5. Reporting-Engine

Die Reporting-Engine stellt einen gemeinsamen Einstiegspunkt für die Erstellung von Excel-Berichten bereit.

```python
from src.reporting.engine import excel_report

exporter = excel_report(options, language="en")
```

Die Engine gibt einen Excel-Exporter zurück, der mit den bereitgestellten Berichtsoptionen und der Berichtssprache konfiguriert ist.

Der Exporter stellt einen Übersetzer und sprachabhängige Darstellungseinstellungen bereit.

Englisch ist die Standardsprache, wenn keine andere Sprache angegeben wird.

Der Exporter verwaltet die Erstellung von Arbeitsmappen und Arbeitsblättern, deren Formatierung sowie das Speichern.

Er trainiert keine Machine-Learning-Modelle und berechnet keine Schätzungen von SEO-Optimierungspotenzialen.

## 6. Excel-Exporter

Der Excel-Exporter verwendet OpenPyXL.

Zu seinen Hauptaufgaben gehören:

- Erstellen von Arbeitsmappen.
- Erstellen von Arbeitsblättern.
- Schreiben von Tabellenüberschriften.
- Zuordnen von Berichtsdatensätzen zu definierten Spalten.
- Anwenden von Zellformatierungen.
- Anwenden von Arbeitsblattformatvorlagen.
- Berechnen von Spaltenbreiten.
- Schreiben strukturierter Methodikabschnitte.
- Speichern von Arbeitsmappen.

Die zentrale Implementierung befindet sich unter:

```text
src/reporting/exporters/excel.py
```

### 6.1 Tabellenbasierte Arbeitsblätter

Tabellenbasierte Arbeitsblätter werden aus einer Arbeitsblattdefinition und einer Sammlung von Berichtsdatensätzen erstellt.

Der Exporter schreibt die definierten Spaltenüberschriften und ruft jeden Wert anhand des zugehörigen Feldschlüssels ab.

Dadurch können analytische Datensätze zusätzliche Felder enthalten, die im Excel-Bericht nicht benötigt werden.

### 6.2 Abschnittsbasierte Arbeitsblätter

Abschnittsbasierte Arbeitsblätter unterstützen strukturierte Berichtsinhalte wie:

- Zusammenfassende Kennzahlen
- Methodikbeschreibungen
- Glossareinträge
- Analytischer Kontext

Die gemeinsame Funktion zum Schreiben von Abschnitten unterstützt optionale Kopfzeilen, Abschnittsüberschriften und Leerzeilen zwischen den Abschnitten.

### 6.3 Glossar des Leistungsberichts

Der CTR-Leistungsbericht verwendet eine spezielle Funktion zum Schreiben des Glossars.

Sein Spaltenverzeichnis enthält:

- Spalte (Column)
- Bedeutung (Meaning)
- Berechnung (Calculation)
- Interpretation (Interpretation)

Diese Struktur ermöglicht eine detailliertere Dokumentation der analytischen Felder des Leistungsberichts.

### 6.4 Sprachabhängige Erstellung von Arbeitsmappen

Der Excel-Exporter erhält die ausgewählte Berichtssprache und initialisiert den entsprechenden Übersetzer.

Der Exporter und die gemeinsamen Formatierungswerkzeuge verwenden sprachabhängige Darstellungsoptionen, darunter:

- Sprachcode.
- Arbeitsblattrichtung.
- Python-Datumsformat.
- Excel-Datumsformat.

Berichtsspezifische Adapter bereiten übersetzte Arbeitsblattdefinitionen, kategoriale Werte, Abschnittsüberschriften und Methodikinhalte vor.

Der Exporter übersetzt beliebige analytische Zeichenketten nicht automatisch.

Analytische Feldbezeichner und numerische Werte bleiben unabhängig von der ausgewählten Sprache.

### 6.5 Speichern von Arbeitsmappen

Der Exporter erstellt bei Bedarf das erforderliche Ausgabeverzeichnis und speichert die Arbeitsmappe unter dem angegebenen Pfad.

Die erzeugten Arbeitsmappen sind lokale analytische Artefakte.

Sie sind nicht als primäre Datenspeicherschicht der Anwendung vorgesehen.


## 7. Anzeigeformatierung

Die Anzeigeformatierung ist von den analytischen Berechnungen getrennt.

Die zentralen Formatierungswerkzeuge befinden sich unter:

```text
src/reporting/formatters.py
```

### 7.1 Prozentkonvertierung

Analytische CTR-Werte werden üblicherweise als Anteilswerte dargestellt.

Zum Beispiel:

```text
0.032 = 3.2%
```

Die gemeinsame Prozentformatierungsfunktion konvertiert einen Anteilswert durch Multiplikation mit 100 in einen Wert auf der Prozentskala.

Die Formatierungsfunktion unterstützt eine optionale Rundung.

Wenn die Rundung deaktiviert ist, behält der Wert auf der Prozentskala seine verfügbare numerische Genauigkeit.

### Wichtige Einheitenkonvention

Bei Spalten, die den gemeinsamen Formatierungstyp `percent` verwenden, erwartet die Berichtsschicht Werte, die bereits auf der Prozentskala angegeben sind.

Zum Beispiel:

```text
Analytical proportion: 0.032
Report value:          3.2
Excel display:         3.2%
```

Die gemeinsame Excel-Formatvorlage fügt ein Prozentzeichen als festes Zeichen hinzu, ohne den bereitgestellten Wert erneut mit 100 zu multiplizieren.

Dies unterscheidet sich von der standardmäßigen Excel-Prozentformatierung, die einen Anteilswert erwartet.

Einzelne Zellen in Zusammenfassungen und Glossaren können die standardmäßige Excel-Prozentformatierung verwenden, wenn ihre Werte weiterhin als Anteilswerte vorliegen.

Entwickler müssen beim Hinzufügen neuer Berichtsfelder die korrekte Einheitenkonvention einhalten.

Die Eingabearbeitsmappe verwendet standardmäßige Excel-Prozentwerte und nicht die Prozentskalenkonvention der gemeinsamen Berichtsspalten. Beispielsweise wird `minimum_potential_clicks_ratio` bei einer Eingabe von `0.1%` als `0.001` eingelesen. `minimum_ctr_improvement` wird bei einer Eingabe von `0.5%` als `0.005` (0,5 Prozentpunkte) eingelesen. Diese Anteilswerte werden direkt vom analytischen Arbeitsablauf verwendet.

### 7.2 Ganzzahlformatierung

Als Ganzzahlen formatierte Spalten verwenden ein Tausendertrennzeichen.

Beispiele:

| Numerischer Wert | Excel-Anzeige |
|---:|---:|
| 1000 | 1,000 |
| 34659 | 34,659 |
| 4945.78 | 4,946 |

Die gemeinsame Ganzzahlkonvertierungsfunktion rundet numerische Werte nach dem Half-up-Verfahren.

Die Excel-Zahlenformatierung kann numerische Werte ebenfalls ohne Dezimalstellen anzeigen.

Dabei handelt es sich um zwei getrennte Darstellungsvorgänge.

### 7.3 Dezimalformatierung

Dezimalspalten unterstützen eine konfigurierbare Anzeigegenauigkeit.

Die Standardgenauigkeit beträgt eine Dezimalstelle.

Zum Beispiel:

```text
Average position: 5.736
Displayed value:  5.7
```

### 7.4 Fehlende Werte

Nicht verfügbare analytische Schätzungen dürfen nicht automatisch als null interpretiert werden.

Abhängig vom Bericht und seiner Datenaufbereitungslogik können nicht verfügbare Werte folgendermaßen dargestellt werden:

- Leere Zellen
- Explizite beschreibende Meldungen

Die gemeinsame Prozentkonvertierungsfunktion gibt bei ungültigen oder nicht endlichen Eingabewerten `No Historical Data` zurück.

Berichtsspezifische Adapter bestimmen, wie nicht verfügbare Werte in den jeweiligen Ausgaben dargestellt werden.

### 7.5 Anzeigegenauigkeit und analytische Genauigkeit

Die Eignung und Priorisierung von Optimierungspotenzialen werden vor der Berichtsdarstellung berechnet.

Die Rundung für die Anzeige darf nicht zur Bestimmung folgender Aspekte verwendet werden:

- Eignung von Optimierungspotenzialen
- Mindestverbesserung der CTR
- Mindestpotenzial zusätzlicher Klicks
- Ausgewählte Schätzmethode
- Reihenfolge der Optimierungspotenziale

Einige Berichtsadapter können Werte bei der Vorbereitung der Darstellungsdatensätze runden.

Daher sollte die angezeigte Arbeitsmappe nicht als verlustfreie Darstellung sämtlicher analytischer Zwischenwerte betrachtet werden.

Die analytischen CSV-Ausgaben eignen sich besser für detaillierte numerische Untersuchungen.

### 7.6 Lokalisierte Datumsformatierung

Die unterstützten Berichtssprachen verwenden folgende Datumsformate:

| Sprache | Python-Datumsformat | Excel-Datumsformat |
|---|---|---|
| Englisch | `%Y-%m-%d` | `yyyy-mm-dd` |
| Persisch | `%Y/%m/%d` | `yyyy/mm/dd` |
| Deutsch | `%d.%m.%Y` | `dd.mm.yyyy` |

Alle Datumsangaben basieren weiterhin auf dem gregorianischen Kalender.

In Berichtsbeschreibungen eingebettete Datumsbereiche werden als lokalisierter Text formatiert.

Datumsfelder, die tatsächliche Beobachtungen darstellen, werden als native Excel-Datumswerte gespeichert.

Der Leistungsbericht konvertiert ISO-Datumszeichenketten vor dem Export in native Datumswerte.

Datums- und Zeitwerte können zusätzlich eine Zeitkomponente im Format `hh:mm:ss` enthalten.

Nicht verfügbare Datumswerte werden entsprechend dem jeweiligen Berichtsadapter dargestellt.

### 7.7 Lokalisierte Zahlenformatierung

Die Lokalisierungsinfrastruktur unterscheidet zwischen:

- Numerischen Werten, die in Excel-Zellen gespeichert sind.
- Numerischen Werten, die in übersetzte Texte eingebettet sind.

Native numerische Excel-Zellen behalten ihre numerischen Datentypen und die gemeinsamen Zahlenformatierungskonventionen bei.

Die tatsächlich von Excel angezeigten Dezimal- und Tausendertrennzeichen hängen von den regionalen Einstellungen ab.

In lokalisierte Texte eingebettete Zahlen verwenden sprachspezifische Trennzeichen:

| Sprache | Tausendertrennzeichen | Dezimaltrennzeichen | Beispiel |
|---|---|---|---|
| Englisch | Komma | Punkt | 2,359.50 |
| Persisch | Arabisches Tausendertrennzeichen | Arabisches Dezimaltrennzeichen | 2٬359٫50 |
| Deutsch | Punkt | Komma | 2.359,50 |

Die lokalisierte Formatierungsfunktion unterstützt die Darstellung von Ganzzahlen, Dezimalzahlen und Prozentwerten.

Die lokalisierte Textformatierung verändert die ursprünglichen analytischen Werte nicht.

## 8. URL-Darstellung

Website-URLs können prozentkodierte Zeichen enthalten.

Dies ist insbesondere für Websites relevant, die nicht lateinische Zeichen in ihren URL-Pfaden verwenden.

Die Berichtsschicht verbessert die Lesbarkeit, indem sie URL-Komponenten für die Anzeige dekodiert.

Die ursprüngliche URL bleibt als Hyperlinkziel erhalten.

Beispiel:

```text
Displayed value:
https://example.test/blog/example-page

Hyperlink destination:
Original source URL
```

Bei URLs mit kodierten nicht lateinischen Zeichen kann sich der angezeigte Text vom ursprünglichen Hyperlinkziel unterscheiden.

Der URL-Formatierungsprozess:

1. Identifiziert unterstützte HTTP- oder HTTPS-URLs.
2. Behält das ursprüngliche Hyperlinkziel bei.
3. Dekodiert unterstützte URL-Komponenten zur Verbesserung der Lesbarkeit.
4. Wendet die Schriftformatierung für Hyperlinks an.

URL-Zellen behalten ihre Leserichtung von links nach rechts bei, auch in persischen Arbeitsblättern mit einer Ausrichtung von rechts nach links.

Die URL-Darstellung verändert den zugrunde liegenden analytischen Seitenbezeichner nicht.

Sie führt weder eine Zusammenführung kanonischer URLs durch noch verändert sie die Berechnungen der Optimierungspotenziale.

Die Filterung der URL-Qualität und die Diagnose kanonischer URLs gehören zur analytischen Schicht.

## 9. Gemeinsame Excel-Formatvorlagen

Die Implementierung der gemeinsamen Excel-Formatvorlagen befindet sich unter:

```text
src/reporting/styles.py
```

Das gemeinsame Arbeitsblattlayout verwendet:

- Fett formatierte Spaltenüberschriften
- Überschriften ohne Hintergrundfüllung
- Vertikal zentrierte Überschriften
- Oben ausgerichtete Datenzellen
- Sprachabhängige Arbeitsblattausrichtung
- Hyperlinkformatierung
- Numerische Anzeigeformate
- Dynamische Spaltenbreiten

Das generische Tabellenlayout fügt folgende Elemente nicht automatisch hinzu:

- Fixierte Fensterbereiche (Frozen Panes)
- AutoFilter
- Strukturierte Excel-Tabellen

Das aktuelle Design legt den Schwerpunkt auf einfache, gut lesbare analytische Berichte.

Einzelne berichtsspezifische Arbeitsblätter können zusätzliche Formatierungen verwenden.

### 9.1 Arbeitsblattrichtung und Ausrichtung

| Sprache | Arbeitsblattrichtung |
|---|---|
| Englisch | Von links nach rechts |
| Persisch | Von rechts nach links |
| Deutsch | Von links nach rechts |

Die gemeinsame Formatierungsinfrastruktur wendet eine sprachabhängige Arbeitsblattrichtung und Zellenausrichtung an.

Die Textausrichtung richtet sich, soweit angemessen, nach der ausgewählten Berichtssprache.

Numerische Zellen und Datumszellen bleiben rechtsbündig, während URL-Zellen ihre Leserichtung von links nach rechts beibehalten.

Berichtsspezifische Layouts können zusätzliche Regeln für die Ausrichtung und den Textumbruch anwenden.

Leere Tabellen mit Optimierungspotenzialen verwenden zusammengeführte Zellen für Meldungen über die gesamte Tabellenbreite.

Lange Methodikbezeichnungen und Beschreibungen unterstützen Textumbrüche und geschätzte Zeilenhöhen.

Diese Zeilenhöhenberechnungen sind Näherungswerte und keine exakten Excel-AutoFit-Messungen.

## 10. Dynamische Berechnung der Spaltenbreiten

Die Berichtsschicht berechnet Spaltenbreiten anhand der ungefähren Länge der angezeigten Inhalte.

Dies ersetzt die Verwendung fester Breiten für sämtliche analytischen Spalten.

Die Berechnung berücksichtigt:

- Länge der Spaltenüberschriften
- Angezeigte numerische Werte
- Prozentzeichen
- Tausendertrennzeichen
- Dezimalgenauigkeit
- Darstellung von Datums- und Zeitwerten
- Dekodierte URL-Texte
- Mehrzeilige Texte

### 10.1 Schätzung des Anzeigetextes

Die Funktion `get_display_text()` schätzt, wie ein Zellwert in Excel angezeigt wird.

Zum Beispiel:

| Wert | Spaltentyp | Geschätzte Anzeige |
|---:|---|---|
| 34659 | Ganzzahl | 34,659 |
| 3.2141 | Prozent | 3.2% |
| 5.736 | Dezimalzahl | 5.7 |
| True | Boolescher Wert | TRUE |

Die Funktion verändert den numerischen Wert der Zelle nicht.

Die Schätzung der Darstellung von Datums- und Zeitwerten verwendet das konfigurierte sprachspezifische Datumsformat.

Numerische Anzeigeschätzungen bleiben Näherungswerte, da die regionalen Excel-Einstellungen die endgültige Darstellung beeinflussen können.

### 10.2 Mehrzeilige Inhalte

Die Funktion `get_display_length()` berechnet die Länge der längsten Zeile eines angezeigten Wertes.

Dadurch wird verhindert, dass mehrzeilige Inhalte als eine einzige durchgehende Zeile behandelt werden.

### 10.3 Breitenberechnung

Wenn keine explizite Breite definiert ist, wird die Inhaltsbreite wie folgt berechnet:

```text
Content Width =
    Maximum(
        Header Length,
        Longest Displayed Cell Value
    )
```

Die endgültige Breite lautet:

```text
Column Width =
    Minimum(
        Maximum Width,
        Maximum(
            Minimum Width,
            Content Width + Padding
        )
    )
```

### 10.4 Vorrang expliziter Spaltenbreiten

Wenn eine Spaltendefinition eine explizite Breite vorgibt, hat diese Vorrang vor der dynamischen Breitenberechnung.

Dadurch können einzelne Berichte bei Bedarf feste Breiten definieren.

### 10.5 Begrenzung der URL-Spaltenbreite

URL-Spalten besitzen eine separate maximale Breite.

Die effektive Begrenzung der URL-Spaltenbreite entspricht dem kleineren der folgenden Werte:

- Allgemeine maximale Spaltenbreite
- Konfigurierte maximale URL-Spaltenbreite

Dadurch wird verhindert, dass lange Website-URLs die Navigation in der gesamten Arbeitsmappe erschweren.

### 10.6 Einschränkungen

Die Breitenberechnung basiert auf der Zeichenlänge und nicht auf exakten Messungen der dargestellten Schrift.

Daher können die angezeigten Breiten von folgenden Faktoren abhängen:

- Excel-Version
- Schriftmetriken
- Betriebssystem
- Unicode-Zeichen
- Anzeigeskalierung

Die Berechnung liefert eine Annäherung und keine pixelgenaue Größenbestimmung.

Berichtsspezifische Layouts für Zusammenfassungen und Glossare können explizite Breiten anstelle einer dynamischen Größenbestimmung verwenden.

## 11. Berichtskonfiguration

Die gemeinsamen Einstellungen für das Erscheinungsbild der Excel-Berichte sind unter folgendem Pfad definiert:

```text
config/reporting.toml
```

Die aktuelle Konfiguration lautet:

```toml
[excel]

url_width = 68
min_width = 5
max_width = 70
width_padding = 2
hyperlink_color = "0563C1"
```

### Konfigurationsreferenz

| Einstellung | Standardwert | Beschreibung |
|---|---:|---|
| `url_width` | 68 | Maximale dynamisch berechnete URL-Spaltenbreite |
| `min_width` | 5 | Minimale dynamisch berechnete Spaltenbreite |
| `max_width` | 70 | Allgemeine maximale dynamisch berechnete Spaltenbreite |
| `width_padding` | 2 | Zusätzlicher Platz zur Verbesserung der Lesbarkeit |
| `hyperlink_color` | `0563C1` | Schriftfarbe der Hyperlinks |

Diese Einstellungen beeinflussen die Berichtsdarstellung und nicht die analytischen Ergebnisse.

Technische analytische Standardwerte und Modelleinstellungen werden separat unter folgendem Pfad verwaltet:

```text
config/config.toml
```

### 11.1 Gemeinsame Konfiguration der Berichtssprache

Die Berichtssprache wird unabhängig von den Einstellungen für das Erscheinungsbild der Excel-Berichte konfiguriert.

Benutzer wählen `report_language` im Arbeitsblatt `Input Parameters` der Datei `User_Inputs.xlsx`. Die technische Rückfallkonfiguration verbleibt in `config/config.toml`:

```toml
[reporting]
report_language = "en"
```

Unterstützte Sprachcodes:

| Code | Sprache |
|---|---|
| `en` | Englisch |
| `fa` | Persisch |
| `de` | Deutsch |

Die Standardsprache ist Englisch.

Die Funktion zum Einlesen der Arbeitsmappe validiert nicht leere Sprachwerte anhand der installierten Übersetzungskataloge. Sprachcodes werden in Kleinbuchstaben normalisiert. Ungültige oder nicht verfügbare Werte führen zu einem Eingabevalidierungsfehler, anstatt unbemerkt auf eine Standardsprache zurückzugreifen.

Die Berichtsausführungsfunktionen rufen `get_effective_config(user_settings=...)` in `config/settings.py` auf, um validierte Überschreibungen aus der Arbeitsmappe in eine Kopie der technischen Konfiguration zu übernehmen. Anschließend ermittelt `get_report_language(effective_config)` die Sprache in folgender Reihenfolge:

1. Nicht leerer, gültiger Wert für `report_language` in der Eingabearbeitsmappe.
2. Technische Einstellung `reporting.report_language`.
3. Ältere Einstellung `ctr_opportunities.report_language`.
4. Standardsprache (`en`).

Fehlende oder leere optionale Werte in der Arbeitsmappe lassen die technische Rückfallkonfiguration unverändert. Dieselbe Auflösungslogik gilt für die standardmäßige und die eigenständige Berichtsausführung. Weder die TOML-Datei noch das bereitgestellte Konfigurationsdictionary werden verändert.

Die Eingabearbeitsmappe unterstützt außerdem drei analytische Überschreibungen: `minimum_potential_clicks_absolute`, `minimum_potential_clicks_ratio` und `minimum_ctr_improvement`. Diese werden vor der Darstellung auf die kombinierte Hauptanalyse der CTR-Optimierungspotenziale angewendet, nicht auf den Leistungsbericht oder die unabhängige gerätespezifische Analyse. Ihre technischen Standardwerte verbleiben in `config/config.toml`. Die Einstellungen für das Erscheinungsbild der Excel-Berichte verbleiben in `config/reporting.toml`.

Die Sprachkonfiguration gilt für beide analytischen Excel-Berichte.

Sie lokalisiert weder den Datenvalidierungsbericht noch CSV-Schemas, Ausgabedateinamen, Konfigurationsschlüssel oder Terminalmeldungen.

### 11.2 Auflösung von Übersetzungen

Die Klasse `Translator` verwaltet den Abruf von Übersetzungen und sprachspezifische Darstellungseinstellungen.

Beispiel:

```python
from src.presentation.localization import Translator

translator = Translator("de")

label = translator("common.not_available")

count = translator(
    "common.count_of_total",
    count=82,
    total=2359,
)
```

Übersetzungsschlüssel verwenden eine verschachtelte Namensraumstruktur.

Formatierungsplatzhalter ermöglichen es, dynamische Berichtswerte in übersetzte Meldungen einzubetten.

Übersetzungskataloge müssen sämtliche erforderlichen Schlüssel und kompatible Platzhalter enthalten.

Fehlende Übersetzungsschlüssel führen zu einem Fehler, anstatt unbemerkt auf Englisch zurückzugreifen.

Für zusätzliche Sprachen, die keine eigenen Formatierungsregeln definieren, können sprachspezifische Standardformatierungen verwendet werden.

### 11.3 Hinzufügen einer neuen Sprache

Um eine zusätzliche Berichtssprache einzuführen:

1. Einen UTF-8-kodierten JSON-Übersetzungskatalog erstellen und den englischen Katalog als Referenzstruktur verwenden.
2. Sämtliche Übersetzungsschlüssel beibehalten.
3. Kompatible Formatierungsplatzhalter beibehalten.
4. Die angezeigten Textwerte übersetzen.
5. Den Katalog unter einem gültigen Sprachcode in Kleinbuchstaben speichern.
6. Die Arbeitsblattrichtung und sprachspezifischen Formatierungsregeln überprüfen.
7. Die Lokalisierungsinfrastruktur aktualisieren, falls zusätzliches Formatierungsverhalten erforderlich ist.
8. Die automatisierten Tests ausführen.
9. Beide analytischen Excel-Berichte erzeugen.
10. Ihre numerischen und strukturellen Ergebnisse mit den englischen Berichten vergleichen.
11. Die übersetzten Arbeitsmappen visuell überprüfen.

Die Übersetzungskataloge werden unter folgendem Pfad gespeichert:

```text
src/presentation/translations/
```

Das alleinige Hinzufügen eines Katalogs garantiert weder eine vollständige sprachspezifische Formatierung noch die Qualität der Übersetzung.

### 11.4 Ressourcen der portablen Anwendung

Die portable Windows-Anwendung verwendet externe Konfigurationsdateien und Übersetzungskataloge. Die Eingabearbeitsmappe muss ebenfalls im Stammverzeichnis der Anwendung verfügbar sein.

Diese Ressourcen müssen relativ zum Stammverzeichnis der Anwendung verfügbar bleiben.

Die gemeinsame Projektpfadinfrastruktur ermittelt das Stammverzeichnis der Anwendung sowohl für die Ausführung des Quellcodes als auch für die paketierte Anwendung.

Relevante Implementierung:

```text
config/paths.py
```

Die mehrsprachige portable Anwendung muss vor der öffentlichen Veröffentlichung neu erstellt und validiert werden.


## 12. Bericht zu CTR-Optimierungspotenzialen

Die Arbeitsmappe zu CTR-Optimierungspotenzialen wird unter folgendem Pfad gespeichert:

```text
reports/seo_opportunities/ctr_opportunities.xlsx
```

Die Arbeitsmappe enthält fünf Arbeitsblätter.

Die folgenden Arbeitsblatt- und Spaltennamen beziehen sich auf den englischen Bericht. Bei Auswahl von Persisch oder Deutsch werden die entsprechenden lokalisierten Bezeichnungen angezeigt.

| Arbeitsblatt | Zweck |
|---|---|
| Summary | Aggregierte Leistungskennzahlen und Kennzahlen zu Optimierungspotenzialen |
| Opportunities | Priorisierte Optimierungspotenziale auf Seitenebene |
| Mobile Opportunities | Unabhängige Optimierungspotenziale für Mobilgeräte |
| Desktop Opportunities | Unabhängige Optimierungspotenziale für Desktopgeräte |
| Methodology & Glossary | Analytische Definitionen und Interpretation |

### 12.1 Arbeitsblatt für Optimierungspotenziale

Das primäre Arbeitsblatt für Optimierungspotenziale enthält neun Spalten.

| Nr. | Spalte | Anzeigetyp |
|---:|---|---|
| 1 | Pages | URL-Hyperlink |
| 2 | Position | Dezimalzahl |
| 3 | Impressions | Ganzzahl |
| 4 | Clicks | Ganzzahl |
| 5 | CTR | Prozentwert |
| 6 | Expected CTR | Prozentwert |
| 7 | Estimation Method | Text |
| 8 | Potential Extra Clicks | Ganzzahl |
| 9 | Cumulative Coverage | Prozentwert |

Der Bericht enthält sämtliche Optimierungspotenziale, die durch den kombinierten analytischen Arbeitsablauf identifiziert wurden und die Eignungskriterien erfüllen.

Die Optimierungspotenziale werden nach der geschätzten Anzahl potenzieller zusätzlicher Klicks sortiert.

Die kumulative Abdeckung ermöglicht eine flexible Priorisierung, ohne Optimierungspotenziale oberhalb eines festen Abdeckungsschwellenwerts automatisch auszuschließen.

### 12.2 Gerätespezifische Arbeitsblätter

Die Arbeitsblätter für Mobilgeräte und Desktopgeräte enthalten acht Spalten.

| Nr. | Spalte |
|---:|---|
| 1 | Pages |
| 2 | Position |
| 3 | Impressions |
| 4 | Clicks |
| 5 | CTR |
| 6 | Expected CTR |
| 7 | Potential Extra Clicks |
| 8 | Cumulative Coverage |

Der gerätespezifische Arbeitsablauf verwendet weder die Spalte für die kombinierte Schätzmethode noch die drei Überschreibungen aus der Eingabearbeitsmappe zur Bestimmung der Eignung kombinierter Optimierungspotenziale.

Separate Eingabedaten auf Geräteebene sind erforderlich.

Der Standardeinstiegspunkt der Anwendung stellt diese Dateien nicht bereit. Daher können die Arbeitsblätter keine identifizierten Optimierungspotenziale enthalten.

### 12.3 Zusammenfassung und Methodik

Die Zusammenfassung stellt aggregierte analytische Ergebnisse und ein illustratives Leistungsszenario unter Berücksichtigung der Optimierungspotenziale bereit.

Das Methodikarbeitsblatt erläutert die analytischen Annahmen und die Terminologie des Berichts.

Diese Arbeitsblätter werden mithilfe berichtsspezifischer Logik vorbereitet.

Sie folgen nicht zwangsläufig denselben Layout- oder Größenregeln wie die primäre Tabelle der Optimierungspotenziale.

Das frühere Arbeitsblatt `Opportunity Details` ist nicht Bestandteil der aktuellen Arbeitsmappenstruktur.

Die detaillierte Methodik ist im folgenden Dokument beschrieben:

[Bericht zu CTR-Optimierungspotenzialen](CTR_OPPORTUNITIES_REPORT.de.md)

## 13. CTR-Leistungsbericht

Die Arbeitsmappe des CTR-Leistungsberichts wird unter folgendem Pfad gespeichert:

```text
reports/ctr_performance/ctr_performance_analysis.xlsx
```

Die Arbeitsmappe enthält zwei Arbeitsblätter.

Arbeitsblattnamen, Spaltenüberschriften, kategoriale Bezeichnungen und Glossarinhalte werden durch den Adapter des Leistungsberichts lokalisiert.

| Arbeitsblatt | Zweck |
|---|---|
| All Pages | Leistungs- und Vergleichskennzahlen auf Seitenebene |
| Methodology & Glossary | Analytischer Kontext und Felddefinitionen |

Das Arbeitsblatt All Pages bietet eine umfassendere analytische Sicht als der Bericht zu Optimierungspotenzialen. Die drei Schwellenwerte für Optimierungspotenziale aus der Eingabearbeitsmappe filtern weder seine Zeilen noch verändern sie seine analytischen Schätzungen.

Seine Felder umfassen:

- Aktuelle Leistung in den Suchergebnissen
- Historische Leistungsvergleiche
- Aktuelle Vergleiche mit vergleichbaren Seiten
- Statistische Referenz-CTR
- Historisch erwartete CTR
- Durch Machine Learning geschätzte erwartete CTR
- Impressionsabdeckung des Machine-Learning-Modells
- CTR-Differenzen mit Vorzeichen

Die Arbeitsblattdefinition und das Glossar werden unter folgendem Pfad verwaltet:

```text
src/reporting/definitions/ctr_performance.py
```

Die detaillierte analytische Methodik ist im folgenden Dokument beschrieben:

[CTR-Leistungsbericht](CTR_PERFORMANCE_REPORT.de.md)

## 14. Datenvalidierungsbericht

Die Arbeitsmappe zur Datenvalidierung wird unter folgendem Pfad gespeichert:

```text
reports/data_validation_report.xlsx
```

Ihr Zweck besteht darin, die Qualität und den Verarbeitungsstatus der Eingabedatensätze zu dokumentieren.

Der Bericht enthält unter anderem folgende Informationen:

- Anzahl der Eingabedatensätze
- Anzahl der akzeptierten Datensätze
- Anzahl der abgelehnten Datensätze
- Doppelte Datensätze
- Fehlende und ungültige Werte
- Statistiken zur Verarbeitung der Quelldateien
- Verarbeitungsdetails

Der Validierungsbericht wird durch die Datenvalidierungsinfrastruktur erzeugt.

Seine zentrale Implementierung befindet sich unter:

```text
src/data/validation/validation_report.py
```

Die Validierungsarbeitsmappe verfügt über eine eigene Erstellungslogik und wird nicht vollständig durch die gemeinsame CTR-Reporting-Engine verwaltet.

Der Validierungsbericht bleibt unabhängig von der ausgewählten analytischen Berichtssprache auf Englisch.

## 15. CSV-Ausgaben

Die aktuelle Anwendung stellt implementierte CSV-Ausgaben über spezifische analytische Arbeitsabläufe bereit.

### 15.1 CSV-Ausgabe der CTR-Optimierungspotenziale

```text
reports/seo_opportunities/ctr_opportunities.csv
```

Diese Ausgabe unterstützt die detaillierte technische Untersuchung analytischer Ergebnisse auf Seitenebene.

Sie enthält zusätzliche Diagnosefelder, die nicht zwangsläufig in der Excel-Arbeitsmappe angezeigt werden.

### 15.2 Machine-Learning-CSV

```text
reports/ctr_ml/ctr_ml_analysis.csv
```

Diese Ausgabe enthält tägliche analytische Beobachtungen und CTR-Schätzungen, die durch den Machine-Learning-Arbeitsablauf erzeugt werden.

Sie unterstützt:

- Diagnose von Vorhersagen
- Untersuchung historischer Referenzwerte
- Überprüfung der Modellausgaben
- Weiterführende numerische Analysen

### 15.3 Verantwortlichkeiten von Excel- und CSV-Ausgaben

| Merkmal | Excel | CSV |
|---|---|---|
| Geschäftsorientierte Darstellung | Ja | Eingeschränkt |
| Mehrere Arbeitsblätter | Ja | Nein |
| Hyperlinks und Anzeigeformatvorlagen | Ja | Nein |
| Detaillierte analytische Diagnosen | Ausgewählte Felder | Umfangreichere Feldabdeckung |
| Programmatische Weiterverarbeitung | Unterstützt | Besser geeignet |
| Für Menschen lesbare Zusammenfassungen | Ja | Eingeschränkt |

CSV-Dateien unterliegen nicht der Zeilenbegrenzung von Excel-Arbeitsblättern.

Das Öffnen einer großen CSV-Datei in Excel kann jedoch dazu führen, dass der vollständige Datensatz nicht angezeigt wird.

Große analytische CSV-Dateien sollten mit Python oder anderen geeigneten Datenverarbeitungswerkzeugen untersucht werden.

### 15.4 Sprachunabhängigkeit

CSV-Ausgabedateinamen, Spaltenbezeichner und analytische Werte werden nicht lokalisiert.

Dadurch bleiben stabile Ausgabeverträge für die programmatische Weiterverarbeitung erhalten.

Die Auswahl der Berichtssprache beeinflusst die Darstellung analytischer Excel-Arbeitsmappen und nicht die zugrunde liegenden CSV-Datensätze.

## 16. Hinzufügen eines neuen Berichts

Neue analytische Berichte sollten die gemeinsame Reporting-Infrastruktur wiederverwenden, sofern dies angemessen ist.

### Schritt 1: Analytische Berechnungen implementieren

Analytische Berechnungen sollten im entsprechenden Analysemodul verbleiben.

```text
src/analysis/
```

Der Excel-Exporter sollte keine berichtsspezifischen statistischen Berechnungen oder Machine-Learning-Berechnungen enthalten.

### Schritt 2: Berichtsstruktur definieren

Eine Berichtsdefinition mit den erforderlichen Spalten und Arbeitsblättern erstellen.

```text
src/reporting/definitions/
```

Beispiel:

```python
from src.reporting.schemas import Column, Sheet


def definition():
    return Sheet(
        name="Example Report",
        columns=(
            Column("page", "Pages", "url"),
            Column("impressions", "Impressions", "integer"),
            Column("clicks", "Clicks", "integer"),
            Column("ctr", "CTR", "percent", precision=1),
        ),
    )
```

### Schritt 3: Berichtsdatensätze vorbereiten

Analytische Ergebnisse in Datensätze konvertieren, die den definierten Spaltenschlüsseln entsprechen.

Sicherstellen, dass die numerischen Einheiten mit den ausgewählten Anzeigetypen kompatibel sind.

Beispielsweise müssen prozentformatierte Berichtsfelder der Prozentskalenkonvention der Berichtsschicht entsprechen.

### Schritt 4: Arbeitsmappe erzeugen

Die gemeinsame Reporting-Engine verwenden.

```python
from src.reporting.engine import excel_report

exporter = excel_report()

exporter.table(
    definition(),
    [
        {
            "page": "https://example.test/page/1",
            "impressions": 1000,
            "clicks": 32,
            "ctr": 3.2,
        }
    ],
)

exporter.save("reports/example_report.xlsx")
```

Dieses Beispiel demonstriert die Reporting-Schnittstelle anhand synthetischer Daten.

Der CTR-Wert ist bereits auf der Prozentskala angegeben.

### Schritt 5: Lokalisierung integrieren

Stabile analytische Feldbezeichner und übersetzte Anzeigebezeichnungen verwenden.

Die erforderlichen Übersetzungsschlüssel zu jedem unterstützten Übersetzungskatalog hinzufügen.

Arbeitsblattnamen, Spaltenüberschriften, kategoriale Anzeigewerte, Methodikbeschreibungen und Berichtsmeldungen lokalisieren, sofern dies erforderlich ist.

Numerische Werte, analytische Einheiten und Hyperlinkziele beibehalten.

Native Excel-Datums- und Zahlentypen verwenden, sofern dies angemessen ist.

### Schritt 6: Bericht dokumentieren

Folgende Aspekte dokumentieren:

- Zweck des Berichts
- Eingabedaten
- Analytische Methodik
- Ausgabefelder
- Konfiguration
- Interpretation
- Einschränkungen

### Schritt 7: Automatisierte Tests hinzufügen

Neue Berichte sollten Tests enthalten, die folgende Aspekte abdecken:

- Arbeitsblattnamen
- Spaltenreihenfolge
- Feldzuordnung
- Numerische Formatierung
- Fehlende Werte
- URL-Hyperlinks
- Verhalten der Spaltenbreitenberechnung
- Erstellung von Arbeitsmappen


## 17. Tests und Qualitätssicherung

Die Reporting-Infrastruktur wird durch automatisierte Tests abgedeckt.

Relevante Testbereiche umfassen:

- Spaltendefinitionen
- Berichtsstruktur
- Erstellung von Excel-Arbeitsmappen
- Numerische Anzeigeformatierung
- Prozentformatierung
- URL-Dekodierung
- Hyperlinkziele
- Dynamische Berechnung der Spaltenbreiten
- Vorrang expliziter Spaltenbreiten
- Begrenzungen der minimalen und maximalen Spaltenbreite
- Begrenzungen der URL-Spaltenbreite
- Mehrzeilige Anzeigeinhalte
- Beibehaltung numerischer Zellwerte
- Vollständigkeit der Übersetzungskataloge
- Kompatibilität der Formatierungsplatzhalter
- Sprachauswahl und Abruf von Übersetzungen
- Arbeitsblattrichtung und Zellenausrichtung
- Lokalisierte Datums- und Zahlenformatierung
- Native Excel-Datums- und Zahlentypen
- Erstellung lokalisierter analytischer Berichte
- Behandlung fehlender Übersetzungsschlüssel
- Darstellung leerer Arbeitsblätter für Optimierungspotenziale
- Validierung, Vorrang und Rückfallverhalten der Spracheinstellungen und Schwellenwerte aus der Eingabearbeitsmappe
- Gemeinsame Konfigurationsauflösung bei standardmäßiger und eigenständiger Berichtsausführung

Die spezifischen Tests für Überschreibungen aus der Eingabearbeitsmappe befinden sich in `tests/test_user_input_overrides.py` und `tests/test_user_input_integration.py`.

Die vollständige Testsuite des Projekts kann mit folgendem Befehl ausgeführt werden:

```bash
python -m pytest -q
```

Der letzte dokumentierte vollständige Testlauf des Projekts ergab folgende Ergebnisse:

| Kennzahl | Ergebnis |
|---|---:|
| Erfolgreiche Tests | 1,001 |
| Erfolgreiche Subtests | 7 |
| Fehlgeschlagene Tests | 0 |

Die Reporting-Tests überprüfen das Implementierungsverhalten und die Ausgabeverträge.

Sie weisen weder die Genauigkeit noch die kausale Wirksamkeit der zugrunde liegenden SEO-Schätzungen nach.

### 17.1 Validierung mehrsprachiger Berichte

Die analytischen Excel-Berichte wurden auf Englisch, Persisch und Deutsch unter Verwendung identischer Eingabedaten und analytischer Einstellungen erstellt.

| Validierungskennzahl | Ergebnis |
|---|---:|
| Unterstützte Sprachen | 3 |
| Erstellte analytische Arbeitsmappen | 6 |
| Arbeitsblattvergleiche | 14 |
| Erfolgreiche Arbeitsblattvergleiche | 14 |
| Festgestellte Abweichungen | 0 |

Der Vergleich überprüfte:

- Arbeitsblattstruktur und Abmessungen.
- Numerische Werte innerhalb der definierten Vergleichstoleranz.
- Zelldatentypen.
- Native Datumswerte und anwendbare Datumsformate.
- Hyperlinkziele.
- Arbeitsblattrichtung.
- Bereiche zusammengeführter Zellen.
- Ausgewählte übersetzte Überschriften und kategoriale Werte.
- Anwendbare Formatierungsanforderungen.

Alle drei Sprachen lieferten dieselben aggregierten analytischen Ergebnisse:

| Analytische Kennzahl | Ergebnis |
|---|---:|
| Analysierte Seiten | 2,359 |
| Geeignete Optimierungspotenziale | 82 |
| Geschätzte zusätzliche Klicks | Ungefähr 4,946 |

Die gerätespezifischen Arbeitsblätter enthielten im Validierungsdatensatz keine Beobachtungen auf Geräteebene.

Der automatisierte Vergleich allein weist weder die semantische Korrektheit sämtlicher Übersetzungen noch die visuelle Lesbarkeit jeder einzelnen Zelle nach.

### 17.2 Validierung der Überschreibungen aus der Eingabearbeitsmappe

Drei standardmäßige Anwendungsausführungen wurden mit demselben vorbereiteten Datensatz und unveränderter technischer Konfiguration durchgeführt:

| Einstellung oder Ergebnis | Ursprüngliche Standardwerte | Strengere Überschreibungen | Wiederhergestellte Standardwerte |
|---|---:|---:|---:|
| Berichtssprache | en | de | en |
| Mindestanzahl zusätzlicher Klicks | 25 | 75 | 25 |
| Relativer Klickschwellenwert | 0.1% | 0.3% | 0.1% |
| Mindestverbesserung der CTR | 0,5 Prozentpunkte | 1,5 Prozentpunkte | 0,5 Prozentpunkte |
| Analysierte Seiten | 2,359 | 2,359 | 2,359 |
| Geeignete Optimierungspotenziale | 82 | 14 | 82 |
| Geschätzte zusätzliche Klicks | 4,945.78 | 1,881.69 | 4,945.78 |

Die Ausführung mit strengeren Einstellungen behielt die Abmessungen der diagnostischen CSV-Datei (2.359 Zeilen und 49 Spalten) sowie die Spaltenbezeichner bei. Von den 49 Spalten blieben 38 unverändert, während sich 11 Spalten in der kombinierten Eignungs- und Priorisierungsschicht änderten. Beide analytischen Berichte wurden erfolgreich erstellt.

Nach der Wiederherstellung der Standardwerte stimmten sämtliche CSV-Werte exakt mit der ursprünglichen Ausführung überein. Auch die Arbeitsblattnamen und Zellwerte beider analytischer Excel-Arbeitsmappen entsprachen ihren ursprünglichen Werten. Dieser Vergleich wurde mit `data_only=True` durchgeführt und überprüfte weder Formatierungen noch Formeln oder die binäre Identität der Dateien. Die ursprüngliche Referenzausführung wurde mit der neuen Implementierung erzeugt. Daher handelt es sich um eine Wiederholbarkeitsprüfung und nicht um einen direkten Vergleich mit einer früheren Anwendungsversion.

## 18. Datenschutz

Erstellte analytische Berichte können sensible Geschäftsinformationen enthalten.

Beispiele hierfür sind:

- Website-URLs
- Leistungskennzahlen aus Suchergebnissen
- Historische Leistungsdaten
- Geschätzte Optimierungspotenziale
- Analytische Diagnosedaten auf Seitenebene

Erstellte Berichte sollten außerhalb des öffentlichen Repositorys verbleiben, sofern ihre Inhalte nicht überprüft und ihre Veröffentlichung ausdrücklich genehmigt wurden.

Die alleinige Anonymisierung von Seiten-URLs entfernt nicht zwangsläufig sämtliche sensiblen Geschäftsinformationen.

Öffentliche Beispielberichte sollten synthetische oder entsprechend autorisierte und überprüfte anonymisierte Daten verwenden.

## 19. Zukünftige Exportinfrastruktur

Die Berichtsarchitektur enthält Module, die für zukünftige Exportfunktionen vorgesehen sind.

Mögliche Erweiterungen umfassen:

- Generischen CSV-Export
- Parquet-Export
- Integration analytischer Datenbanken
- API-basiertes Reporting
- Integration von Business-Intelligence-Werkzeugen

Die aktuelle generische Reporting-Engine unterstützt Excel.

Die bestehenden analysespezifischen CSV-Ausgaben sind funktionsfähig. Der generische CSV-Exporter ist jedoch nicht Bestandteil des aktuellen operativen Arbeitsablaufs.

Datenbank-, Parquet- und API-Exporter dürfen nicht als implementierte Funktionen dargestellt werden, solange ihre Funktionalität nicht entwickelt und getestet wurde.

Zukünftige strukturierte Ausgaben könnten Werkzeuge wie die folgenden unterstützen:

- Tableau
- Power BI
- Looker Studio
- Analytische Datenbanken

Die formatierte Excel-Arbeitsmappe ist nicht als primäre, maßgebliche analytische Datenquelle vorgesehen.

## 20. Aktuelle Einschränkungen

- Excel-Spaltenbreiten werden näherungsweise berechnet.
- Berichtsspezifische Schätzungen der Zeilenhöhe entsprechen keinen exakten AutoFit-Berechnungen.
- Lokalisierte numerische Trennzeichen in Excel hängen von den regionalen Einstellungen ab.
- Alle derzeit unterstützten Datumsformate verwenden den gregorianischen Kalender.
- Zusätzliche Sprachen können eigene Richtungs- und Formatierungsregeln erfordern.
- Automatisierte Vergleiche überprüfen nicht sämtliche übersetzten Textwerte.
- Einige berichtsspezifische Arbeitsblätter verwenden explizite Layouteinstellungen.
- Excel besitzt Einschränkungen hinsichtlich der Arbeitsblattgröße.
- Angezeigte Werte können gerundet werden.
- Die Summe einzeln für die Anzeige gerundeter Werte kann von der Rundung des aggregierten analytischen Ergebnisses abweichen.
- Berichtsspezifische Adapter müssen die korrekten numerischen Einheitenkonventionen einhalten.
- Die Darstellung fehlender Werte kann zwischen Berichten variieren.
- Die generische Reporting-Engine unterstützt derzeit ausschließlich Excel.
- Die erzeugten Berichte weisen keine kausalen Verbesserungen der SEO-Leistung nach.
- Zusätzliche Exportinfrastrukturen bleiben außerhalb des aktuellen operativen Arbeitsablaufs.

## 21. Implementierungsreferenz

| Erforderliche Änderung | Relevante Datei |
|---|---|
| Benutzerkonfigurierbare Berichtssprache und Schwellenwerte für Optimierungspotenziale | `User_Inputs.xlsx` |
| Einlesen und Validieren der Eingabearbeitsmappe | `src/user_inputs/manager.py` |
| Technische Rückfallkonfiguration | `config/config.toml` |
| Effektive Konfiguration und Sprachauflösung | `config/settings.py` |
| Integration der Berichtsausführung | `run_ctr_opportunities.py`, `run_ctr_performance.py` |
| Abruf von Übersetzungen und lokalisierte Formatierung | `src/presentation/localization.py` |
| Übersetzungskataloge | `src/presentation/translations/` |
| Lokalisierung des Leistungsberichts | `src/reporting/definitions/performance_localization.py` |
| Pfade für Quellcode und portable Anwendung | `config/paths.py` |
| Gemeinsames Excel-Erscheinungsbild | `src/reporting/styles.py` |
| Dynamische Berechnung der Spaltenbreiten | `src/reporting/styles.py` |
| Standardwerte der Berichtskonfiguration | `config/reporting.toml` |
| Gemeinsame Konvertierung von Anzeigewerten | `src/reporting/formatters.py` |
| Spalten- und Arbeitsblattverträge | `src/reporting/schemas.py` |
| Reporting-Engine | `src/reporting/engine.py` |
| Erstellung von Excel-Arbeitsmappen | `src/reporting/exporters/excel.py` |
| Spalten des Berichts zu Optimierungspotenzialen | `src/reporting/definitions/ctr_opportunities.py` |
| Spalten und Glossar des Leistungsberichts | `src/reporting/definitions/ctr_performance.py` |
| Datenaufbereitung für den Bericht zu Optimierungspotenzialen | `src/analysis/seo_opportunities/ctr/reporting.py` |
| Arbeitsmappe zur Datenvalidierung | `src/data/validation/validation_report.py` |

## 22. Zugehörige Dokumentation

- [Architektur und Datenfluss](ARCHITECTURE_AND_DATA_FLOW.de.md)
- [Bericht zu CTR-Optimierungspotenzialen](CTR_OPPORTUNITIES_REPORT.de.md)
- [CTR-Leistungsbericht](CTR_PERFORMANCE_REPORT.de.md)
- [Machine Learning](MACHINE_LEARNING.de.md)
- [Benutzerhandbuch](USER_GUIDE.de.md)
