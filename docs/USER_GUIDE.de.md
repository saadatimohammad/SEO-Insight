
# Benutzerhandbuch

[English](USER_GUIDE.md) | [فارسی](USER_GUIDE.fa.md) | **Deutsch**

## 1. Einführung

SEO Insight ist eine Python-basierte Anwendung, die Daten aus der Google Search Console analysiert, um Möglichkeiten zur Verbesserung der organischen Suchleistung zu identifizieren.

Die Anwendung stellt zwei zentrale analytische Berichte bereit:

- Bericht zu CTR-Optimierungspotenzialen (CTR Opportunities Report)
- CTR-Leistungsbericht (CTR Performance Report)

Sie kombiniert statistische Analysen, historische Leistungsanalysen und maschinelles Lernen, um Referenzwerte für die Klickrate zu schätzen und Seiten zu identifizieren, die von einer weiterführenden SEO-Untersuchung profitieren könnten.

Die analytischen Excel-Berichte unterstützen Englisch, Persisch und Deutsch.

Dieses Benutzerhandbuch beschreibt die Installation, Konfiguration und Verwendung der Anwendung mit den Daten Ihrer eigenen Website.

## 2. Systemanforderungen

SEO Insight unterstützt sowohl die Ausführung aus dem Quellcode als auch die portable Ausführung unter Windows.

### 2.1 Ausführung aus dem Quellcode

Stellen Sie vor der Ausführung von SEO Insight aus dem Quellcode sicher, dass folgende Voraussetzungen erfüllt sind:

- Python 3.13
- Git, sofern das Repository geklont werden soll
- Ein Terminal oder eine Kommandozeilenumgebung
- Eine Excel-kompatible Tabellenkalkulationssoftware
- Leistungsdaten aus der Google Search Console
- Ausreichend verfügbarer Arbeitsspeicher und Festplattenspeicher

Das Projekt wurde mit Python 3.13 unter Windows entwickelt.

Die Kompatibilität mit anderen Python-Versionen und Betriebssystemen wurde nicht umfassend validiert.

Für den aktuellen analytischen Workflow ist kein MySQL-Server erforderlich.

Es werden weder Google-API-Zugangsdaten noch Abonnements externer Machine-Learning-APIs benötigt.

### 2.2 Portable Windows-Ausführung

Die portable Anwendung ist so konzipiert, dass sie die Python-Laufzeitumgebung und alle erforderlichen Abhängigkeiten enthält.

Zu den Voraussetzungen gehören:

- Eine kompatible 64-Bit-Windows-Umgebung.
- Ausreichend verfügbarer Arbeitsspeicher und Festplattenspeicher.
- Berechtigung zur Ausführung der Anwendung.
- Schreibzugriff auf das Anwendungsverzeichnis.
- Eine Excel-kompatible Tabellenkalkulationssoftware.
- Kompatible Eingabedaten aus der Google Search Console.

Für die portable Ausführung sind weder eine separate Python-Installation noch eine Git-Installation oder eine virtuelle Umgebung erforderlich.

Eine frühere portable Version wurde erfolgreich in Windows Sandbox ohne separate Python-Installation getestet.

Die portable Version mit mehrsprachiger Berichterstellung und aktualisierter Excel-Konfiguration muss vor der öffentlichen Veröffentlichung neu erstellt und validiert werden.

## 3. Installation

Die Abschnitte 3.1 bis 3.5 beschreiben die Installation aus dem Quellcode. Abschnitt 3.6 beschreibt die portable Installation.

### 3.1 Projekt beziehen

Laden Sie das SEO-Insight-Repository von GitHub herunter oder klonen Sie es.

Kopieren Sie zum Klonen des Repositorys dessen GitHub-HTTPS-URL und führen Sie folgenden Befehl aus:

```bash
git clone <repository-url>
```

Ersetzen Sie `<repository-url>` durch die tatsächliche URL des Repositorys.

Wechseln Sie anschließend in das heruntergeladene Projektverzeichnis.

Alternativ können Sie das Repository als ZIP-Archiv herunterladen und dessen Inhalt entpacken.

### 3.2 Virtuelle Umgebung erstellen

Die Verwendung einer separaten Python-Umgebung wird empfohlen, um Konflikte zwischen den Abhängigkeiten verschiedener Projekte zu vermeiden.

#### Windows

```powershell
py -3.13 -m venv .venv
```

Aktivieren Sie die Umgebung in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

#### Linux und macOS

```bash
python3.13 -m venv .venv
```

Aktivieren Sie die Umgebung:

```bash
source .venv/bin/activate
```

### 3.3 Python-Umgebung überprüfen

```bash
python --version
```

Die angezeigte Python-Version sollte der vorgesehenen Projektumgebung entsprechen.

### 3.4 Abhängigkeiten installieren

Aktualisieren Sie pip:

```bash
python -m pip install --upgrade pip
```

Installieren Sie anschließend die Projektabhängigkeiten:

```bash
python -m pip install -r requirements.txt
```

Die Datei mit den Abhängigkeiten befindet sich im Hauptverzeichnis des Projekts.

### 3.5 Installation überprüfen

Führen Sie die automatisierte Testsuite aus:

```bash
python -m pytest -q
```

Die Tests helfen dabei, zu überprüfen, ob sich die Anwendungskomponenten in der installierten Umgebung wie erwartet verhalten.

Beheben Sie Probleme mit Abhängigkeiten oder fehlgeschlagenen Tests, bevor Sie analytische Berichte erstellen.

### 3.6 Portable Windows-Installation

Sobald eine validierte portable Version verfügbar ist:

1. Laden Sie das Windows-Release-Archiv herunter.
2. Entpacken Sie das gesamte Archiv in ein lokales Verzeichnis mit Schreibberechtigung.
3. Bewahren Sie die ausführbare Datei und alle unterstützenden Dateien zusammen auf. Installieren Sie bei Bedarf das [Microsoft Visual C++ Redistributable (x64)](https://aka.ms/vc14/vc_redist.x64.exe).
4. Konfigurieren Sie die Anwendung gemäß den Anweisungen in den Abschnitten 6 und 7.
5. Stellen Sie kompatible Eingabedaten bereit.
6. Starten Sie `Run SEO Insight.bat`.

Verschieben Sie die ausführbare Datei nicht aus ihrer zugehörigen Verzeichnisstruktur.

Die portable Anwendung verwendet externe Konfigurationsdateien, Übersetzungskataloge und Benutzereingabedateien.

Eine separate Python-Installation oder die Aktivierung einer virtuellen Umgebung ist nicht erforderlich. Das Microsoft Visual C++ Redistributable (x64) wird benötigt. Das Startskript kopiert die benötigten Laufzeit-DLLs aus Windows in das Anwendungsverzeichnis. Verwenden Sie stets das Startskript, anstatt die ausführbare Datei direkt zu starten.

Windows-Sicherheitsrichtlinien können die Ausführung nicht signierter Anwendungen blockieren. Deaktivieren Sie Sicherheitsfunktionen nicht ausschließlich zum Ausführen von SEO Insight.

## 4. Google-Search-Console-Daten vorbereiten

### 4.1 Erforderliche Daten

Der aktuelle analytische Workflow benötigt tägliche Leistungsdaten aus der Google Search Console auf Seitenebene.

Die erforderlichen Dimensionen sind:

- Landingpage (Landing Page)
- Datum (Date)

Die erforderlichen Messwerte sind:

- Impressionen (Impressions)
- Klicks (Clicks)
- Klickrate (CTR)
- Durchschnittliche Position (Average Position)

Das Projekt wurde mit Daten entwickelt, die über Looker Studio exportiert wurden.

Andere Datenquellen können verwendet werden, sofern ihre Dateien dem unterstützten Eingabeschema entsprechen.

### 4.2 Daten über Looker Studio exportieren

Ein typischer Datenexport umfasst folgende Schritte:

1. Öffnen Sie Looker Studio.
2. Verbinden Sie die entsprechende Google-Search-Console-Property.
3. Wählen Sie die Datenquelle `URL Impression`.
4. Erstellen Sie eine Tabelle mit den erforderlichen Dimensionen und Messwerten.
5. Wählen Sie den verfügbaren historischen Zeitraum aus.
6. Exportieren Sie die Tabelle als CSV-Datei.

Stellen Sie beim Export sicher, dass die ausgewählten Dimensionen tägliche Beobachtungen auf Seitenebene erzeugen.

Fügen Sie den standardmäßigen Eingabedaten auf Seitenebene keine zusätzlichen Dimensionen wie Suchanfrage, Land oder Gerät hinzu, sofern die Daten nicht zuvor korrekt aggregiert wurden.

Zusätzliche Dimensionen können mehrere Datensätze für dieselbe Seite und dasselbe Datum erzeugen.

Exportieren Sie große Datensätze in kleineren Zeitabschnitten und legen Sie die resultierenden Dateien im selben Eingabeverzeichnis ab.

Überprüfen Sie, ob der Exportprozess Daten möglicherweise unbemerkt abgeschnitten hat.

### 4.3 Erforderliche Spalten

Der standardisierte Seitendatensatz enthält folgende Felder:

| Spalte | Beschreibung |
|---|---|
| `landing_page` | Vollständige URL der Webseite |
| `date` | Beobachtungsdatum |
| `impressions` | Anzahl der Impressionen in den Suchergebnissen |
| `clicks` | Anzahl der organischen Suchklicks |
| `CTR` | Beobachtete Klickrate |
| `avg_position` | Durchschnittliche Position in den Suchergebnissen |

Zu den unterstützten alternativen Spaltennamen gehören:

| Quellspalte | Standardisierte Spalte |
|---|---|
| `url_clicks` | `clicks` |
| `url_ctr` | `CTR` |
| `site_ctr` | `CTR` |
| `average_position` | `avg_position` |

Die Spaltennamen werden während der Datenaufbereitung standardisiert.

Für manuell vorbereitete Datensätze wird die Verwendung der standardisierten Spaltennamen empfohlen.

### 4.4 Beispiel einer Eingabedatei

Das folgende Beispiel verwendet synthetische Daten.

```csv
landing_page,date,impressions,clicks,CTR,avg_position
https://example.test/blog/article-1,2026-09-01,1000,30,0.03,5.2
https://example.test/blog/article-1,2026-09-02,1200,48,0.04,4.8
https://example.test/item/product-1,2026-09-01,500,10,0.02,7.3
https://example.test/collection/category-1,2026-09-01,800,24,0.03,6.1
```

Die CTR wird als Dezimalanteil dargestellt:

```text
0.03 = 3%
```

Das Beispiel veranschaulicht ausschließlich die erforderliche Datenstruktur.

Es enthält nicht genügend historische Beobachtungen, um ein aussagekräftiges Machine-Learning-Modell zu trainieren.

### 4.5 Anforderungen an die Datenqualität

Die bereitgestellten Daten sollten folgende Bedingungen erfüllen:

- Datumsangaben müssen gültig sein.
- Landingpage-URLs müssen gültig sein.
- Impressionen dürfen nicht negativ sein.
- Klicks dürfen nicht negativ sein.
- Die Anzahl der Klicks darf die Anzahl der Impressionen nicht überschreiten.
- Die CTR muss nach der Normalisierung zwischen null und eins liegen.
- Die durchschnittliche Suchposition muss gültig sein.
- Jede Kombination aus Landingpage und Datum sollte eine eindeutige Beobachtung darstellen.

Die Datenaufbereitungspipeline validiert und standardisiert Eingabedatensätze vor der analytischen Verarbeitung.

Ungültige oder doppelte Datensätze können gemäß den implementierten Validierungsregeln abgelehnt oder entfernt werden.

### 4.6 Empfohlene historische Daten

Die Anwendung verwendet historische Beobachtungen für:

- Statistische Vergleiche ähnlicher Seiten
- Historische CTR-Vergleiche
- Training von Machine-Learning-Modellen
- Rollierende historische Merkmale

Die Machine-Learning-Komponente verwendet folgende historische Zeitfenster:

| Zeitfenster | Dauer |
|---|---:|
| Kurzfristig | 28 Tage |
| Mittelfristig | 84 Tage |
| Langfristig | 182 Tage |
| Erweitert | 364 Tage |

Sofern verfügbar, wird empfohlen, etwa zwölf Monate oder mehr an historischen Daten vor Beginn des Evaluierungszeitraums bereitzustellen.

Dies ist eine Empfehlung und keine zwingende Mindestanforderung.

Kürzere Datensätze können ebenfalls verwendbar sein. Die historische Abdeckung und die Zuverlässigkeit des Modells können jedoch eingeschränkt sein.

Für das Training des Produktivmodells müssen ausreichend Daten vor dem ausgewählten Evaluierungszeitraum vorhanden sein.

## 5. Verzeichnisstruktur der Eingabedaten

Legen Sie Eingabedateien auf Seitenebene im folgenden Verzeichnis ab:

```text
data/raw/data_studio/pages/
```

Erstellen Sie dieses Verzeichnis, falls es im heruntergeladenen Repository nicht vorhanden ist.

Beispielstruktur:

```text
data/
└── raw/
    └── data_studio/
        └── pages/
            ├── pages_2025_06.csv
            ├── pages_2025_07.csv
            ├── pages_2025_08.csv
            └── pages_2026_09.csv
```

Die Datenaufbereitung erkennt und verarbeitet kompatible Dateien im vorgesehenen Eingabeverzeichnis.

Der standardmäßige Anwendungsworkflow bereitet den Seitendatensatz auf und speichert das bereinigte Ergebnis unter:

```text
data/processed/pages_clean.csv
```

### Weitere Datensatztypen

Die Architektur der Datenaufbereitung unterstützt auch Datensätze auf Website- und Suchanfragenebene.

```text
data/raw/data_studio/
├── site/
├── pages/
└── queries/
```

Die aktuellen analytischen CTR-Berichte benötigen jedoch ausschließlich den Datensatz auf Seitenebene.

Daten auf Website- und Suchanfragenebene sind für die standardmäßige Anwendungsausführung nicht erforderlich.

## 6. Seitentypen konfigurieren

Überprüfen Sie vor der Analyse einer neuen Website deren URL-Struktur.

SEO Insight klassifiziert Webseiten anhand konfigurierbarer URL-Muster.

Öffnen Sie folgende Datei:

```text
config/config.toml
```

Suchen Sie den folgenden Abschnitt:

```toml
[ctr_opportunities.page_type_patterns]

product = ["/item/"]
category = ["/collection/"]
article = ["/blog/"]
```

Diese Muster entsprechen den Standardeinstellungen der Website, die für die Entwicklung des Projekts verwendet wurde.

Es sollte nicht davon ausgegangen werden, dass diese Muster für jede Website geeignet sind.

Eine Website mit einer anderen URL-Struktur könnte beispielsweise folgende Muster verwenden:

```toml
[ctr_opportunities.page_type_patterns]

product = ["/products/", "/product/"]
category = ["/categories/", "/collections/"]
article = ["/blog/", "/articles/"]
```

Seiten, die keinem der konfigurierten Muster entsprechen, werden als `other` klassifiziert.

### Warum die Klassifizierung von Seitentypen wichtig ist

Produkt-, Kategorie- und Artikelseiten können unterschiedliches CTR-Verhalten aufweisen.

Die Klassifizierung der Seitentypen beeinflusst:

- Die Auswahl vergleichbarer Seiten bei statistischen Analysen
- Historische Ersatzreferenzen
- Eingabemerkmale für maschinelles Lernen
- Schwellenwerte für die Eignung von Trainingsdaten
- Mindestanforderungen an zusätzliche Klicks
- Priorisierung von Optimierungspotenzialen

Eine fehlerhafte Seitenklassifizierung kann die Aussagekraft analytischer Schätzungen beeinträchtigen.

Überprüfen Sie die konfigurierten Muster, bevor Sie eine andere Website analysieren.

### 6.1 Berichtssprache konfigurieren

Öffnen Sie die Datei `User_Inputs.xlsx` im Hauptverzeichnis des Projekts und legen Sie den Parameter `report_language` im Arbeitsblatt `Input Parameters` fest.

Wenn der Parameter fehlt oder sein Wert leer ist, verwendet die Anwendung die entsprechende Entwicklerkonfiguration in `config/config.toml`.

Wählen Sie einen der folgenden Sprachcodes:

| Sprache | Sprachcode | Arbeitsblattausrichtung | Datumsformat |
|---|---|---|---|
| Englisch | `en` | Von links nach rechts | YYYY-MM-DD |
| Persisch | `fa` | Von rechts nach links | YYYY/MM/DD |
| Deutsch | `de` | Von links nach rechts | DD.MM.YYYY |

Englisch ist die Standardsprache.

Speichern und schließen Sie die Arbeitsmappe, bevor Sie die Anwendung ausführen.

Die ausgewählte Sprache gilt für beide analytischen Excel-Berichte:

- Bericht zu CTR-Optimierungspotenzialen
- CTR-Leistungsbericht

Zu den lokalisierten Inhalten gehören:

- Arbeitsblattnamen.
- Spaltenüberschriften.
- Abschnittsüberschriften.
- Kategoriale Bezeichnungen.
- Beschreibungen der Methodik und des Glossars.
- Berichtsmeldungen.

Persische Arbeitsblätter verwenden eine Darstellung von rechts nach links. URLs behalten ihre Leserichtung von links nach rechts bei.

Alle unterstützten Sprachen verwenden gregorianische Datumsangaben.

Numerische Zellen behalten ihre numerischen Datentypen. Datumsfelder, die tatsächliche Datumsangaben darstellen, behalten ihre nativen Excel-Datumswerte.

Excel kann Dezimal- und Tausendertrennzeichen entsprechend seinen Regionaleinstellungen darstellen.

Eine Änderung der Berichtssprache beeinflusst folgende Aspekte nicht:

- Analytische Berechnungen.
- Machine-Learning-Vorhersagen.
- Eignung von Optimierungspotenzialen.
- Reihenfolge der Seiten.
- Numerische Ergebnisse.
- Hyperlink-Ziele.

Der Datenvalidierungsbericht, CSV-Schemata, Ausgabedateinamen, Konfigurationsschlüssel und Terminalmeldungen bleiben unabhängig von der ausgewählten Berichtssprache.

Die in diesem Benutzerhandbuch verwendeten Arbeitsblatt- und Spaltennamen beziehen sich auf die englischen Berichte. Bei Auswahl einer anderen Sprache werden die entsprechenden lokalisierten Bezeichnungen angezeigt.

Weitere Sprachen können durch vollständige Übersetzungskataloge ergänzt werden.

Weitere Informationen finden Sie unter [Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md).

## 7. Benutzereingaben konfigurieren

Die zentrale Benutzerkonfigurationsdatei lautet:

```text
User_Inputs.xlsx
```

Öffnen Sie die Arbeitsmappe und suchen Sie das folgende Arbeitsblatt:

```text
Input Parameters
```

Die Anwendung liest die Parameternamen aus Spalte A und die entsprechenden Werte aus Spalte B.

Benennen Sie das Arbeitsblatt nicht um und verändern Sie die Parameternamen nicht.

### 7.1 Verfügbare Parameter

| Parameter | Zulässige Werte | Zweck |
|---|---|---|
| `analysis_period_days` | Ganzzahl von 7 bis 90 | Anzahl der Kalendertage im Evaluierungszeitraum |
| `run_ctr_opportunities_analysis` | Yes / No | Analyse der CTR-Optimierungspotenziale aktivieren |
| `run_ctr_performance_analysis` | Yes / No | CTR-Leistungsanalyse aktivieren |
| `export_ctr_opportunities_excel` | Yes / No | Excel-Arbeitsmappe für Optimierungspotenziale erstellen |
| `export_ctr_opportunities_csv` | Yes / No | CSV-Datei für Optimierungspotenziale erstellen |
| `export_ctr_performance_excel` | Yes / No | Excel-Arbeitsmappe für die Leistungsanalyse erstellen |

Bei den Werten Yes und No wird nicht zwischen Groß- und Kleinschreibung unterschieden.

Die sechs oben aufgeführten Parameter sind erforderlich. Die folgenden vier Parameter sind optional:

| Parameter | Standardwert | Zulässige Werte | Zweck |
|---|---|---|---|
| `report_language` | en | Installierter Sprachcode (en, fa, de) | Sprache beider analytischer Excel-Berichte |
| `minimum_potential_clicks_absolute` | 25 | Positive Ganzzahl | Absolute Mindestanzahl geschätzter zusätzlicher Klicks |
| `minimum_potential_clicks_ratio` | 0.1% | Größer als 0 %, maximal 100 % | Relative Mindestanzahl zusätzlicher Klicks nach Seitentyp |
| `minimum_ctr_improvement` | 0.5% | 0 % bis einschließlich 100 % | Absolute Mindestverbesserung der CTR in Prozentpunkten |

Ein gültiger, nicht leerer optionaler Wert überschreibt die entsprechende Entwicklerkonfiguration für die aktuelle Ausführung.

Bei fehlenden oder leeren optionalen Werten wird die Entwicklerkonfiguration verwendet.

Ältere Arbeitsmappen, die ausschließlich die sechs erforderlichen Parameter enthalten, werden weiterhin unterstützt.

Ungültige, nicht leere Werte führen zu einem Validierungsfehler, anstatt unbemerkt auf Standardwerte zurückzugreifen.

Prozentwerte können als Excel-Prozentwerte, Prozentangaben in Textform (beispielsweise `0.1%`) oder Dezimalanteile (beispielsweise `0.001`) eingegeben werden.

Für die Mindestverbesserung der CTR bedeutet `0.5%` oder `0.005` eine Verbesserung um 0,5 Prozentpunkte, beispielsweise einen Anstieg von 2 % auf 2,5 %.

Doppelte oder unbekannte Parameternamen werden nicht akzeptiert.

### 7.2 Analysezeitraum

Der Analysezeitraum bestimmt, wie viele der jüngsten Kalendertage ausgewertet werden.

Beispiele:

| Wert | Typischer Anwendungsfall |
|---:|---|
| 7 | Kurzfristige Leistungsuntersuchung |
| 14 | Überwachung der jüngsten Leistung |
| 30 | Analyse auf monatlicher Zeitskala |
| 60 | Längerfristiger Leistungsvergleich |
| 90 | Untersuchung auf vierteljährlicher Zeitskala |

Der Evaluierungszeitraum basiert auf dem jüngsten geeigneten Beobachtungsdatum im Datensatz.

Er basiert nicht notwendigerweise auf dem aktuellen Systemdatum.

Wenn die jüngste geeignete Beobachtung beispielsweise vom 30. September 2026 stammt, umfasst ein Evaluierungszeitraum von 30 Tagen den Zeitraum vom 1. bis zum 30. September 2026.

Ein Zeitraum von 30 Tagen entspricht nicht immer einem Kalendermonat.

### 7.3 Empfohlene Konfiguration für die erste Ausführung

Die folgende Konfiguration aktiviert beide analytischen Berichte und alle vom Benutzer auswählbaren Exporte.

| Parameter | Beispielwert |
|---|---|
| `analysis_period_days` | 30 |
| `run_ctr_opportunities_analysis` | Yes |
| `run_ctr_performance_analysis` | Yes |
| `export_ctr_opportunities_excel` | Yes |
| `export_ctr_opportunities_csv` | Yes |
| `export_ctr_performance_excel` | Yes |
| `report_language` | en |
| `minimum_potential_clicks_absolute` | 25 |
| `minimum_potential_clicks_ratio` | 0.1% |
| `minimum_ctr_improvement` | 0.5% |

Speichern und schließen Sie die Arbeitsmappe, bevor Sie die Anwendung ausführen.

### 7.4 Validierung der Konfiguration

Die Anwendung validiert die Benutzereinstellungen vor Beginn des analytischen Workflows.

Es gelten folgende Regeln:

- Der Analysezeitraum muss eine Ganzzahl zwischen 7 und 90 sein.
- Für die Auswahl von Berichten und Exporten müssen die Werte Yes oder No verwendet werden.
- Alle erforderlichen Parameter müssen vorhanden sein.
- Parameternamen dürfen weder doppelt noch unbekannt sein.
- Eine nicht leere Berichtssprache muss einem installierten Übersetzungskatalog entsprechen. Bei Sprachcodes wird nicht zwischen Groß- und Kleinschreibung unterschieden.
- Der absolute Mindestschwellenwert für Klicks muss eine positive Ganzzahl sein.
- Der relative Mindestschwellenwert für Klicks muss größer als 0 % sein und darf 100 % nicht überschreiten.
- Die Mindestverbesserung der CTR muss zwischen 0 % und 100 % einschließlich beider Grenzen liegen.
- Fehlende oder leere optionale Parameter verwenden die Standardwerte der Entwicklerkonfiguration. Ungültige, nicht leere Werte werden abgelehnt.
- Wenn die Analyse der CTR-Optimierungspotenziale aktiviert ist, muss mindestens ein entsprechender Export aktiviert sein.
- Wenn die CTR-Leistungsanalyse aktiviert ist, muss der zugehörige Excel-Export aktiviert sein.

Wenn beide Analysen deaktiviert sind, wird die Anwendung beendet, ohne bestehende Berichte zu verändern.

## 8. SEO Insight ausführen

### Ausführung aus dem Quellcode

Öffnen Sie ein Terminal im Hauptverzeichnis des Projekts.

Stellen Sie sicher, dass die vorgesehene Python-Umgebung aktiv ist.

Führen Sie folgenden Befehl aus:

```bash
python main.py
```

### Portable Windows-Ausführung

Öffnen Sie das entpackte Anwendungsverzeichnis und starten Sie die folgende Datei per Doppelklick:

```text
Run SEO Insight.bat
```

Alternativ können Sie die Anwendung über die Windows-Eingabeaufforderung ausführen:

```cmd
"Run SEO Insight.bat"
```

Die Anwendung führt den ausgewählten Workflow in beiden Ausführungsmodi automatisch durch.

Für beide Ausführungsmodi gelten dieselben Eingabedateien, Konfigurationseinstellungen, analytischen Methoden und Einstellungen der Berichtssprache.

### 8.1 Ausführungsreihenfolge

```mermaid
flowchart TD
    A[Benutzereingaben laden] --> B[Seitendaten aufbereiten]
    B --> C[Validierungsbericht erstellen]
    C --> D[Machine-Learning-Modell trainieren]
    D --> E[Gemeinsame CTR-Schätzungen erzeugen]
    E --> F{Ausgewählte Analysen}
    F --> G[CTR-Optimierungspotenziale]
    F --> H[CTR-Leistungsanalyse]
    G --> I[Ausgewählte Exporte]
    H --> I
```

Das Machine-Learning-Modell wird während der standardmäßigen Anwendungsausführung einmal trainiert.

Seine Vorhersagen auf Seitenebene werden von den ausgewählten analytischen Berichten gemeinsam verwendet.

### 8.2 Ausführungsdauer

Die Ausführungsdauer hängt von folgenden Faktoren ab:

- Größe des Datensatzes
- Anzahl der Eingabedateien
- Verfügbarer Arbeitsspeicher
- CPU-Leistung
- Umfang der historischen Daten
- Anzahl der ausgewerteten Seiten
- Ausgewählte Berichte und Exporte

Große Datensätze können erheblich mehr Verarbeitungszeit erfordern als kleinere Datensätze.

### 8.3 Bestehende Ausgabedateien

Der standardmäßige Anwendungsworkflow ermöglicht das Speichern und Überschreiben aufbereiteter Datensätze.

Die erzeugten Berichte verwenden vordefinierte Ausgabepfade.

Eine wiederholte Ausführung kann bestehende Ausgabedateien ersetzen.

Wenn frühere Berichtsversionen erhalten bleiben sollen, kopieren Sie diese vor der erneuten Ausführung der Anwendung in ein separates Archiv.

Das Deaktivieren eines Berichts führt nicht notwendigerweise zur Entfernung zuvor erzeugter Dateien.

Überprüfen Sie stets das Änderungsdatum der Ausgabedateien, um sicherzustellen, dass ein Bericht zur letzten Ausführung gehört.

## 9. Erzeugte Ausgabedateien

Abhängig von den ausgewählten Analysen und Exporten erzeugt die Anwendung folgende Dateien:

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

Die Ausgabeverzeichnisse werden bei Bedarf durch die entsprechenden Workflows erstellt.

### Übersicht der Ausgabedateien

| Datei | Zweck |
|---|---|
| `data_validation_report.xlsx` | Qualität der Eingabedaten und Verarbeitungsergebnisse |
| `ctr_opportunities.xlsx` | Priorisierte CTR-Optimierungspotenziale |
| `ctr_opportunities.csv` | Detaillierte Potenzialanalyse und diagnostische Informationen |
| `ctr_performance_analysis.xlsx` | Umfassende Leistungsanalyse auf Seitenebene |
| `ctr_ml_analysis.csv` | Tägliche historische und Machine-Learning-basierte CTR-Schätzungen |

Die Machine-Learning-CSV-Datei wird durch den gemeinsamen analytischen Workflow erzeugt. In der Arbeitsmappe für Benutzereingaben steht dafür keine separate Exportoption zur Verfügung.

## 10. Datenvalidierungsbericht überprüfen

Überprüfen Sie vor der Interpretation der analytischen Berichte die folgende Datei:

```text
reports/data_validation_report.xlsx
```

Der Validierungsbericht enthält Informationen über den Prozess der Eingabedatenaufbereitung.

Überprüfen Sie insbesondere folgende Kennzahlen und Informationen:

- Anzahl der Eingabedatensätze
- Akzeptierte Datensätze
- Abgelehnte Datensätze
- Doppelte Datensätze
- Ungültige numerische Werte
- Fehlende Werte
- Ergebnisse der Verarbeitung der Quelldateien

Eine unerwartet hohe Anzahl abgelehnter Datensätze sollte untersucht werden, bevor die analytischen Ergebnisse verwendet werden.

Ein erfolgreich erstellter Bericht bedeutet nicht notwendigerweise, dass der Quelldatensatz vollständig oder repräsentativ ist.

Die Datenqualität beeinflusst unmittelbar die Zuverlässigkeit der nachfolgenden Analysen.



## 11. Bericht zu CTR-Optimierungspotenzialen verwenden

Öffnen Sie folgende Datei:

```text
reports/seo_opportunities/ctr_opportunities.xlsx
```

### 11.1 Zusammenfassendes Arbeitsblatt

Überprüfen Sie zunächst das Arbeitsblatt Summary.

Achten Sie insbesondere auf folgende Informationen:

- Evaluierungszeitraum
- Historischer Datenzeitraum
- Anzahl der analysierten Seiten
- Anzahl der identifizierten Optimierungspotenziale
- Aktuelle Klicks und Impressionen
- Geschätzte zusätzliche Klicks
- Beispielhafte potenzielle Leistung bei Realisierung der Optimierungspotenziale

Die geschätzten zusätzlichen Klicks beschreiben ein Verbesserungspotenzial unter bestimmten analytischen Annahmen.

Diese Werte stellen keinen tatsächlich gemessenen Trafficzuwachs dar.

### 11.2 Arbeitsblatt für Optimierungspotenziale

Das Arbeitsblatt Opportunities enthält alle qualifizierten Optimierungspotenziale auf Seitenebene.

Die drei Schwellenwerte für Optimierungspotenziale in `User_Inputs.xlsx` bestimmen die Eignung von Seiten für die Aufnahme in dieses primäre Arbeitsblatt.

Der effektive Mindestschwellenwert für zusätzliche Klicks entspricht für jeden Seitentyp dem größeren Wert aus dem absoluten Mindestschwellenwert und dem relativen Schwellenwert, angewendet auf die beobachteten Klicks des jeweiligen Seitentyps im Evaluierungszeitraum.

Eine Änderung dieser Schwellenwerte kann die ausgewählte Schätzmethode, das endgültige Potenzial für zusätzliche Klicks und die Reihenfolge der Seiten verändern, ohne die unabhängigen zugrunde liegenden CTR-Schätzungen zu verändern.

| Spalte | Bedeutung |
|---|---|
| Pages | URL der Webseite |
| Position | Durchschnittliche Position in den Suchergebnissen |
| Impressions | Anzahl der Impressionen in den Suchergebnissen |
| Clicks | Aktuelle organische Klicks |
| CTR | Aktuelle Klickrate |
| Expected CTR | Ausgewählte qualifizierte Referenz-CTR |
| Estimation Method | Methode, die den ausgewählten Schätzwert liefert |
| Potential Extra Clicks | Geschätzte zusätzliche Klicks |
| Cumulative Coverage | Kumulierter Anteil am gesamten geschätzten zusätzlichen Klickpotenzial |

Die Seiten werden absteigend nach der geschätzten Anzahl zusätzlicher Klicks sortiert.

### 11.3 Schätzmethoden

Die Spalte Estimation Method gibt die für das jeweilige Optimierungspotenzial ausgewählte analytische Methode an.

Die drei möglichen Schätzmethoden sind:

- Statistische Vergleichsanalyse ähnlicher Seiten
- Historische CTR-Schätzung
- Machine-Learning-basierte Schätzung

Jede Methode wird unabhängig bewertet.

Wenn mehrere Methoden ein qualifiziertes Optimierungspotenzial identifizieren, wird die niedrigste qualifizierte erwartete CTR ausgewählt.

### 11.4 Optimierungspotenziale priorisieren

Betrachten Sie folgende beispielhafte Ergebnisse:

| Seite | Potenzielle zusätzliche Klicks | Kumulierte Abdeckung |
|---|---:|---:|
| Seite A | 500 | 50 % |
| Seite B | 300 | 80 % |
| Seite C | 150 | 95 % |
| Seite D | 50 | 100 % |

Ein Unternehmen mit begrenzten Ressourcen könnte sich dafür entscheiden, zunächst die Seiten A und B zu untersuchen.

Diese beiden Seiten machen zusammen 80 % des gesamten geschätzten zusätzlichen Klickpotenzials aus.

Alle qualifizierten Optimierungspotenziale bleiben im Bericht enthalten.

Die Anwendung entfernt Optimierungspotenziale oberhalb einer kumulierten Abdeckung von 80 % nicht automatisch.

### 11.5 Gerätespezifische Arbeitsblätter

Die Arbeitsmappe enthält außerdem folgende Arbeitsblätter:

- Mobile Opportunities
- Desktop Opportunities

Diese Arbeitsblätter benötigen kompatible Eingabedaten auf Geräteebene.

Der standardmäßige Einstiegspunkt der Anwendung stellt dem analytischen Workflow keine separaten gerätespezifischen Eingabedateien bereit.

Daher können die gerätespezifischen Arbeitsblätter keine Optimierungspotenziale enthalten.

Dies bedeutet nicht, dass die primäre Analyse auf Seitenebene fehlgeschlagen ist.

Die gerätespezifische Analyse arbeitet unabhängig von den drei benutzerkonfigurierbaren Schwellenwerten für kombinierte Optimierungspotenziale.

### 11.6 Methodik und Glossar

Überprüfen Sie das Arbeitsblatt Methodology & Glossary, um folgende Aspekte zu verstehen:

- Analytische Begriffe
- CTR-Berechnungen
- Auswahl von Optimierungspotenzialen
- Geschätzte zusätzliche Klicks
- Interpretation der Berichtswerte

Eine detaillierte technische Beschreibung der Methodik finden Sie unter:

[Bericht zu CTR-Optimierungspotenzialen](CTR_OPPORTUNITIES_REPORT.de.md)

## 12. CTR-Leistungsbericht verwenden

Öffnen Sie folgende Datei:

```text
reports/ctr_performance/ctr_performance_analysis.xlsx
```

Der CTR-Leistungsbericht bietet einen umfassenderen Überblick über die Leistung der Website.

Im Gegensatz zum primären Arbeitsblatt für Optimierungspotenziale enthält dieser Bericht alle gültigen ausgewerteten Seiten mit positiven Impressionen, unabhängig davon, ob sie als Optimierungspotenzial qualifiziert sind.

Die drei benutzerkonfigurierbaren Schwellenwerte für Optimierungspotenziale werden nicht zur Filterung dieses Berichts verwendet.

### 12.1 Arbeitsblatt für alle Seiten

Das Arbeitsblatt All Pages enthält:

- Aktuelle Impressionen und Klicks
- Aktuelle CTR
- Durchschnittliche Position in den Suchergebnissen
- Historische Leistungskennzahlen
- Vergleiche nach Seitentyp
- Vergleiche von Seiten mit ähnlichen Rankingpositionen
- Statistisch erwartete CTR
- Historisch erwartete CTR
- Durch maschinelles Lernen geschätzte CTR
- Machine-Learning-Abdeckung
- CTR-Differenzen

Verwenden Sie diesen Bericht, um sowohl leistungsstarke als auch leistungsschwache Seiten zu untersuchen.

### 12.2 CTR-Differenzen interpretieren

CTR-Differenzen im Leistungsbericht werden grundsätzlich wie folgt berechnet:

```text
Observed CTR - Reference CTR
```

Dabei wird die Referenz-CTR von der beobachteten CTR abgezogen.

| Ergebnis | Interpretation |
|---|---|
| Positiv | Die aktuelle CTR liegt über dem Referenzwert |
| Null | Die aktuelle CTR entspricht dem Referenzwert |
| Negativ | Die aktuelle CTR liegt unter dem Referenzwert |

Bei Machine-Learning-basierten Vergleichen wird die beobachtete CTR der durch das Modell abgedeckten Beobachtungen verwendet.

Eine negative Differenz bedeutet nicht notwendigerweise, dass eine Seite als Optimierungspotenzial qualifiziert ist.

### 12.3 Machine-Learning-Abdeckung interpretieren

Die Machine-Learning-Impressionsabdeckung gibt an, welcher Anteil der ausgewerteten Impressionen durch verfügbare Modellschätzungen abgedeckt wird.

Eine Abdeckung von 100 % bedeutet, dass für alle ausgewerteten Impressionen Modellschätzungen verfügbar sind.

Sie bedeutet nicht, dass die Vorhersagen des Modells zu 100 % genau sind.

### 12.4 Methodik und Glossar

Das Arbeitsblatt Methodology & Glossary erläutert die Berichtsfelder, Berechnungen und deren Interpretation.

Eine detaillierte technische Beschreibung der Methodik finden Sie unter:

[CTR-Leistungsbericht](CTR_PERFORMANCE_REPORT.de.md)

## 13. Identifizierte Optimierungspotenziale untersuchen

SEO Insight identifiziert Seiten, die von einer weiterführenden Untersuchung profitieren könnten.

Die Anwendung bestimmt nicht automatisch die genaue Ursache einer schwachen CTR-Leistung.

Berücksichtigen Sie bei der Untersuchung jeder priorisierten Seite folgende Aspekte:

1. Relevante Suchanfragen der Seite.
2. Suchintention der Benutzer und Relevanz der Seiteninhalte.
3. Seitentitel.
4. Meta-Beschreibung.
5. Suchergebnisse der Wettbewerber.
6. Darstellung der Seite in den Suchergebnissen.
7. Strukturierte Daten.
8. Veränderungen der Rankingposition.
9. Veränderungen in der Zusammensetzung der Suchanfragen.
10. Gerätespezifische Leistung.
11. Geschäftliche Bedeutung und Conversion-Potenzial.

Einige dieser Untersuchungen erfordern zusätzliche Daten oder externe SEO-Tools.

Dabei handelt es sich um empfohlene weiterführende Aktivitäten und nicht um automatisch implementierte Funktionen von SEO Insight.

## 14. Erweiterte Konfiguration

Die meisten Benutzer müssen lediglich folgende Einstellungen anpassen:

- Die Datei `User_Inputs.xlsx`
- Websitespezifische Seitentypmuster in `config/config.toml`

Die Berichtssprache und die drei Schwellenwerte für Optimierungspotenziale können direkt in der Excel-Arbeitsmappe konfiguriert werden.

Die Entwicklerkonfiguration bleibt unverändert, wenn Excel-basierte Benutzerüberschreibungen angewendet werden.

Erweiterte analytische Einstellungen befinden sich in folgender Datei:

```text
config/config.toml
```

### 14.1 Schwellenwerte für Optimierungspotenziale

Die Entwicklerkonfiguration enthält folgende Standardwerte.

Die drei Schwellenwerte für Optimierungspotenziale werden durch gültige, nicht leere Excel-Werte überschrieben. Die Einstellungen für vergleichbare Seiten und historische Mindestimpressionen verbleiben in der Entwicklerkonfiguration.

```toml
[ctr_opportunities]

minimum_effective_peers = 3.0
minimum_historical_impressions = 10
minimum_potential_clicks_ratio = 0.001
minimum_potential_clicks_absolute = 25
minimum_ctr_improvement = 0.005
```

### Mindestanzahl effektiver Vergleichsseiten

Dieser Parameter bestimmt die erforderliche effektive Unterstützung durch vergleichbare Seiten für die statistische Methode zur Identifikation von Optimierungspotenzialen.

```toml
minimum_effective_peers = 3.0
```

### Mindestanzahl historischer Impressionen

Dieser Parameter bestimmt die erforderliche Mindestanzahl von Impressionen für deskriptive historische Vergleichszeiträume.

```toml
minimum_historical_impressions = 10
```

Diese Einstellung bestimmt nicht die Mindestanzahl von Impressionen für sämtliche Machine-Learning-Trainingsbeobachtungen.

### Relatives Mindestpotenzial zusätzlicher Klicks

Dieser Parameter bestimmt die relative Mindestanzahl zusätzlicher Klicks auf Grundlage der gesamten Klicks des jeweiligen Seitentyps im Evaluierungszeitraum.

```toml
minimum_potential_clicks_ratio = 0.001
```

Der Wert `0.001` entspricht 0,1 %.

### Absolutes Mindestpotenzial zusätzlicher Klicks

Dieser Parameter bestimmt die absolute Mindestanzahl erforderlicher zusätzlicher Klicks.

```toml
minimum_potential_clicks_absolute = 25
```

Der effektive Mindestschwellenwert entspricht dem größeren Wert aus dem absoluten und dem relativen Schwellenwert.

### Mindestverbesserung der CTR

Dieser Parameter bestimmt die erforderliche absolute Mindestdifferenz zwischen der erwarteten und der beobachteten CTR.

```toml
minimum_ctr_improvement = 0.005
```

Der Wert `0.005` entspricht 0,5 Prozentpunkten.

### Auswahl geeigneter Schwellenwerte

Niedrigere Schwellenwerte können mehr Optimierungspotenziale identifizieren, einschließlich solcher mit geringer geschätzter Auswirkung.

Höhere Schwellenwerte können zu einer kleineren und selektiveren Liste von Optimierungspotenzialen führen.

Die Standardwerte stellen praktische Entscheidungen zur Priorisierung dar und sind keine universell gültigen SEO-Standards.

Benutzer sollten das Trafficvolumen der Website, verfügbare Ressourcen und geschäftliche Ziele berücksichtigen, bevor sie diese Einstellungen ändern.

Ändern Sie für gewöhnliche Analysen die drei Schwellenwerte für Optimierungspotenziale in `User_Inputs.xlsx`, anstatt die Standardwerte der Entwicklerkonfiguration zu bearbeiten.

### 14.2 Machine-Learning-Konfiguration

Die Machine-Learning-Konfiguration und die Modellhyperparameter befinden sich in folgender Datei:

```text
config/config.toml
```

Der produktive Workflow verwendet:

- Histogram Gradient Boosting
- Trainingsszenario B
- Ungewichtetes Modelltraining
- Rollierende historische Merkmale

Der produktive Workflow wählt sein Modell und seine Trainingsstrategie ausdrücklich aus.

Nicht jede allgemeine Machine-Learning-Konfigurationsoption verändert notwendigerweise den produktiven Workflow.

Benutzer sollten die Implementierung verstehen, bevor sie Modelleinstellungen ändern.

Eine detaillierte Beschreibung der Methodik finden Sie unter:

[Maschinelles Lernen](MACHINE_LEARNING.de.md)

### 14.3 Berichtsgestaltung

Die Einstellungen für die Gestaltung der Excel-Berichte befinden sich in folgender Datei:

```text
config/reporting.toml
```

Standardkonfiguration:

```toml
[excel]

url_width = 68
min_width = 5
max_width = 70
width_padding = 2
hyperlink_color = "0563C1"
```

Diese Einstellungen steuern die gemeinsame visuelle Darstellung der Berichte.

Sie verändern weder analytische Schwellenwerte noch Modellvorhersagen.

Weitere Informationen finden Sie unter:

[Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md)

### 14.4 Übersetzungskataloge

Die Übersetzungskataloge befinden sich im folgenden Verzeichnis:

```text
src/presentation/translations/
```

Die Anwendung stellt derzeit folgende Dateien bereit:

- `en.json` für Englisch.
- `fa.json` für Persisch.
- `de.json` für Deutsch.

Jeder neue Übersetzungskatalog muss sämtliche erforderlichen Übersetzungsschlüssel und kompatible Formatierungsplatzhalter enthalten.

Übersetzungskataloge müssen gültige JSON-Dateien mit UTF-8-Kodierung sein.

Der effektive Sprachcode, der in `User_Inputs.xlsx` ausgewählt oder aus der Entwicklerkonfiguration übernommen wird, muss einem installierten Übersetzungskatalog entsprechen.

Fehlende Übersetzungsschlüssel werden nicht unbemerkt durch englische Texte ersetzt.

Sprachspezifische Formatierungen oder Anforderungen an die Leserichtung können zusätzliche Änderungen an der Lokalisierungsinfrastruktur erfordern.

Technische Einzelheiten zur Implementierung finden Sie unter:

[Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md)

## 15. Website-Daten aktualisieren

SEO Insight kann wiederholt ausgeführt werden, sobald neue Daten aus der Google Search Console verfügbar sind.

Empfohlener Aktualisierungsprozess:

1. Exportieren Sie die neuesten täglichen Leistungsdaten auf Seitenebene.
2. Legen Sie die neuen kompatiblen Dateien im Eingabeverzeichnis für Seitendaten ab.
3. Bewahren Sie historische Daten auf, die für Modelltraining und Vergleiche benötigt werden.
4. Vermeiden Sie widersprüchliche Datensätze für dieselbe Seite und dasselbe Datum.
5. Überprüfen Sie die Benutzereinstellungen.
6. Archivieren Sie bestehende Berichte bei Bedarf.
7. Führen Sie die Anwendung erneut aus.
8. Überprüfen Sie den aktualisierten Datenvalidierungsbericht.
9. Überprüfen Sie die neuen analytischen Berichte.

Das Produktivmodell wird anhand der verfügbaren historischen Daten vor dem ausgewählten Evaluierungszeitraum erneut trainiert.

Die aktuelle Anwendung erfordert keine manuelle Aktualisierung eines dauerhaft gespeicherten, vortrainierten Modells durch den Benutzer.

## 16. Fehlerbehebung

### Der Python-Befehl wird nicht erkannt

Überprüfen Sie, ob Python installiert und über das Terminal verfügbar ist.

Versuchen Sie unter Windows folgenden Befehl:

```powershell
py -3.13 --version
```

Stellen Sie sicher, dass die vorgesehene virtuelle Umgebung aktiv ist.

### Eine Python-Abhängigkeit fehlt

Wenn die Anwendung fehlschlägt, weil ein erforderliches Python-Paket nicht importiert werden kann, führen Sie folgenden Befehl aus:

```bash
python -m pip install -r requirements.txt
```

Stellen Sie sicher, dass die Abhängigkeiten in derselben Umgebung installiert werden, die zur Ausführung der Anwendung verwendet wird.

### Die Aktivierung der virtuellen Umgebung wird blockiert

Einige Windows-Konfigurationen schränken die Ausführung von PowerShell-Skripten ein.

Die Anwendung kann direkt mit der ausführbaren Python-Datei der virtuellen Umgebung gestartet werden:

```powershell
.\.venv\Scripts\python.exe main.py
```

Dadurch müssen keine systemweiten PowerShell-Sicherheitseinstellungen geändert werden.

### Die Berichtssprache wird nicht unterstützt

Öffnen Sie `User_Inputs.xlsx` und überprüfen Sie den Parameter `report_language`.

Wenn der Parameter fehlt oder sein Wert leer ist, überprüfen Sie die entsprechende Ersatzeinstellung im Abschnitt `[reporting]` von `config/config.toml`.

Stellen Sie sicher, dass der ausgewählte Sprachcode einem installierten Übersetzungskatalog entspricht.

Die standardmäßig unterstützten Sprachcodes sind `en`, `fa` und `de`.

### Ein Übersetzungskatalog fehlt oder ist ungültig

Überprüfen Sie, ob die erforderliche JSON-Datei im folgenden Verzeichnis vorhanden ist:

```text
src/presentation/translations/
```

Stellen Sie sicher, dass die Datei gültiges JSON, eine UTF-8-Kodierung sowie alle erforderlichen Übersetzungsschlüssel und Platzhalter enthält.

Wenn ein Übersetzungskatalog versehentlich verändert wurde, stellen Sie die ursprüngliche Version wieder her.

### Die Berichtssprache hat sich nicht geändert

Überprüfen Sie folgende Punkte:

- Die richtige Datei `User_Inputs.xlsx` wurde bearbeitet, gespeichert und geschlossen.
- Wenn der Sprachwert fehlt oder leer ist, enthält die Entwicklerkonfiguration den vorgesehenen Ersatzwert.
- Die gewünschte Berichtssprache wurde ausgewählt.
- Der entsprechende analytische Bericht ist aktiviert.
- Der Excel-Export ist aktiviert.
- Die bestehende Excel-Ausgabedatei wurde geschlossen.
- Die Anwendungsausführung wurde erfolgreich abgeschlossen.

Überprüfen Sie das Änderungsdatum der erzeugten Excel-Datei.

Bestehende Berichte werden nicht automatisch übersetzt. Führen Sie die Anwendung erneut aus, um Berichte in der ausgewählten Sprache zu erzeugen.

### Unerwartete Zahlen- oder Datumsformatierung

Excel kann numerische Werte entsprechend seinen Regionaleinstellungen darstellen.

Unterschiedliche Dezimal- oder Tausendertrennzeichen weisen nicht notwendigerweise auf fehlerhafte analytische Ergebnisse hin.

Datumsangaben bleiben in englischen, persischen und deutschen Berichten gregorianisch.

### Die portable Anwendung wird von Windows blockiert

Windows-Sicherheitsrichtlinien können die Ausführung nicht signierter ausführbarer Dateien blockieren.

Überprüfen Sie die Quelle und Integrität der heruntergeladenen Anwendung.

Deaktivieren Sie keine Windows-Sicherheitsfunktionen, um Ausführungsbeschränkungen zu umgehen.

Wenn die portable ausführbare Datei nicht verwendet werden kann, bleibt die Ausführung aus dem Quellcode eine alternative Möglichkeit.

### Es wurden keine Eingabedateien gefunden

Überprüfen Sie, ob kompatible Eingabedateien auf Seitenebene im folgenden Verzeichnis vorhanden sind:

```text
data/raw/data_studio/pages/
```

Stellen Sie sicher, dass die Dateien lesbar sind und unterstützte Dateiformate verwenden.

### Erforderliche Spalten fehlen

Überprüfen Sie das in Abschnitt 4 beschriebene Eingabeschema.

Stellen Sie sicher, dass der exportierte Datensatz alle erforderlichen Dimensionen und Messwerte enthält.

### Doppelte Beobachtungen für dieselbe Seite und dasselbe Datum

Überprüfen Sie folgende mögliche Ursachen:

- Überlappende Exportzeiträume.
- Mehrere Exportdateien mit identischen Beobachtungen.
- Zusätzliche Dimensionen in den Eingabedaten.
- Widersprüchliche Versionen derselben Datensätze.

Überprüfen Sie den Validierungsbericht, um festzustellen, wie doppelte Datensätze verarbeitet wurden.

### Ungültige Benutzereingaben

Öffnen Sie folgende Datei:

```text
User_Inputs.xlsx
```

Überprüfen Sie folgende Punkte:

- Das Arbeitsblatt heißt exakt `Input Parameters`.
- Alle sechs erforderlichen Parameternamen sind vorhanden.
- Optionale Parameternamen sind korrekt und nicht doppelt vorhanden.
- Nicht leere Sprachwerte und optionale Schwellenwerte entsprechen den Regeln in Abschnitt 7.
- Prozentwerte wurden korrekt eingegeben, beispielsweise `0.1%` oder `0.001` für einen Schwellenwert von 0,1 %, nicht `0.1`.
- Der Analysezeitraum liegt zwischen 7 und 90 Tagen.
- Die Werte Yes und No sind gültig.
- Für aktivierte Berichte sind die erforderlichen Exportoptionen aktiviert.

Speichern Sie die Arbeitsmappe und führen Sie die Anwendung erneut aus.

### Unzureichende historische Daten

Das Training des Machine-Learning-Modells benötigt gültige Beobachtungen vor dem ausgewählten Evaluierungszeitraum.

Wenn nicht genügend historische Daten verfügbar sind:

- Stellen Sie zusätzliche historische Eingabedateien bereit.
- Überprüfen Sie den verfügbaren Datenzeitraum.
- Ziehen Sie einen kürzeren Evaluierungszeitraum in Betracht.
- Überprüfen Sie, ob die Eignungsfilter für Trainingsdaten zu viele Beobachtungen ausschließen.

Eine Verkürzung des Evaluierungszeitraums garantiert nicht, dass genügend Trainingsdaten verfügbar sind.

### Fehlerhafte Klassifizierung von Seitentypen

Überprüfen Sie folgende Datei:

```text
config/config.toml
```

Stellen Sie sicher, dass die konfigurierten URL-Muster der tatsächlichen Struktur der Website entsprechen.

Wenn Seiten als `other` klassifiziert werden, kann dies auf fehlende oder ungeeignete URL-Muster hinweisen.

### Es wurden keine Optimierungspotenziale identifiziert

Ein leerer Bericht zu CTR-Optimierungspotenzialen weist nicht notwendigerweise auf einen Anwendungsfehler hin.

Mögliche Gründe sind:

- Keine Seite erfüllt die konfigurierten Eignungskriterien.
- Die geschätzten CTR-Differenzen sind zu gering.
- Die geschätzten zusätzlichen Klicks liegen unter dem konfigurierten Mindestschwellenwert.
- Die Rankingpositionen liegen außerhalb des relevanten Bereichs der Potenzialanalyse.
- Die statistische Unterstützung durch vergleichbare Seiten ist unzureichend.
- Die historische oder Machine-Learning-Abdeckung ist unvollständig.

Überprüfen Sie den CTR-Leistungsbericht und die detaillierte diagnostische CSV-Datei zu Optimierungspotenzialen, bevor Sie Schwellenwerte ändern.

Überprüfen Sie die drei Schwellenwerte in `User_Inputs.xlsx` sowie deren effektive Werte in der Terminalausgabe.

Fehlende oder leere optionale Parameter verwenden die Entwicklerkonfiguration.

Senken Sie analytische Schwellenwerte nicht ausschließlich mit dem Ziel, die Anwendung zur Erzeugung von Optimierungspotenzialen zu zwingen.

### Mobile oder Desktop-Arbeitsblätter sind leer

Der standardmäßige Anwendungsworkflow stellt keine separaten Eingabedateien auf Geräteebene bereit.

Daher sind leere gerätespezifische Arbeitsblätter bei der gewöhnlichen Analyse auf Seitenebene zu erwarten.

### Eine Excel-Datei kann nicht gespeichert werden

Die bestehende Excel-Ausgabedatei ist möglicherweise in Excel oder einer anderen Tabellenkalkulationssoftware geöffnet.

Schließen Sie die Datei und führen Sie die Anwendung erneut aus.

Überprüfen Sie außerdem, ob Schreibzugriff auf das Ausgabeverzeichnis besteht.

### Alte Berichte sind weiterhin vorhanden

Das Deaktivieren einer Analyse entfernt nicht notwendigerweise Berichte, die bei früheren Ausführungen erzeugt wurden.

Überprüfen Sie das Änderungsdatum der Dateien und den in den Berichten angegebenen Evaluierungszeitraum.

Archivieren oder entfernen Sie veraltete Ausgabedateien bei Bedarf manuell.

### Unerwartete Abweichungen von der Google Search Console

Aggregierte Kennzahlen auf Seitenebene können von den Kennzahlen auf Property-Ebene in der Google Search Console abweichen.

Mögliche Gründe sind:

- Unterschiedliche Aggregationsebenen
- Unterschiedliche Zeiträume
- Unterschiedliche Filter
- Unvollständige Datenexporte
- Ausschluss von Datensätzen aufgrund der URL-Qualität
- Verarbeitung doppelter oder ungültiger Datensätze

Vergleichen Sie Datensätze mit gleichwertigen Aggregationsebenen und Filtern.

### Hoher Arbeitsspeicherverbrauch

Bei großen Datensätzen:

- Schließen Sie nicht benötigte Anwendungen.
- Stellen Sie ausreichend verfügbaren Arbeitsspeicher sicher.
- Überprüfen Sie die Größe des Eingabedatensatzes.
- Vermeiden Sie unnötige Dimensionen in den Eingabedaten.

Obwohl die Eingabedatenaufbereitung eine blockweise Verarbeitung unterstützt, können nachfolgende analytische und Machine-Learning-Operationen das vollständige Laden von Datensätzen in den Arbeitsspeicher erfordern.

## 17. Datenschutz

Benutzer sind dafür verantwortlich, sicherzustellen, dass sie zur Verarbeitung der bereitgestellten Website-Daten berechtigt sind.

Google-Search-Console-Datensätze und erzeugte Berichte können folgende sensible Informationen enthalten:

- Website-URLs
- Kennzahlen zur Suchleistung
- Geschäftliche Leistungskennzahlen
- Historische Geschäftsinformationen

Veröffentlichen Sie keine privaten Eingabedaten oder erzeugten Berichte ohne entsprechende Berechtigung.

Stellen Sie bei der Weitergabe anonymisierter Datensätze sicher, dass ursprüngliche URL-Zuordnungsdateien und andere identifizierende Informationen vertraulich bleiben.

Eine Anonymisierung entfernt nicht notwendigerweise sämtliche geschäftlich sensiblen Informationen.

Das öffentliche Projekt-Repository enthält nicht den ursprünglichen privaten Datensatz, der für die Entwicklung der Anwendung verwendet wurde.

## 18. Ergebnisse verstehen und interpretieren

SEO Insight liefert analytische Schätzungen und keine garantierten Ergebnisse.

Geschätzte zusätzliche Klicks setzen unveränderte Impressionen voraus.

Tatsächliche Ergebnisse können durch folgende Faktoren beeinflusst werden:

- Suchnachfrage
- Veränderungen der Rankingposition
- Suchintention
- Aktivitäten von Wettbewerbern
- Merkmale der Suchergebnisse
- Markenbekanntheit
- Änderungen an Inhalten
- Aktualisierungen von Suchmaschinen

Die Anwendung weist nicht nach, dass eine bestimmte SEO-Maßnahme die geschätzte CTR-Verbesserung verursachen wird.

Geschätzte zusätzliche Klicks sollten nicht automatisch mit zusätzlichen Kunden, Umsätzen oder Gewinnen gleichgesetzt werden.

Tatsächliche Verbesserungen sollten durch anschließende Leistungsmessungen und geeignete experimentelle Methoden evaluiert werden.

## 19. Schnellstart-Checkliste

Vor der Ausführung:

- [ ] Projekt beziehen.
- [ ] Python 3.13 installieren.
- [ ] Virtuelle Umgebung erstellen und aktivieren.
- [ ] Projektabhängigkeiten installieren.
- [ ] Automatisierte Tests ausführen.
- [ ] Tägliche Google-Search-Console-Daten auf Seitenebene exportieren.
- [ ] Eingabedateien im vorgesehenen Verzeichnis für Seitendaten ablegen.
- [ ] Websitespezifische URL-Muster konfigurieren.
- [ ] Berichtssprache und Schwellenwerte für Optimierungspotenziale in `User_Inputs.xlsx` auswählen.
- [ ] Weitere Benutzereinstellungen konfigurieren sowie die Arbeitsmappe speichern und schließen.

Führen Sie folgenden Befehl aus:

```bash
python main.py
```

Nach der Ausführung:

- [ ] Datenvalidierungsbericht überprüfen.
- [ ] Evaluierungszeitraum bestätigen.
- [ ] Bericht zu CTR-Optimierungspotenzialen öffnen.
- [ ] Geschätzte zusätzliche Klicks überprüfen.
- [ ] Priorisierte Seiten untersuchen.
- [ ] CTR-Leistungsbericht öffnen.
- [ ] Berichte bei Bedarf archivieren.
- [ ] Tatsächliche Leistung nach der Umsetzung von SEO-Maßnahmen messen.

### Checkliste für die portable Windows-Ausführung

Ersetzen Sie bei der portablen Ausführung die Schritte zur Python-Installation und Einrichtung der Laufzeitumgebung durch folgende Schritte:

- [ ] Validierte portable Windows-Version beziehen.
- [ ] Das vollständige Anwendungsarchiv entpacken.
- [ ] Alle unterstützenden Dateien und Verzeichnisse zusammen aufbewahren.
- [ ] Sicherstellen, dass Microsoft Visual C++ Redistributable (x64) installiert ist.
- [ ] Eingabedaten und Anwendungskonfiguration vorbereiten.
- [ ] Berichtssprache und Schwellenwerte für Optimierungspotenziale in `User_Inputs.xlsx` auswählen sowie die Arbeitsmappe speichern und schließen.
- [ ] Bestehende Excel-Ausgabedateien schließen.
- [ ] `Run SEO Insight.bat` ausführen.
- [ ] Erzeugte Berichte überprüfen.

## 20. Weiterführende Dokumentation

Weitere technische Einzelheiten finden Sie in folgenden Dokumenten:

- [Architektur und Datenfluss](ARCHITECTURE_AND_DATA_FLOW.de.md)
- [Bericht zu CTR-Optimierungspotenzialen](CTR_OPPORTUNITIES_REPORT.de.md)
- [CTR-Leistungsbericht](CTR_PERFORMANCE_REPORT.de.md)
- [Maschinelles Lernen](MACHINE_LEARNING.de.md)
- [Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md)
- [Projektübersicht](../README.de.md)
