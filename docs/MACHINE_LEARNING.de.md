
# Maschinelles Lernen

[English](MACHINE_LEARNING.md) | [فارسی](MACHINE_LEARNING.fa.md) | **Deutsch**

## 1. Überblick

SEO Insight verwendet maschinelles Lernen, um die Klickrate (Click-Through Rate, CTR) von Webseiten anhand ihrer beobachteten Suchleistung, ihrer Seiteneigenschaften und ihres historischen Verhaltens zu schätzen.

Die Machine-Learning-Komponente ergänzt zwei weitere analytische Methoden:

- Statistische CTR-Referenzwerte auf Basis vergleichbarer Seiten.
- Historische CTR-Schätzung.

Ihr Zweck besteht darin, zusätzliche Optimierungspotenziale zu identifizieren, die möglicherweise durch statistische oder historische Vergleiche allein nicht erkannt werden.

Das ausgewählte Produktionsmodell ist:

```text
HistGradientBoostingRegressor
```

Das Modell schätzt die CTR unter den beobachteten Bedingungen. Es prognostiziert weder die kausale Wirkung einer SEO-Maßnahme noch garantiert es zukünftiges Traffic-Wachstum.

## 2. Machine-Learning-Problem

Die CTR-Schätzung wird als überwachtes Regressionsproblem (Supervised Regression) formuliert.

Die Zielvariable lautet:

```text
CTR = Clicks / Impressions
```

Das Modell lernt anhand historischer Website-Daten Zusammenhänge zwischen den Eingabemerkmalen und der beobachteten CTR.

| Komponente | Beschreibung |
|---|---|
| Problemtyp | Überwachte Regression |
| Beobachtungsgranularität | Täglich auf Seitenebene |
| Zielvariable | CTR |
| Wertebereich der Zielvariable | 0 bis 1 |
| Primäre Evaluierungsmetrik | Nach Impressionen gewichteter MAE |
| Ausgewähltes Modell | Histogram Gradient Boosting |
| Framework | Scikit-learn |

Im Gegensatz zu Klassifizierungsproblemen besitzt die CTR-Regression keine herkömmliche prozentuale Genauigkeitskennzahl (Accuracy).

Die Modellleistung wird anhand von Regressionsfehlermetriken bewertet.

## 3. Entwicklungsdatensatz

Der Machine-Learning-Ablauf verwendet bereinigte Daten der Google Search Console auf Seitenebene.

```text
data/processed/pages_clean.csv
```

Der Entwicklungsdatensatz enthält anonymisierte Beobachtungen der Suchleistung einer realen E-Commerce-Website.

| Kennzahl | Wert |
|---|---:|
| Startdatum | 1. Juni 2025 |
| Enddatum | 30. September 2026 |
| Kalendertage | 487 |
| Eindeutige Seiten | 8.044 |
| Tägliche Beobachtungen | 606.151 |
| Gesamte Impressionen | 15.474.295 |
| Gesamte Klicks | 417.235 |

Der vollständige Entwicklungsdatensatz ist nicht im öffentlichen Repository enthalten.

Benutzer müssen eigene kompatible Datensätze bereitstellen.

## 4. Beobachtungsgranularität

Die ursprüngliche Machine-Learning-Implementierung verwendete wöchentliche Beobachtungen auf Seitenebene.

Die endgültige Implementierung verwendet tägliche Beobachtungen.

Die tägliche Granularität bietet mehrere Vorteile:

- Präzisere zeitliche Grenzen.
- Unterstützung konfigurierbarer Evaluierungszeiträume.
- Bessere Übereinstimmung mit täglichen Exporten der Search Console.
- Vollständigere Impressionsabdeckung innerhalb des Evaluierungszeitraums.
- Historische Merkmale auf Basis von Zeitfenstern in Kalendertagen.
- Aggregation auf Seitenebene ohne die Notwendigkeit vollständiger Kalenderwochen.

Die Umstellung bringt auch Herausforderungen mit sich, darunter eine größere CTR-Variabilität bei Beobachtungen mit geringen Impressionszahlen.

Tägliche und wöchentliche Evaluierungsmetriken sollten nicht direkt miteinander verglichen werden, ohne ihre unterschiedliche Beobachtungsgranularität und ihre unterschiedlichen Evaluierungszeiträume zu berücksichtigen.

## 5. Datenaufbereitung

Die Aufbereitungsschicht des Machine-Learning-Ablaufs standardisiert und validiert tägliche Beobachtungen auf Seitenebene.

Erforderliche Eingabefelder:

| Feld | Beschreibung |
|---|---|
| `landing_page` | Kennung der Webseite |
| `date` | Beobachtungsdatum |
| `impressions` | Tägliche Impressionen |
| `clicks` | Tägliche Klicks |
| `avg_position` | Durchschnittliche tägliche Suchposition |

Der Aufbereitungsprozess umfasst folgende Schritte:

1. Validierung der erforderlichen Spalten.
2. Standardisierung der Beobachtungsdaten.
3. Validierung numerischer Werte.
4. Erkennung doppelter Beobachtungen für dieselbe Seite und dasselbe Datum.
5. Ausschluss von Beobachtungen ohne positive Impressionszahlen.
6. Validierung der Konsistenz zwischen Klicks und Impressionen.
7. Berechnung der CTR anhand von Klicks und Impressionen.
8. Klassifizierung der Seiten anhand konfigurierbarer URL-Muster.
9. Chronologische Sortierung der Beobachtungen innerhalb jeder Seite.

Der Modelldatensatz verwendet eine Beobachtung pro Landingpage und Datum.

Die Klassifizierung der Seitentypen unterstützt folgende Kategorien:

- Artikel (Article)
- Kategorie (Category)
- Produkt (Product)
- Sonstige (Other)

Die Klassifizierungsmuster sind in `config/config.toml` konfigurierbar.

## 6. Feature Engineering

Das endgültige Modell verwendet vor der kategorialen Kodierung 22 Eingabemerkmale.

Diese Merkmale werden in zwei Gruppen unterteilt:

- Merkmale der aktuellen Beobachtung und Kalendermerkmale.
- Historische Merkmale auf Basis rollierender Zeitfenster.

### 6.1 Merkmale der aktuellen Beobachtung

| Merkmal | Beschreibung |
|---|---|
| `impressions` | Aktuelle tägliche Impressionen |
| `avg_position` | Aktuelle durchschnittliche tägliche Suchposition |
| `page_type` | Klassifizierter Seitentyp der Website |
| `month` | Kalendermonat |
| `week_of_year` | ISO-Kalenderwoche |
| `day_of_week` | Wochentag, wobei Montag durch den Wert null dargestellt wird |

Aktuelle Impressionen und Suchpositionen sind bei der Analyse der beobachteten Suchleistung verfügbar.

Ihre Einbeziehung bedeutet, dass das Modell eine bedingte CTR-Schätzung durchführt, anstatt die CTR vorherzusagen, bevor zukünftige Impressionen und Suchpositionen bekannt sind.

### 6.2 Rollierende historische Zeitfenster

Historische Merkmale werden anhand von vier konfigurierbaren Zeitfenstern in Kalendertagen berechnet.

| Zeitfenster | Dauer |
|---|---:|
| Kurzfristig | 28 Tage |
| Mittelfristig | 84 Tage |
| Langfristig | 182 Tage |
| Erweitert | 364 Tage |

Für jedes Zeitfenster werden vier historische Merkmale berechnet:

- Gesamte Impressionen.
- Anzahl aktiver Beobachtungstage.
- Nach Impressionen gewichtete CTR.
- Nach Impressionen gewichtete durchschnittliche Suchposition.

Dadurch entstehen 16 historische Merkmale.

### 6.3 Vollständige Merkmalsliste

```text
impressions
avg_position
page_type
month
week_of_year
day_of_week

historical_impressions_28d
historical_active_days_28d
historical_ctr_28d
historical_position_28d

historical_impressions_84d
historical_active_days_84d
historical_ctr_84d
historical_position_84d

historical_impressions_182d
historical_active_days_182d
historical_ctr_182d
historical_position_182d

historical_impressions_364d
historical_active_days_364d
historical_ctr_364d
historical_position_364d
```

Die Kombination kurz- und langfristiger historischer Merkmale ermöglicht es dem Modell, sowohl aus aktuellen Veränderungen als auch aus dem längerfristigen Verhalten der Seiten zu lernen.

### 6.4 Berechnung der historischen CTR

Die historische CTR wird wie folgt berechnet:

```text
Historical CTR =
    Sum(Historical Clicks)
    / Sum(Historical Impressions)
```

Die Berechnung verwendet nicht das arithmetische Mittel der täglichen CTR-Werte.

### 6.5 Berechnung der historischen Suchposition

Die historische durchschnittliche Suchposition wird wie folgt berechnet:

```text
Historical Position =
    Sum(Daily Position × Daily Impressions)
    / Sum(Daily Impressions)
```

Die Gewichtung nach Impressionen verleiht Beobachtungen mit größerer Sichtbarkeit in den Suchergebnissen einen stärkeren Einfluss.

### 6.6 Fehlende historische Daten

Neue Seiten und Seiten mit einer begrenzten Anzahl historischer Beobachtungen verfügen möglicherweise nicht über vollständige historische Merkmale.

Wenn keine historischen Impressionen verfügbar sind:

- Historische Impressionen werden als null dargestellt.
- Historische aktive Tage werden als null dargestellt.
- Die historische CTR bleibt ein fehlender Wert.
- Die historische Suchposition bleibt ein fehlender Wert.

Fehlende historische numerische Werte werden während der Modellvorverarbeitung behandelt.

Eine fehlende historische CTR wird nicht automatisch als CTR von null interpretiert.

## 7. Vermeidung von Datenlecks

Die Vermeidung von Zielvariablen-Leakage (Target Leakage) und zeitlichem Datenleck (Temporal Leakage) ist ein wesentlicher Bestandteil der Machine-Learning-Architektur.

Der Ablauf verwendet folgende Schutzmaßnahmen:

- Aktuelle Klicks werden aus den Eingabemerkmalen des Modells ausgeschlossen.
- Die aktuelle CTR wird als Zielvariable und nicht als Eingabemerkmal verwendet.
- Landingpage-Kennungen werden aus den Eingabemerkmalen des Modells ausgeschlossen.
- Rollierende historische Zeitfenster schließen die aktuelle Beobachtung aus.
- Zukünftige Beobachtungen werden aus historischen Merkmalen ausgeschlossen.
- Trainings-, Validierungs- und Testdatensätze werden chronologisch getrennt.
- Die Vorverarbeitungsparameter werden anhand der Trainingsdaten angepasst.
- Die Filterung nach Eignungskriterien für das Training erfolgt unabhängig von den Evaluierungsdaten.

Historische Merkmale werden anhand links geschlossener rollierender Zeitfenster berechnet.

Für eine Beobachtung am Datum `t` umfasst ein historisches Zeitfenster von `N` Tagen folgenden Bereich:

```text
[t - N days, t)
```

Das aktuelle Datum ist ausgeschlossen.

### Sequenziell verfügbare historische Informationen

Beobachtungen während der Validierung, des Tests und der produktiven Evaluierung können historische Leistungsdaten früherer Tage innerhalb ihrer jeweiligen Evaluierungszeiträume verwenden.

Dies entspricht einem sequenziellen Analyseansatz, bei dem zuvor beobachtete Suchleistungsdaten bereits verfügbar sind.

Es handelt sich nicht um eine Prognose eines gesamten zukünftigen Evaluierungszeitraums von einem festen Ausgangszeitpunkt aus.

Keine zukünftige Beobachtung darf zur Berechnung historischer Merkmale einer früheren Beobachtung beitragen.

## 8. Chronologische Datenaufteilung

Für die Modellentwicklung wird keine zufällige Datenaufteilung verwendet, da der Datensatz zeitabhängige Beobachtungen enthält.

Stattdessen wird der Datensatz chronologisch aufgeteilt.

| Datensatz | Zielanteil |
|---|---:|
| Training | 70 % |
| Validierung | 15 % |
| Test | 15 % |

Die Anteile werden auf chronologisch geordnete Beobachtungsdaten und nicht auf einzelne Datenzeilen angewendet.

Daher entsprechen die resultierenden Zeilenanzahlen nicht zwangsläufig denselben Anteilen.

### 8.1 Aufteilung des Entwicklungsdatensatzes

| Datensatz | Startdatum | Enddatum | Tage | Beobachtungen |
|---|---|---|---:|---:|
| Training | 2025-06-01 | 2026-05-06 | 340 | 415.213 |
| Validierung | 2026-05-07 | 2026-07-18 | 73 | 87.065 |
| Test | 2026-07-19 | 2026-09-30 | 74 | 103.873 |

### 8.2 Impressions- und Klickvolumen der Datensätze

| Datensatz | Impressionen | Klicks |
|---|---:|---:|
| Training | 9.690.384 | 233.878 |
| Validierung | 3.011.508 | 97.577 |
| Test | 2.772.403 | 85.780 |

Der Trainingsdatensatz wird zur Anpassung der Modellkandidaten verwendet.

Der Validierungsdatensatz wird zur Auswahl des Modells und des Trainingsszenarios verwendet.

Nach der Modellauswahl werden die Trainings- und Validierungsbeobachtungen zusammengeführt, um das ausgewählte Modell für die abschließende Testevaluierung zu trainieren.

Der Testdatensatz ist für die abschließende Evaluierung reserviert und wird nicht zur ursprünglichen Auswahl des Produktionsmodells verwendet.


## 9. Szenarien zur Trainingseignung

Die tägliche CTR kann bei einer geringen Anzahl von Impressionen stark schwanken.

Beispielsweise ergibt ein Klick bei einer Impression eine CTR von 100 %, während null Klicks bei einer Impression eine CTR von 0 % ergeben.

Keine dieser Beobachtungen allein liefert eine stabile Schätzung des zugrunde liegenden CTR-Verhaltens der Seite.

Drei Trainingsszenarien wurden untersucht, um die Auswirkungen einer Filterung anhand der Mindestanzahl von Impressionen zu bewerten.

### 9.1 Szenario A: Alle gültigen Beobachtungen

| Seitentyp | Minimale tägliche Impressionen |
|---|---:|
| Artikel | 1 |
| Kategorie | 1 |
| Produkt | 1 |
| Sonstige | 1 |
| Standardwert | 1 |

Szenario A behält alle gültigen täglichen Beobachtungen mit positiven Impressionszahlen bei.

### 9.2 Szenario B: Moderate Filterung

| Seitentyp | Minimale tägliche Impressionen |
|---|---:|
| Artikel | 4 |
| Kategorie | 1 |
| Produkt | 1 |
| Sonstige | 1 |
| Standardwert | 1 |

Szenario B reduziert den Einfluss von Artikelbeobachtungen mit sehr geringen Impressionszahlen und erhält gleichzeitig eine breitere Abdeckung für andere Seitentypen.

### 9.3 Szenario C: Strenge Filterung

| Seitentyp | Minimale tägliche Impressionen |
|---|---:|
| Artikel | 12 |
| Kategorie | 3 |
| Produkt | 2 |
| Sonstige | 2 |
| Standardwert | 2 |

Szenario C verwendet eine strengere Filterung über die verschiedenen Seitentypen hinweg.

### 9.4 Größen der Trainingsdatensätze

| Szenario | Trainingsbeobachtungen |
|---|---:|
| A | 415.213 |
| B | 345.518 |
| C | 194.464 |

Diese Zahlen beziehen sich auf den ursprünglichen Trainingsdatensatz der Entwicklungsphase.

Die Impressionsschwellenwerte sind experimentelle Trainingseinstellungen und keine allgemeingültigen statistischen Standards.

Alle Szenarien werden anhand derselben Validierungsbeobachtungen bewertet, um einen fairen Vergleich zu ermöglichen.

Trainingsfilter schließen Seiten mit geringen Impressionszahlen nicht automatisch von der produktiven CTR-Schätzung aus.

## 10. Merkmalsvorverarbeitung

Die Machine-Learning-Architektur verwendet Scikit-learn-Pipelines, um Vorverarbeitung und Regression miteinander zu verbinden.

### Numerische Merkmale

Zu den numerischen Merkmalen gehören:

- Impressionen.
- Durchschnittliche Suchposition.
- Kalendervariablen.
- Historische Impressionen.
- Historische aktive Tage.
- Historische CTR.
- Historische durchschnittliche Suchposition.

Fehlende historische numerische Werte werden durch Median-Imputation behandelt.

Die Imputationsparameter werden anhand der Trainingsdaten ermittelt.

Die Skalierung numerischer Merkmale wird gemäß der Modellregistrierung für diejenigen Modelle aktiviert, die sie benötigen.

### Kategoriale Merkmale

Das Merkmal `page_type` wird mittels One-Hot-Encoding transformiert.

Zuvor nicht beobachtete Kategorien werden behandelt, ohne einen Kodierungsfehler auszulösen.

### Pipeline-Architektur

```mermaid
flowchart TD
    A[Prepared Model Features] --> B[Column Transformer]
    B --> C[Numerical Features]
    B --> D[Categorical Features]
    C --> E[Historical Missing Value Imputation]
    E --> F[Optional Numerical Scaling]
    D --> G[One-Hot Encoding]
    F --> H[Regression Model]
    G --> H
    H --> I[CTR Estimates]
```

Vorverarbeitung und Regression werden gemeinsam innerhalb einer Scikit-learn-Pipeline angepasst.

## 11. Evaluierte Regressionsmodelle

Vier Regressionsalgorithmen wurden evaluiert.

| Modell | Haupteigenschaften |
|---|---|
| Linear Regression | Interpretierbares lineares Basismodell |
| Ridge Regression | Regularisiertes lineares Modell |
| Random Forest | Nichtlineares Ensemble von Entscheidungsbäumen |
| Histogram Gradient Boosting | Effizientes nichtlineares Boosting-Modell |

### 11.1 Lineare Regression

Die lineare Regression (Linear Regression) stellt ein einfaches Basismodell bereit, um zu bewerten, ob komplexere nichtlineare Modelle messbare Verbesserungen bieten.

Konfiguration:

```text
fit_intercept = true
```

### 11.2 Ridge-Regression

Die Ridge-Regression verwendet eine L2-Regularisierung, um den Einfluss großer Regressionskoeffizienten zu reduzieren.

Die Skalierung numerischer Merkmale ist für dieses Modell aktiviert.

Konfiguration:

```text
alpha = 1.0
fit_intercept = true
```

### 11.3 Random Forest

Random Forest kombiniert mehrere Entscheidungsbäume, um nichtlineare Zusammenhänge und Wechselwirkungen zwischen Merkmalen zu modellieren.

Konfiguration:

```text
n_estimators = 100
max_depth = 15
min_samples_leaf = 5
n_jobs = -1
random_state = 42
```

### 11.4 Histogram Gradient Boosting

Histogram Gradient Boosting erstellt ein Ensemble aufeinanderfolgender Entscheidungsbäume.

Die histogrambasierte Implementierung ermöglicht ein effizientes Training mit großen tabellarischen Datensätzen.

Konfiguration:

```text
max_iter = 100
learning_rate = 0.1
max_leaf_nodes = 31
min_samples_leaf = 20
early_stopping = false
random_state = 42
```

Das automatische Early Stopping ist deaktiviert, um eine interne zufällige Validierungsaufteilung innerhalb des chronologischen Entwicklungsablaufs zu vermeiden.

Die konfigurierten Hyperparameter wurden nicht durch eine umfassende Hyperparameteroptimierung ausgewählt.

## 12. Stichprobengewichtung

Zwei Trainingsstrategien wurden evaluiert.

### Ungewichtetes Training

Jede für das Training geeignete Beobachtung erhält während der Modellanpassung das gleiche Gewicht.

### Nach Impressionen gewichtetes Training

Jede Beobachtung erhält ein Stichprobengewicht, das ihrer Impressionszahl entspricht.

```text
Sample Weight = Impressions
```

Dadurch erhalten Beobachtungen mit größerer Sichtbarkeit in den Suchergebnissen während der Modellanpassung einen stärkeren Einfluss.

Die Gewichtung kann jedoch auch dazu führen, dass Beobachtungen mit hohen Impressionszahlen den Lernprozess dominieren.

Beide Strategien wurden empirisch evaluiert, anstatt davon auszugehen, dass ein nach Impressionen gewichtetes Training zwangsläufig bessere Ergebnisse liefert.

Stichprobengewichte beim Training und Gewichte der Evaluierungsmetriken sind voneinander getrennte Konzepte.

Ein ungewichtet trainiertes Modell kann dennoch anhand nach Impressionen gewichteter Fehlermetriken bewertet werden.

## 13. Versuchsdesign

Der Entwicklungsprozess evaluierte Kombinationen aus:

- Vier Regressionsmodellen.
- Drei Szenarien zur Trainingseignung.
- Zwei Strategien zur Stichprobengewichtung.

```text
Total Experiments = 4 × 3 × 2 = 24
```

Jedes Experiment verwendet denselben chronologischen Validierungsdatensatz.

Die primäre Metrik für die Rangfolge der Modelle ist der nach Impressionen gewichtete mittlere absolute Fehler.

Zusätzliche Regressionsmetriken und die Trainingsdauer werden erfasst, um den Modellvergleich zu unterstützen.

Das Experimentierframework ist darauf ausgelegt, die Auswirkungen der Modellwahl, der Filterung von Trainingsdaten und der Stichprobengewichtung unabhängig voneinander zu bewerten.

## 14. Evaluierungsmetriken

### 14.1 Mittlerer absoluter Fehler

Der mittlere absolute Fehler (Mean Absolute Error, MAE) misst die durchschnittliche absolute Differenz zwischen der vorhergesagten und der beobachteten CTR.

```text
MAE =
    Sum(Absolute Prediction Error)
    / Number of Observations
```

Jede Beobachtung erhält die gleiche Bedeutung.

### 14.2 Wurzel des mittleren quadratischen Fehlers

Die Wurzel des mittleren quadratischen Fehlers (Root Mean Squared Error, RMSE) gewichtet größere Vorhersagefehler stärker.

```text
RMSE =
    Square Root of Mean Squared Prediction Error
```

### 14.3 Nach Impressionen gewichteter MAE

Der gewichtete MAE misst den absoluten Vorhersagefehler und weist Beobachtungen mit mehr Impressionen eine größere Bedeutung zu.

```text
Weighted MAE =
    Sum(Impressions × Absolute Prediction Error)
    / Sum(Impressions)
```

Der gewichtete MAE ist die primäre Metrik für die Modellauswahl, da CTR-Fehler bei Beobachtungen mit hohen Impressionszahlen im Allgemeinen größere Auswirkungen auf das geschätzte Klickvolumen haben.

Diese Metrik misst weder den Wert von Conversions noch den Umsatz.

### 14.4 Nach Impressionen gewichteter RMSE

```text
Weighted RMSE =
    Square Root(
        Sum(Impressions × Squared Prediction Error)
        / Sum(Impressions)
    )
```

### 14.5 Bestimmtheitsmaß

Das Bestimmtheitsmaß (R-squared beziehungsweise R²) misst, welcher Anteil der beobachteten CTR-Variation durch das Regressionsmodell im Vergleich zu einem Basismodell mit konstantem Mittelwert erklärt wird.

Das Bestimmtheitsmaß ist kein Prozentsatz korrekt vorhergesagter Beobachtungen.

Ein negativer Wert zeigt an, dass die Modellleistung gemäß dieser Metrik unter der Leistung des Basismodells mit konstantem Mittelwert liegt.

### 14.6 Gewichtete Verzerrung

```text
Weighted Bias =
    Sum(Impressions × (Predicted CTR - Actual CTR))
    / Sum(Impressions)
```

Interpretation:

- Eine positive Verzerrung weist auf eine aggregierte Überschätzung hin.
- Eine negative Verzerrung weist auf eine aggregierte Unterschätzung hin.
- Eine Verzerrung nahe null bedeutet nicht zwangsläufig, dass einzelne Vorhersagefehler gering sind.

### 14.7 Einheiten der Evaluierungsmetriken

CTR-Werte werden als Anteilswerte gespeichert.

Beispiel:

```text
Weighted MAE = 0.01268
```

Dies entspricht einem nach Impressionen gewichteten absoluten Fehler von ungefähr 1,268 Prozentpunkten.

Es entspricht keiner Klassifizierungsgenauigkeit von 98,732 %.


## 15. Modellauswahl

Die ausgewählte Produktionskonfiguration lautet:

| Parameter | Ausgewählte Konfiguration |
|---|---|
| Modell | Histogram Gradient Boosting |
| Trainingsszenario | B |
| Impressionsbasierte Trainingsgewichtung | Deaktiviert |
| Historische Zeitfenster | 28, 84, 182, 364 Tage |
| Random State | 42 |
| Primäre Auswahlmetrik | Weighted MAE |

Das ausgewählte Modell erreichte bei der Validierung einen gewichteten MAE von ungefähr 0,011784.

Diese Konfiguration wurde aus den 24 evaluierten Kombinationen ausgewählt.

Das Ergebnis unterstützt die Auswahl dieser Konfiguration für den untersuchten Datensatz und die verwendeten experimentellen Einstellungen.

Es belegt nicht, dass das Modell für andere Websites oder alternative Hyperparameterkonfigurationen grundsätzlich optimal ist.

## 16. Vergleich mit anderen CTR-Schätzmethoden

Das ausgewählte Machine-Learning-Modell wurde mit folgenden Methoden verglichen:

- Historische CTR-Schätzung anhand rollierender Zeitfenster.
- Statistische CTR-Schätzung auf Basis vergleichbarer Seiten.

Der Vergleich verwendet tägliche Beobachtungen und evaluiert alle drei Methoden anhand gemeinsamer gültiger Beobachtungen.

### 16.1 Validierungsergebnisse

| Metrik | Historische CTR | Histogram Gradient Boosting | Statistisches Modell |
|---|---:|---:|---:|
| MAE | 0,018831 | 0,020461 | 0,032592 |
| RMSE | 0,066997 | 0,064874 | 0,071417 |
| Weighted MAE | 0,011463 | 0,011784 | 0,030765 |
| Weighted RMSE | 0,024848 | 0,024177 | 0,046784 |
| R-squared | 0,102210 | 0,158217 | -0,020149 |
| Weighted Bias | 0,000004 | 0,000678 | -0,009305 |

Validierungsdatensatz:

| Kennzahl | Wert |
|---|---:|
| Beobachtungen | 87.065 |
| Impressionen | 3.011.508 |
| Beobachtungsabdeckung | 100 % |
| Impressionsabdeckung | 100 % |

Die historische CTR-Methode erreichte bei der Validierung den niedrigsten gewichteten MAE.

Histogram Gradient Boosting erzielte bessere Ergebnisse bei RMSE, Weighted RMSE und R-squared.

Die historische Methode blieb daher ein wichtiger Bestandteil des endgültigen analytischen Systems.

### 16.2 Abschließende Testergebnisse

| Metrik | Historische CTR | Histogram Gradient Boosting | Statistisches Modell |
|---|---:|---:|---:|
| MAE | 0,018996 | 0,019530 | 0,033090 |
| RMSE | 0,069023 | 0,066102 | 0,074352 |
| Weighted MAE | 0,012867 | 0,012681 | 0,032470 |
| Weighted RMSE | 0,029602 | 0,028556 | 0,053601 |
| R-squared | 0,120484 | 0,193354 | -0,020577 |
| Weighted Bias | -0,001931 | -0,003222 | -0,008988 |

Testdatensatz:

| Kennzahl | Wert |
|---|---:|
| Beobachtungen | 103.873 |
| Impressionen | 2.772.403 |
| Beobachtungsabdeckung | 100 % |
| Impressionsabdeckung | 100 % |

Histogram Gradient Boosting erreichte auf dem Testdatensatz den niedrigsten gewichteten MAE.

Im Vergleich zur historischen Methode war sein gewichteter MAE auf dem Testdatensatz ungefähr 1,45 % niedriger.

Im Vergleich zum statistischen Modell war sein gewichteter MAE auf dem Testdatensatz ungefähr 60,94 % niedriger.

Diese Unterschiede sind deskriptive experimentelle Ergebnisse. Ihre statistische Signifikanz wurde nicht nachgewiesen.

### 16.3 Gewichteter MAE in Prozentpunkten

| Methode | Validierung | Test |
|---|---:|---:|
| Historische CTR | 1,146 Prozentpunkte | 1,287 Prozentpunkte |
| Histogram Gradient Boosting | 1,178 Prozentpunkte | 1,268 Prozentpunkte |
| Statistisches Modell | 3,076 Prozentpunkte | 3,247 Prozentpunkte |

### 16.4 Interpretation

Das Machine-Learning-Modell erzielte bei der abschließenden Testevaluierung gemäß der primären gewichteten Fehlermetrik die beste Leistung.

Allerdings:

- Die historische Methode erreichte bei der Validierung einen besseren gewichteten MAE.
- Der Unterschied zwischen der historischen Methode und der Machine-Learning-Methode auf dem Testdatensatz war relativ gering.
- Die historische Methode erreichte auf beiden Datensätzen einen niedrigeren ungewichteten MAE.
- Die statistische Methode erfüllt einen anderen analytischen Zweck.
- Das Bestimmtheitsmaß des Machine-Learning-Modells zeigt, dass ein erheblicher Anteil der CTR-Variation unerklärt bleibt.
- Alle drei Methoden unterschätzten die aggregierte CTR auf dem abschließenden Testdatensatz.

Die Ergebnisse belegen nicht, dass maschinelles Lernen wertvollere Optimierungspotenziale identifiziert.

Die Vorhersage der beobachteten CTR und die Schätzung einer erreichbaren CTR-Verbesserung sind unterschiedliche analytische Ziele.

### 16.5 Einschränkungen des Vergleichs

Die statistische Methode verwendet Referenzwerte vergleichbarer Seiten, die anhand historischer Trainingsdaten erstellt wurden.

Die historische Methode und die Machine-Learning-Methode können bei der Erstellung rollierender historischer Merkmale zusätzlich frühere Beobachtungen innerhalb des Evaluierungszeitraums verwenden.

Daher verfügen die Methoden nicht über einen identischen zeitlichen Informationszugang.

Der Vergleich sollte als Evaluierung der implementierten analytischen Abläufe interpretiert werden und nicht als Prognoseexperiment mit streng identischem Informationszugang.

## 17. Produktiver Trainingsablauf

Der produktive Ablauf unterscheidet sich von den ursprünglichen Entwicklungsexperimenten.

Anstatt ein auf dem Entwicklungsdatensatz trainiertes Modell dauerhaft wiederzuverwenden, trainiert SEO Insight das ausgewählte Modell anhand der historischen Daten, die für den vom Benutzer gewählten Evaluierungszeitraum verfügbar sind.

Der Ablauf umfasst folgende Schritte:

1. Laden der aufbereiteten Daten auf Seitenebene.
2. Validierung und Aufbereitung der täglichen Beobachtungen.
3. Berechnung rollierender historischer Merkmale.
4. Trennung historischer Trainingsbeobachtungen von Evaluierungsbeobachtungen.
5. Anwendung des Trainingsszenarios B.
6. Vorbereitung der Modellmerkmale und Zielwerte.
7. Training von Histogram Gradient Boosting ohne Stichprobengewichtung.
8. Schätzung der CTR für alle gültigen Evaluierungsbeobachtungen.
9. Begrenzung der Vorhersagen auf den gültigen CTR-Wertebereich.
10. Aggregation der täglichen Schätzungen auf Seitenebene.
11. Bereitstellung der aggregierten Ergebnisse für die ausgewählten CTR-Berichte.

Das Produktionsmodell wird während eines standardmäßigen Anwendungslaufs einmal trainiert.

Die resultierenden Schätzungen auf Seitenebene werden gemeinsam vom Bericht zu CTR-Optimierungspotenzialen und vom CTR-Leistungsbericht verwendet.

Für die normale Ausführung ist kein dauerhaft gespeichertes, vortrainiertes Modell erforderlich.

## 18. Vorhersagebereich und Begrenzung der Vorhersagen

Regressionsmodelle können Werte außerhalb des gültigen CTR-Wertebereichs erzeugen.

Die produktive Pipeline begrenzt die Vorhersagen auf folgenden Bereich:

```text
0 <= Predicted CTR <= 1
```

Negative Vorhersagen werden auf null gesetzt.

Vorhersagen größer als eins werden auf eins gesetzt.

Die Begrenzung der Vorhersagen (Prediction Clipping) gewährleistet die numerische Gültigkeit, garantiert jedoch keine genauen Schätzungen.

Die dokumentierten Vergleichsergebnisse enthalten gegebenenfalls auch diagnostische Informationen zur Begrenzung der Vorhersagen.

## 19. Aggregation der Vorhersagen auf Seitenebene

Die täglichen Modellvorhersagen werden in geschätzte Klickzahlen umgerechnet.

```text
Daily Expected Clicks =
    Daily Impressions × Daily Predicted CTR
```

Die täglich erwarteten Klicks werden für jede Seite über den Evaluierungszeitraum aggregiert.

```text
Page Expected Clicks =
    Sum(Daily Expected Clicks)
```

Die erwartete CTR auf Seitenebene wird wie folgt berechnet:

```text
Page Expected CTR =
    Page Expected Clicks
    / Covered Page Impressions
```

Dies entspricht einem nach Impressionen gewichteten Mittelwert der täglichen CTR-Schätzungen.

### Impressionsabdeckung

```text
Impression Coverage =
    Covered Impressions
    / Total Evaluation Impressions
```

Die Abdeckung misst, welcher Anteil der im Evaluierungszeitraum erfassten Impressionen einer Seite durch die Modellschätzungen abgedeckt wird.

Sie misst nicht die Vorhersagegenauigkeit.

Eine vollständige Impressionsabdeckung ist erforderlich, damit Machine-Learning-Schätzungen eigenständig als CTR-Optimierungspotenziale qualifiziert werden können.

## 20. Integration in die Identifikation von Optimierungspotenzialen

Die Machine-Learning-Methode wird unabhängig anhand der konfigurierten Anforderungen an Optimierungspotenziale bewertet.

Für die kombinierte Hauptanalyse der CTR-Optimierungspotenziale können Benutzer die Parameter `minimum_potential_clicks_absolute`, `minimum_potential_clicks_ratio` und `minimum_ctr_improvement` in `User_Inputs.xlsx` festlegen. Gültige, nicht leere Werte überschreiben die entsprechenden Einstellungen in `config/config.toml`. Fehlende oder leere optionale Werte behalten die technische Konfiguration bei, während ungültige Werte einen Validierungsfehler auslösen.

Diese Schwellenwerte werden nach dem Modelltraining und der Aggregation der Vorhersagen angewendet. Sie beeinflussen die Eignung von Optimierungspotenzialen und die Methodenauswahl, nicht jedoch die Trainingseignung, Modellparameter, historischen Merkmale oder vorhergesagte CTR. Der CTR-Leistungsbericht wendet diese Filter für Optimierungspotenziale nicht an.

Eine positive Differenz zwischen vorhergesagter und beobachteter CTR allein ist nicht ausreichend.

Ein geeignetes Machine-Learning-basiertes Optimierungspotenzial muss die entsprechenden Anforderungen erfüllen, darunter:

- Gültige erwartete CTR.
- Positive CTR-Verbesserung.
- Maximal zulässige Suchposition.
- Minimale CTR-Verbesserung.
- Minimale Anzahl potenzieller zusätzlicher Klicks.
- Vollständige Impressionsabdeckung.

Wenn mehrere Methoden für dieselbe Seite ein geeignetes Optimierungspotenzial identifizieren, wird die niedrigste erwartete CTR unter den geeigneten Methoden ausgewählt.

Dadurch kann maschinelles Lernen eigenständig zur Analyse beitragen, ohne historische oder statistische Schätzungen automatisch zu überschreiben.

Die kombinierte Auswahlmethodik ist in folgendem Dokument beschrieben:

[Bericht zu CTR-Optimierungspotenzialen](CTR_OPPORTUNITIES_REPORT.de.md)

## 21. Ausgaben

Der Machine-Learning-Ablauf erzeugt eine analytische CSV-Datei auf Tagesebene.

```text
reports/ctr_ml/ctr_ml_analysis.csv
```

Die Ausgabe enthält unter anderem folgende Felder:

| Feld | Beschreibung |
|---|---|
| `landing_page` | Seitenkennung |
| `date` | Beobachtungsdatum |
| `page_type` | Klassifizierter Seitentyp |
| `impressions` | Tatsächliche tägliche Impressionen |
| `clicks` | Tatsächliche tägliche Klicks |
| `avg_position` | Durchschnittliche Suchposition |
| `CTR` | Beobachtete CTR |
| `historical_ctr_84d` | Seitenspezifische rollierende historische CTR |
| `historical_expected_ctr` | Historische Referenz-CTR |
| `historical_expected_clicks` | Historisch erwartete Klicks |
| `ml_expected_ctr` | Machine-Learning-basierte CTR-Schätzung |
| `ml_expected_clicks` | Durch maschinelles Lernen geschätzte erwartete Klicks |
| `ml_ctr_gap` | Vorhergesagte CTR abzüglich beobachteter CTR |
| `ml_estimated_click_gap` | Erwartete Klicks abzüglich beobachteter Klicks |

Die tägliche analytische Ausgabe unterstützt weiterführende Untersuchungen, Validierungen und diagnostische Analysen.

Die aggregierten Ergebnisse auf Seitenebene werden in den Bericht zu CTR-Optimierungspotenzialen und den CTR-Leistungsbericht integriert.

### 21.1 Sprachunabhängigkeit

Der Machine-Learning-Ablauf ist unabhängig von der ausgewählten Berichtssprache. Benutzer wählen `report_language` in `User_Inputs.xlsx` (`en`, `fa` oder `de`). Wenn diese optionale Einstellung fehlt oder leer ist, erfolgt die Sprachauswahl weiterhin anhand der bestehenden Konfigurationslogik.

Die tägliche analytische CSV-Datei behält ihre kanonischen Feldnamen, internen kategorialen Werte und numerischen Daten bei.

Die Lokalisierung der Berichte erfolgt in einem nachgelagerten Verarbeitungsschritt bei der Erstellung der benutzerorientierten Excel-Arbeitsmappen für CTR-Optimierungspotenziale und CTR-Leistung.

Eine Änderung der Berichtssprache verändert nicht:

- Die Aufbereitung der Eingabedaten.
- Interne Merkmalsnamen.
- Die vom Modell verwendete Klassifizierung der Seitentypen.
- Die Kriterien für die Trainingseignung.
- Rollierende historische Merkmale.
- Die Modellvorverarbeitung und das Modelltraining.
- Vorhersagewerte.
- Evaluierungsmetriken.
- Die Aggregation der Vorhersagen auf Seitenebene.
- Die Struktur und den Ausgabepfad der analytischen CSV-Datei.

Diese Trennung gewährleistet die analytische Konsistenz über alle unterstützten Berichtssprachen hinweg.

Weitere Informationen zur Berichtslokalisierung sind in folgendem Dokument verfügbar:

[Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md)


## 22. Reproduzierbarkeit

Die Machine-Learning-Architektur unterstützt reproduzierbare Experimente durch:

- Konfigurierbare Modellparameter.
- Festgelegte Zufallsstartwerte (Random Seeds).
- Chronologische Datenaufteilung.
- Explizite Szenarien zur Trainingseignung.
- Konfigurierbare historische Zeitfenster.
- Konsistente Merkmalsdefinitionen.
- Gemeinsame Evaluierungsmetriken.
- Automatisierte Tests.

Das Skript zum Methodenvergleich kann mit folgendem Befehl ausgeführt werden:

```bash
python compare_ctr_methods.py
```

Vor der Ausführung des Vergleichs müssen kompatible aufbereitete Daten verfügbar sein.

Die exakte Reproduktion der hier dokumentierten numerischen Ergebnisse erfordert den ursprünglichen Entwicklungsdatensatz sowie kompatible Versionen der Softwareabhängigkeiten.

Da der ursprüngliche Datensatz privat ist, sollten Benutzer, die das Projekt mit eigenen Daten ausführen, unterschiedliche Ergebnisse hinsichtlich der Modellleistung und der Optimierungspotenziale erwarten.

## 23. Implementierungsreferenz

| Datei | Verantwortlichkeit |
|---|---|
| `data_preparation.py` | Aufbereitung täglicher Beobachtungen |
| `feature_engineering.py` | Historische Merkmale und Kalendermerkmale |
| `data_split.py` | Chronologische Aufteilung der Datensätze |
| `model_dataset.py` | Trainingseignung und Erstellung des Modelldatensatzes |
| `preprocessing.py` | Numerische und kategoriale Vorverarbeitung |
| `models.py` | Registrierung der Regressionsmodelle und Pipelines |
| `training.py` | Modelltraining und Vorhersage |
| `evaluation.py` | Evaluierungsmetriken für Regression |
| `experiments.py` | Experimenteller Modellvergleich |
| `prediction.py` | Produktive CTR-Schätzung und Aggregation auf Seitenebene |

Diese Module befinden sich in:

```text
src/analysis/machine_learning/
```

Zusätzliche Einstiegspunkte:

| Datei | Verantwortlichkeit |
|---|---|
| `run_ctr_ml.py` | Steuerung der produktiven Machine-Learning-Analyse |
| `compare_ctr_methods.py` | Vergleich der CTR-Schätzmethoden |
| `main.py` | Steuerung des Hauptanwendungsablaufs |
| `config/config.toml` | Machine-Learning-Konfiguration und Standardeinstellungen für Optimierungspotenziale |
| `User_Inputs.xlsx` | Evaluierungszeitraum, Berichtsauswahl, Exportoptionen, Sprache und Schwellenwerte für Optimierungspotenziale |
| `src/user_inputs/manager.py` | Einlesen und Validieren der Benutzereingaben |
| `config/settings.py` | Ermittlung der effektiven Berichtskonfiguration |

## 24. Tests

Die Machine-Learning-Testsuite deckt unter anderem folgende Bereiche ab:

- Aufbereitung täglicher Daten.
- Eingabevalidierung.
- Behandlung doppelter Beobachtungen.
- Rollierende historische Merkmale.
- Vermeidung zeitlicher Datenlecks.
- Chronologische Datenaufteilung.
- Szenarien zur Trainingseignung.
- Merkmalsauswahl.
- Trennung der Zielvariable.
- Korrekte Zuordnung der Stichprobengewichte.
- Fehlende historische Werte.
- Numerische Vorverarbeitung.
- Kategoriale Kodierung.
- Modellkonfiguration.
- Modelltraining.
- Erstellung von Vorhersagen.
- Regressionsmetriken.
- Aggregation der Vorhersagen.
- Impressionsabdeckung.

Die vollständige Testsuite des Projekts kann mit folgendem Befehl ausgeführt werden:

```bash
python -m pytest -q
```

Der zuletzt dokumentierte vollständige Testlauf des Projekts meldete 1.001 bestandene Tests und 7 bestandene Subtests.

Die zusätzlichen Tests für Benutzereingaben decken optionale Einstellungen, Validierung, Konfigurationspriorität und die Weitergabe der Einstellungen an beide Einstiegspunkte der analytischen Berichte ab.

Automatisierte Tests überprüfen das Verhalten der Implementierung. Sie belegen nicht unabhängig davon die Modellgenauigkeit oder die geschäftliche Wirksamkeit.

### 24.1 Validierung der Integration von Benutzereingaben

Drei Anwendungsläufe verwendeten identische aufbereitete Daten und denselben 30-tägigen Evaluierungszeitraum vom 1. bis zum 30. September 2026. Zwischen den Läufen wurden ausschließlich die vier neuen benutzerorientierten Einstellungen geändert.

| Kennzahl | Ausgangskonfiguration | Strengere Einstellungen | Wiederhergestellte Ausgangskonfiguration |
|---|---:|---:|---:|
| Berichtssprache | `en` | `de` | `en` |
| Minimale zusätzliche Klicks (absolut) | 25 | 75 | 25 |
| Minimale zusätzliche Klicks (relativ) | 0,1 % | 0,3 % | 0,1 % |
| Minimale CTR-Verbesserung | 0,5 Prozentpunkte | 1,5 Prozentpunkte | 0,5 Prozentpunkte |
| Trainingsbeobachtungen | 475.567 | 475.567 | 475.567 |
| Tägliche Vorhersagen | 43.358 | 43.358 | 43.358 |
| Durch ML-Schätzungen abgedeckte Seiten | 2.359 | 2.359 | 2.359 |
| ML-Impressionsabdeckung | 100 % | 100 % | 100 % |
| Geeignete kombinierte Optimierungspotenziale | 82 | 14 | 82 |

Die diagnostischen Machine-Learning-Spalten auf Seitenebene in der CSV-Datei der CTR-Optimierungspotenziale blieben zwischen dem Ausgangslauf und dem Lauf mit strengeren Einstellungen unverändert.

Nach der Wiederherstellung der ursprünglichen Einstellungen stimmten alle 2.359 Zeilen und 49 Spalten dieser CSV-Datei exakt mit dem Ausgangslauf überein.

Auch bei beiden analytischen Excel-Arbeitsmappen stimmten die Arbeitsblattnamen und die eingelesenen Zellwerte mit denen der jeweiligen Ausgangsdateien überein.

Diese Prüfungen zeigen die Konsistenz für den getesteten Datensatz und die getesteten Einstellungen. Der Ausgangslauf wurde mit der neuen Implementierung und nicht mit einer früheren Softwareversion erzeugt.

Der Vergleich der Arbeitsmappen belegt weder eine binäre Übereinstimmung noch die Gleichheit der Formeln oder Formatierungen. Das Experiment belegt außerdem nicht unabhängig davon die Modellgenauigkeit oder Generalisierungsfähigkeit.

## 25. Einschränkungen

### Vorhersagegenauigkeit

Das Modell erklärt nicht die gesamte beobachtete CTR-Variation.

Tägliche Beobachtungen mit geringen Impressionszahlen können erhebliches statistisches Rauschen aufweisen.

### Verfügbarkeit von Merkmalen

Das Modell berücksichtigt folgende Informationen nicht ausdrücklich:

- Text der Suchanfragen.
- Suchintention.
- Markenbezogene gegenüber nicht markenbezogenen Suchanfragen.
- Gerätespezifisches Verhalten.
- Merkmale der Suchergebnisse.
- Seitentitel.
- Meta-Beschreibungen.
- Informationen über Wettbewerber.
- Conversion-Raten.
- Umsatz.

### Historische Minderleistung

Da das Modell aus der beobachteten Website-Leistung lernt, kann es bestehende Minderleistungen in den Trainingsdaten reproduzieren.

Eine vorhergesagte CTR entspricht nicht zwangsläufig der maximal erreichbaren CTR einer Seite.

### Generalisierungsfähigkeit

Die dokumentierten Experimente wurden auf einer realen E-Commerce-Website durchgeführt.

Die Modellleistung auf anderen Websites wurde nicht nachgewiesen.

### Unsicherheit

Die produktiven Machine-Learning-Schätzungen enthalten derzeit keine kalibrierten Vorhersageintervalle.

Die Eignung historischer und Machine-Learning-basierter Optimierungspotenziale sollte nicht als statistischer Nachweis einer Minderleistung interpretiert werden.

### Kausale Interpretation

Das Modell schätzt die CTR anhand beobachteter Zusammenhänge.

Es belegt nicht, dass die Änderung eines Seitentitels, einer Meta-Beschreibung oder eines anderen SEO-Elements zu einer bestimmten Verbesserung führt.

### Geschäftliche Interpretation

Geschätzte zusätzliche Klicks entsprechen nicht unmittelbar zusätzlichen Kunden, zusätzlichem Umsatz oder zusätzlichem Gewinn.

Geschäftliche Ergebnisse hängen von Conversion-Raten, Traffic-Qualität, Kosten und weiteren wirtschaftlichen Faktoren ab.

## 26. Zukünftige Entwicklung

Mögliche zukünftige Verbesserungen umfassen:

- Hyperparameteroptimierung anhand chronologischer Validierung.
- Evaluierung auf mehreren unabhängigen Websites.
- Kalibrierte Vorhersageunsicherheit.
- Feature Engineering auf Suchanfragenebene.
- Gerätespezifische CTR-Schätzung.
- Klassifizierung der Suchintention.
- Analyse markenbezogener Suchanfragen.
- Integration von Merkmalen der Suchergebnisse.
- Überwachung von Model Drift.
- Integration von Conversion- und Umsatzdaten.
- Priorisierung von Optimierungspotenzialen anhand ihres geschäftlichen Werts.
- Kontrollierte Evaluierung tatsächlicher SEO-Maßnahmen.

Diese Punkte stellen mögliche Erweiterungen dar und keine derzeit implementierten produktiven Funktionen.

## 27. Weiterführende Dokumentation

- [Architektur und Datenfluss](ARCHITECTURE_AND_DATA_FLOW.de.md)
- [Bericht zu CTR-Optimierungspotenzialen](CTR_OPPORTUNITIES_REPORT.de.md)
- [CTR-Leistungsbericht](CTR_PERFORMANCE_REPORT.de.md)
- [Berichtsarchitektur](REPORTING_ARCHITECTURE.de.md)
- [Benutzerhandbuch](USER_GUIDE.de.md)
