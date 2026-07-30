# Eksploracja danych — Stack Overflow Developer Survey 2017

Projekt eksploracji i modelowania danych z ankiety **Stack Overflow Developer Survey 2017** (51 392 respondentów × 154 kolumny). Repozytorium prowadzi przez pełny pipeline: od EDA, przez czyszczenie i inżynierię cech, po trzy niezależne zadania uczenia maszynowego — regresję, klasteryzację i klasyfikację.

**Autorzy:** Jan Bancerewicz (198099), Gabriel Myszkier (197711), Franciszek Fabiński (197797)

| | |
|---|---|
| **Dane** | [Stack Overflow Developer Survey 2017 (Kaggle)](https://www.kaggle.com/datasets/stackoverflow/so-survey-2017) |
| **Stack** | Python 3.13 · pandas · numpy · scikit-learn · matplotlib · seaborn |
| **Narzędzia** | uv · JupyterLab · make · Marp |

---

### Raport oraz sprawozdanie z projektu:
- Raport: [StackOverflow2017_raport.pdf](StackOverflow2017_raport.pdf) oraz [raport.html](raport.html),
- Prezentacja: [StackOverflow2017_prezentacja.pdf](StackOverflow2017_prezentacja.pdf). oraz [presentation/prezentacja.md](presentation/prezentacja.md)


---

## Spis treści

1. [Pipeline eksploracji](#pipeline-eksploracji)
2. [Algorytmy ML](#algorytmy-ml)
3. [Najważniejsze wnioski](#najważniejsze-wnioski)
4. [Struktura repo](#struktura-repo)
5. [Uruchomienie](#uruchomienie)

---

## Pipeline eksploracji

```
survey_results_public.csv  (51 392 × 154)
              │
              ▼
   [1]  raport.ipynb ......... EDA: typy kolumn, rozkłady, braki, korelacje
              │
              ▼
   [2]  data_prep.ipynb ...... czyszczenie + inżynieria cech
              │
      ┌───────┼───────────────────┐
      ▼       ▼                   ▼
 df_salary  df_clustering   df_classification
   .pkl        .pkl               .pkl
      │          │                 │
      ▼          ▼                 ▼
   [3a]        [3b]              [3c]
model_salary  model_clustering  model_classification
 REGRESJA      KLASTERYZACJA     KLASYFIKACJA
```

### Etap 1 — EDA ([`raport.ipynb`](notebooks/raport.ipynb))

Exploratory Data Analysis. Kluczowy krok to **automatyczna klasyfikacja 154 kolumn na typy** — nie ręcznie, tylko przez sprawdzenie, czy zbiór unikalnych wartości kolumny zawiera się w znanym słowniku skali:

| Typ | Liczba | Rozpoznanie |
|---|---|---|
| Likert *Agreement* | 44 | wartości ⊆ {Strongly disagree … Strongly agree} |
| Likert *Importance* | 26 | wartości ⊆ {Not at all important … Very important} |
| Likert *Satisfaction* | 6 | wartości ⊆ {Not at all satisfied … Very satisfied} |
| *Influence* | 11 | prefiks `Influence*` |
| Kategoryczne (1 wybór) | 49 | reszta bez separatora |
| Wielokrotny wybór | 22 | wartości zawierają `;` |
| Numeryczne ciągłe | 3 | `Salary`, `ExpectedSalary`, `HoursPerWeek` |
| Oceny 0–10 | 3 | `CareerSat.`, `JobSat.`, `SOSat.` |

Dalej: histogramy i boxploty rozkładów, porównanie zarobków per waluta (przed i po przeliczeniu na USD), macierze korelacji (pełna, maskowana, per grupa pytań) oraz ranking najsilniejszych korelacji dodatnich i ujemnych.

![Zarobki](presentation/images/04_histogramy_num.png)

### Etap 2 — Przygotowanie danych ([`data_prep.ipynb`](notebooks/data_prep.ipynb))

Zamiana surowych odpowiedzi tekstowych na macierz, która pozwala nam przeprowadzać dalsze obliczenia.

| Operacja | Szczegóły |
|---|---|
| Likert → 1–5 | zachowanie porządku ordynalnego (`Strongly disagree`=1 … `Strongly agree`=5) |
| Ordynalne → liczby | `FormalEducation` 1–8, `CompanySize` 1–8, `HomeRemote` 1–4, `CheckInCode` 1–6, `Overpaid` 1–5 |
| `YearsProgram` itp. | parsowanie zakresów tekstowych → środek przedziału |
| Waluty → USD | kursy z 30.06.2017 dla 8 walut (USD, EUR, GBP, INR, CAD, PLN, AUD, RUB) |
| Multi-select → binary OHE | top-15 języków, top-10 frameworków, top-10 baz danych |
| Kraj → OHE | top-20 krajów + zbiorcza kategoria `Other` |

**Obsługa braków — różna per typ kolumny:**

- **Likert** → imputacja **medianą kolumny**. Mediana, nie średnia: zachowuje skalę ordynalną i nie wprowadza wartości spoza 1–5.
- **Kategoryczne** → osobna kategoria `"Unknown"`. Sam fakt nieodpowiedzenia niesie informację.
- **Salary / ExpectedSalary** → **usunięcie wiersza**. Regresja wymaga znanej wartości docelowej; imputacja celu byłaby wprowadzaniem sztucznego sygnału.

**Trzy podzbiory na wyjściu** (zapisane jako `.pkl`):

| Zbiór | Filtr | Cechy | Cel |
|---|---|---|---|
| `df_salary` | pełnoetatowi, `Salary_USD ∈ (1 000; 400 000)` | doświadczenie, edukacja, firma, stos technologiczny, kraj | `Salary_USD` (ciągły) |
| `df_clustering` | tylko `Professional developer` | 44 kolumny Likert *Agreement* | brak (nienadzorowane) |
| `df_classification` | wypełniona `JobSatisfaction` (~78% zbioru) | 26× *Importance* + 6× *Satisfaction* + firma/remote/staż | `JobSat_Label` ∈ {Low, Medium, High} |


Binowanie `JobSatisfaction` (0–10) na trzy klasy — surowy rozkład jest silnie lewoskośny, a progi (5 / 7) dobrano tak, by żadna klasa nie zeszła poniżej 20% zbioru:

![Binowanie JobSatisfaction](presentation/images/40_dataprep_jobsat_binning.png)

### Etap 3 — Modelowanie
Każdy notebook efektywnie przeprowadza poniższy schemat:
**baseline → model główny → walidacja krzyżowa → interpretacja → eksperymenty alternatywne**.

---

## Algorytmy ML

### 🎯 Cel 1 — Regresja zarobków ([`model_salary.ipynb`](notebooks/model_salary.ipynb))

**Zadanie:** przewidzieć `Salary_USD` (zmienna ciągła) na podstawie doświadczenia, wykształcenia, stosu technologicznego i kraju.

| Model | Rola | Konfiguracja |
|---|---|---|
| **`LinearRegression`** | baseline | domyślna |
| **`RandomForestRegressor`** | model główny | `n_estimators=100, max_depth=15` |
| **`RandomForestRegressor` + `log1p(y)`** | eksperyment E1 | log-transformacja celu |
| **`GradientBoostingRegressor`** | eksperyment E2 | `n_estimators=200, max_depth=5, lr=0.05` |

**Baseline — regresja liniowa.** Zakłada, że zarobki są ważoną sumą cech, i dobiera wagi $\mathbf{w}$ minimalizując sumę kwadratów reszt:

$$\hat{y} = \mathbf{w}^\top \mathbf{x} + b \qquad \min_{\mathbf{w},\,b} \sum_{i=1}^{n} \bigl(y_i - \hat{y}_i\bigr)^2$$

**Model główny — Random Forest.** Las buduje $B$ drzew, każde na losowej próbce bootstrapowej obserwacji (*bagging*) i losowym podzbiorze cech w każdym podziale, a predykcję uśrednia:

$$\hat{y} = \frac{1}{B} \sum_{b=1}^{B} T_b(\mathbf{x})$$

Uśrednianie redukuje wariancję pojedynczego drzewa (które łatwo się przeucza) i pozwala modelować **nieliniowe** zależności oraz interakcje między cechami. Nie wymaga skalowania (drzewa dzielą po progach, nie po odległościach) i udostępnia `feature_importances_` — sumę spadków niedokładności ważonych liczbą próbek w węźle.

**Gradient Boosting** (eksperyment E2) buduje drzewa **sekwencyjnie**, gdzie każde kolejne uczy się residuów poprzednika, ze współczynnikiem uczenia $\nu$:

$$F_m(\mathbf{x}) = F_{m-1}(\mathbf{x}) + \nu \, h_m(\mathbf{x}), \qquad h_m \approx -\frac{\partial L}{\partial F_{m-1}}$$

**Metryki:**

$$\mathrm{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i - \hat{y}_i)^2} \qquad \mathrm{MAE} = \frac{1}{n}\sum_{i=1}^{n}\lvert y_i - \hat{y}_i \rvert \qquad R^2 = 1 - \frac{\sum_i (y_i - \hat{y}_i)^2}{\sum_i (y_i - \bar{y})^2}$$

RMSE karze duże pomyłki kwadratowo (wrażliwy na outliery), MAE traktuje wszystkie błędy liniowo, $R^2$ mówi, jaką część wariancji zarobków model wyjaśnia ponad predykcję średnią. Walidacja: 5-fold `KFold`.

### Wyniki

| Model | RMSE | MAE | R² (test) | R² (5-fold CV) |
|---|---|---|---|---|
| `LinearRegression` | $23 447 | $17 486 | 0,6289 | **0,6448** ± 0,0210 |
| `RandomForestRegressor` | $23 597 | $17 295 | 0,6242 | 0,6415 ± 0,0245 |
| RF + `log1p(y)` | $24 319 | — | 0,6008 | — |
| `GradientBoostingRegressor` | **$22 927** | — | **0,6452** | — |

> ⚠️ **Random Forest nie pobił baseline'u.** Różnica R² między regresją liniową a lasem (0,6448 vs 0,6415 w CV) mieści się w odchyleniu standardowym — modele są statystycznie nierozróżnialne. Log-transformacja celu **pogorszyła** wynik (R² 0,60). Jedynie Gradient Boosting daje marginalną przewagę (+0,016 R² nad baseline).

`country_United States` odpowiada za ~39% całkowitej ważności cech, `YearsCodedJob` za ~18% — razem ponad połowa. Wszystkie technologie (języki, frameworki, bazy) razem to poniżej 10%:

![Ważność cech — regresja](presentation/images/41_salary_feature_importances.png)

---

### 🎯 Cel 2 — Klasteryzacja postaw ([`model_clustering.ipynb`](notebooks/model_clustering.ipynb))

**Zadanie:** odkryć naturalne grupy wśród zawodowych deweloperów na podstawie 44 pytań o postawy i wartości. Uczenie **nienadzorowane** — zbiór nie zawiera etykiet grup.

| Algorytm | Rola |
|---|---|
| **`StandardScaler`** | preprocessing — **konieczny** |
| **`KMeans`** | algorytm główny, `k` dobrane empirycznie, `n_init=20` |
| **`PCA(2)`** | wizualizacja separacji klastrów |
| **`DBSCAN`** | eksperyment E3 — wykrywanie outlierów, `eps=2.0, min_samples=50` |

**Jak działa K-Means?** Algorytm szuka podziału zbioru na $k$ rozłącznych grup $C_1,\dots,C_k$ minimalizującego sumę kwadratów odległości od centroidów (inercja / WCSS):

$$J = \sum_{i=1}^{k} \sum_{\mathbf{x} \in C_i} \lVert \mathbf{x} - \boldsymbol{\mu}_i \rVert^2, \qquad \boldsymbol{\mu}_i = \frac{1}{|C_i|}\sum_{\mathbf{x}\in C_i}\mathbf{x}$$

Iteracyjnie (algorytm Lloyda): przypisz każdy punkt do najbliższego centroidu $\; c(\mathbf{x}) = \arg\min_i \lVert \mathbf{x}-\boldsymbol{\mu}_i \rVert^2 \;$ → przelicz centroidy jako średnie → powtórz do zbieżności.

**Standaryzacja jest niezbędna** — K-Means opiera się na odległości euklidesowej, więc bez `StandardScaler` kolumny o większej wariancji zdominowałyby podział:

$$z_j = \frac{x_j - \mu_j}{\sigma_j}$$

**Dobór `k`:** dwa niezależne kryteria dla $k \in [2, 10)$. **Silhouette** dla punktu $i$, gdzie $a(i)$ to średnia odległość do punktów własnego klastra, a $b(i)$ — do najbliższego obcego:

$$s(i) = \frac{b(i) - a(i)}{\max\{a(i),\, b(i)\}} \in [-1, 1]$$

Wartości bliskie 1 oznaczają dobrze odseparowane klastry, bliskie 0 — nakładające się.


### Wyniki

| Kryterium | Wartość |
|---|---|
| Zbiór | 36 131 zawodowych deweloperów × 44 cechy |
| Najlepsze `k` wg Silhouette | **3** (score = **0,1300**) |
| Rozkład klastrów | 25 959 (71,8%) · 10 171 (28,2%) · **1 (0,0%)** |
| PCA(2) — wyjaśniona wariancja | 16,4% |
| E1 — cechy *Importance* | najlepsze `k`=2, Silhouette = 0,2678 |

> ⚠️ **Struktura klastrowa jest bardzo słaba.** Silhouette 0,13 oznacza klastry mocno na siebie nachodzące — przy wyraźnej strukturze oczekiwalibyśmy > 0,5. Dodatkowo trzeci „klaster" to **dokładnie jeden respondent** (osoba odpowiadająca skrajnie na wszystkie pytania), czyli faktyczny podział to $k=2$ plus pojedynczy outlier.

Widać to na centrach klastrów — klastry 0 i 1 różnią się głównie **natężeniem** odpowiedzi (`ProblemSolving` 4,90 vs 4,21), a nie kierunkiem. To raczej **styl odpowiadania na ankietę** (entuzjaści vs umiarkowani) niż dwa odrębne typy postaw. Kolumna „Klaster 2" z wartościami dokładnie 1,00 / 5,00 to ten jeden outlier:

![Centra klastrów](presentation/images/42_clustering_centers.png)

---

### 🎯 Cel 3 — Klasyfikacja satysfakcji ([`model_classification.ipynb`](notebooks/model_classification.ipynb))

**Zadanie:** klasyfikacja **wieloklasowa** — `JobSatisfaction` (0–10) zbinowana do `Low` (0–5), `Medium` (6–7), `High` (8–10).

| Model | Rola | Konfiguracja |
|---|---|---|
| **`DecisionTreeClassifier`** | baseline interpretowalny | `max_depth=5, class_weight='balanced'` |
| **`RandomForestClassifier`** | model główny | `n_estimators=100, class_weight='balanced'` |
| **`RandomForestClassifier`** (binarnie) | eksperyment E1 | `Low` vs `High`, bez `Medium` |
| **`RandomForestClassifier`** + `Cluster` | eksperyment E2 | numer klastra z Celu 2 jako dodatkowa cecha |
| **`GradientBoostingClassifier`** | eksperyment E3 | `n_estimators=200, max_depth=4, lr=0.05` |

**Baseline — drzewo decyzyjne.** Rekurencyjnie dzieli zbiór po progach na pojedynczych cechach, wybierając podział maksymalizujący spadek **nieczystości Giniego** ($p_k$ — udział klasy $k$ w węźle):

$$G(t) = 1 - \sum_{k=1}^{K} p_k^2, \qquad \Delta G = G(t) - \frac{n_L}{n}G(t_L) - \frac{n_R}{n}G(t_R)$$

Ograniczenie `max_depth=5` daje model, którego reguły da się narysować i przeczytać.

**Model główny — Random Forest.** Pojedyncze drzewo jest niestabilne; las 100 drzew głosuje większościowo, co redukuje wariancję:

$$\hat{y} = \arg\max_{k} \sum_{b=1}^{B} \mathbb{1}\bigl[T_b(\mathbf{x}) = k\bigr]$$

**`class_weight='balanced'`** przypisuje klasom wagi odwrotnie proporcjonalne do ich liczności, żeby rzadka klasa `Low` (22,2%) nie została zignorowana:

$$w_k = \frac{n}{K \cdot n_k}$$

**Metryki.** Dla każdej klasy liczymy precyzję i czułość, a `F1` to ich średnia harmoniczna; **F1 macro** uśrednia po klasach z **równą wagą**, więc nie faworyzuje dominującej klasy `High`:

$$F_1^{(k)} = 2\cdot\frac{P_k \cdot R_k}{P_k + R_k}, \qquad F_1^{\text{macro}} = \frac{1}{K}\sum_{k=1}^{K} F_1^{(k)}$$

Przy niezbalansowanych klasach accuracy byłoby mylące. Walidacja: **5-fold `StratifiedKFold`** (zachowuje proporcje klas w foldach).

### Wyniki

| Model | Accuracy | F1 macro (test) | F1 macro (5-fold CV) |
|---|---|---|---|
| Losowy baseline | — | ~0,33 | — |
| `DecisionTreeClassifier` | 0,4118 | 0,3917 | 0,3893 ± 0,0083 |
| `RandomForestClassifier` | 0,4336 | **0,4118** | **0,4124** ± 0,0089 |
| `GradientBoostingClassifier` | **0,4887** | 0,3833 | — |

Random Forest bije losowy baseline (0,41 vs 0,33), ale wynik pozostaje niski. `GradientBoosting` ma **najwyższą accuracy i najniższe F1 macro**

Macierz pomyłek pokazuje, że błędy są **rozlane po wszystkich klasach** — 29,5% obserwacji `Low` trafia do `High`, a 20,3% `High` do `Low`. Model nie myli tylko klas sąsiednich; sygnał w danych jest po prostu słaby:

![Macierz pomyłek — RandomForest](presentation/images/43_classification_confusion_rf.png)

**Eksperymenty:**

- **E1 (binarnie `Low` vs `High`)** — 5-fold F1 = 0,7248, ale to F1 klasy pozytywnej w zadaniu 2-klasowym; F1 macro tego modelu to 0,61. Zestawianie 0,72 z 0,41 z zadania 3-klasowego, jak robi to notebook, porównuje różne metryki na różnych zbiorach.
- **E2 (numer klastra jako cecha)** — 0,4123 vs 0,4124 bez klastra, czyli **zero zmiany**. Spodziewane: klastrowanie dało jeden singleton, a etykiety mapują się tylko na podzbiór zawodowych deweloperów.

---

### Zestawienie algorytmów

| Notebook | Typ zadania | Baseline | Model główny | Alternatywy | Metryka główna |
|---|---|---|---|---|---|
| `model_salary` | regresja | `LinearRegression` | `RandomForestRegressor` | log-target, `GradientBoosting` | RMSE / R² |
| `model_clustering` | klasteryzacja | — | `KMeans` | `DBSCAN`, cechy *Importance* | Silhouette |
| `model_classification` | klasyfikacja 3-klasowa | `DecisionTree` | `RandomForestClassifier` | binarna, +`Cluster`, `GradientBoosting` | F1 macro |

Zbiorcze porównanie modeli regresji — słupki to R², czerwona linia to RMSE. Dobrze widać, że cztery bardzo różne modele leżą praktycznie na jednym poziomie:

![Porównanie modeli regresji](presentation/images/44_salary_model_comparison.png)

---

## Najważniejsze wnioski

### 1. O zarobkach decyduje przede wszystkim geografia, nie technologia

W modelu regresji `country_*`  dominuje ranking `feature_importances_` — różnice USA vs Europa vs Azja przewyższają wpływ wszystkich pozostałych cech razem wziętych. Dopiero za krajem plasują się **doświadczenie** (`YearsCodedJob`, `YearsProgram`) i **stos technologiczny** (język, framework).

> ⚠️ Zastrzeżenie: przeliczenie po kursie dolara z dnia przeprowadzenia ankiety **nie uwzględnia siły nabywczej (PPP)**. Model ocenia bezwględną ilość zarabianej gotówki.

### 2. Zależność zarobków od cech jest w praktyce addytywna

Wbrew oczekiwaniom **Random Forest nie pobił regresji liniowej** — R² w 5-fold CV wynosi 0,6415 dla lasu i 0,6448 dla modelu liniowego, czyli różnica mieści się w odchyleniu standardowym. Log-transformacja celu pogorszyła wynik (R² 0,60), a Gradient Boosting dał tylko marginalną przewagę (0,6452).

### 3. Postawy deweloperów **nie** tworzą wyraźnych klastrów

Klasteryzacja K-Means na 44 pytaniach *Agreement* dała Silhouette zaledwie **0,13** — klastry mocno na siebie nachodzą (przy wyraźnej strukturze oczekiwalibyśmy > 0,5). Co więcej, „optymalne" $k=3$ oznacza w praktyce podział 71,8% / 28,2% plus **trzeci klaster liczący dokładnie jednego respondenta**.



### 4. Korelacje w danych ankietowych są mocno zróżnicowane

Prawie wszystkie |r| < 0,4. Najciekawsza korelacja ujemna: **`InfluenceTechStack` ↔ `CompanySize` (r ≈ –0,34)** — im większa firma, tym mniejszy wpływ pojedynczego programisty na stos technologiczny.

![Macierz korelacji](presentation/images/29_corr_full.png)

---

## Struktura repo

```
data-mining-project/
├── data/                          # dane wejściowe (CSV z Kaggle) + pliki .pkl — poza gitem
├── notebooks/
│   ├── raport.ipynb               # [1] EDA: typy kolumn, rozkłady, korelacje
│   ├── data_prep.ipynb            # [2] czyszczenie, kodowanie, 3 podzbiory .pkl
│   ├── model_salary.ipynb         # [3a] regresja — LinearRegression, RandomForest, GradientBoosting
│   ├── model_clustering.ipynb     # [3b] klasteryzacja — KMeans, DBSCAN, PCA
│   └── model_classification.ipynb # [3c] klasyfikacja — DecisionTree, RandomForest, GradientBoosting
├── presentation/                  # slajdy Marp + wygenerowane wykresy (images/)
├── scripts/
│   ├── strip_notebook_outputs.py  # czyszczenie outputów przed commitem
│   └── generate_notebooks.py      # pomocniczy generator notebooków
├── makefile                       # install / lab / notebook / kernel / strip-outputs / clean
├── pyproject.toml                 # zależności (uv)
└── uv.lock
```
---


## Uruchomienie

### Wymagania

- **Python ≥ 3.13**
- **[uv](https://docs.astral.sh/uv/)** — menedżer zależności i środowisk
- `make` (opcjonalnie — wszystkie komendy da się wywołać ręcznie)

Instalacja `uv`, jeśli go nie masz:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 1. Instalacja zależności

```bash
make install
```

dBez `make`:

```bash
uv sync
```

Tworzy `.venv/` i instaluje: pandas, numpy, scikit-learn, matplotlib, seaborn, jupyterlab, notebook, ipykernel.

### 2. Pobranie danych

**Pliki CSV nie są w repozytorium** — są zbyt duże i wykluczone przez `.gitignore`. Trzeba je pobrać ręcznie.

1. Wejdź na [kaggle.com/datasets/stackoverflow/so-survey-2017](https://www.kaggle.com/datasets/stackoverflow/so-survey-2017)
2. Pobierz i rozpakuj archiwum
3. Umieść **oba** pliki w katalogu `data/`:

```
data/
├── survey_results_public.csv
└── survey_results_schema.csv
```

Notebooki modelowe same wykrywają ścieżkę — szukają CSV kolejno w `./`, `../data/` i `data/`, więc działają zarówno uruchomione z katalogu `notebooks/`, jak i z korzenia repo. Pliki pośrednie `.pkl` zapisywane są obok CSV, czyli w `data/`.

### 3. Uruchomienie Jupytera

```bash
make lab
```

albo klasyczny interfejs:

```bash
make notebook
```

Domyślny token to `dev` → otwórz `http://localhost:8888/?token=dev`. Własny token:

```bash
make lab TOKEN=mojtoken
```

### 4. Kolejność wykonania notebooków

Notebooki modelowe **wymagają plików `.pkl` wygenerowanych przez `data_prep.ipynb`**. Uruchom w tej kolejności:

| # | Notebook | Wejście | Wyjście |
|---|---|---|---|
| 1 | [`raport.ipynb`](notebooks/raport.ipynb) | oba CSV | wykresy EDA (opcjonalny — nie jest zależnością) |
| 2 | [`data_prep.ipynb`](notebooks/data_prep.ipynb) | `survey_results_public.csv` | `data/df_salary.pkl`, `data/df_clustering.pkl`, `data/df_classification.pkl` |
| 3a | [`model_salary.ipynb`](notebooks/model_salary.ipynb) | `df_salary.pkl` | metryki regresji |
| 3b | [`model_clustering.ipynb`](notebooks/model_clustering.ipynb) | `df_clustering.pkl` | podział na klastry |
| 3c | [`model_classification.ipynb`](notebooks/model_classification.ipynb) | `df_classification.pkl` + `df_clustering.pkl` (eksperyment E2) | metryki klasyfikacji |

Notebooki `3a`–`3c` są od siebie niezależne i można je uruchamiać w dowolnej kolejności — z jednym wyjątkiem: eksperyment **E2** w `model_classification.ipynb` potrzebuje `df_clustering.pkl` (ten plik powstaje już w kroku 2, więc w praktyce wystarczy wykonać `data_prep`).

W JupyterLab najprościej: **Run → Run All Cells** dla każdego notebooka po kolei.

### Kernel w VS Code / PyCharm

Jeśli edytor nie widzi środowiska automatycznie, zarejestruj kernel:

```bash
make kernel
```

**VS Code:**
1. Zainstaluj rozszerzenie [Jupyter](https://marketplace.visualstudio.com/items?itemName=ms-toolsai.jupyter).
2. Wykonaj `make kernel`.
3. Otwórz dowolny `.ipynb` i wybierz kernel `eksploracja-danych` (prawy górny róg).

Alternatywnie uruchom `make lab`, a w VS Code użyj **Jupyter: Specify Jupyter Server for Connections** i podaj `http://localhost:8888/?token=dev`.

**PyCharm:**
1. Uruchom `make lab` lub `make notebook`.
2. W ustawieniach Jupyter dodaj serwer: `http://localhost:8888`, token `dev`.
3. Jeśli kernel się nie pojawia — `make kernel`.

### Porządki

```bash
make strip-outputs
```

Usuwa outputy ze wszystkich notebooków (skrypt [`scripts/strip_notebook_outputs.py`](scripts/strip_notebook_outputs.py)) — warto wykonać **przed commitem**, żeby nie wrzucać do repo megabajtów zakodowanych obrazków.

```bash
make clean
```

Czyści `__pycache__/`, `*.pyc` i `.ipynb_checkpoints/`.

### Prezentacja

Pliki w `presentation/` są przygotowane pod [Marp](https://marp.app/). Aby wygenerować slajdy, otwórz katalog `presentation/` w VS Code z rozszerzeniem Marp for VS Code i użyj **Export Slide Deck**.

---

## Autorzy

@JanBancerewicz

@gre-v-el

@fist-it