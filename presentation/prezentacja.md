---
marp: true
theme: default
paginate: true
size: 16:9
header: 'Eksploracja Danych – Etap 1'
footer: 'Stack Overflow Developer Survey 2017'
style: |
  section {
    font-family: 'Calibri', 'Segoe UI', sans-serif;
    background: #ffffff;
    color: #2c3e50;
    padding: 35px 55px 50px 55px;
  }
  section.lead {
    background: linear-gradient(135deg, #1a3a5c 0%, #2c5282 100%);
    color: #ffffff;
    text-align: center;
  }
  section.lead h1 {
    color: #ffffff;
    font-size: 2.4em;
    margin-bottom: 0.3em;
    border: none;
  }
  section.lead h2 {
    color: #cbd5e0;
    font-weight: 400;
    font-size: 1.2em;
    margin-top: 0;
  }
  section.lead p {
    color: #cbd5e0;
  }
  h1 {
    color: #1a3a5c;
    font-size: 1.7em;
    margin-bottom: 0.5em;
    letter-spacing: -0.01em;
  }
  h2 {
    color: #2c5282;
    font-size: 1.15em;
    margin-bottom: 0.4em;
  }
  h3 {
    color: #ed8936;
    font-size: 1.0em;
    margin-bottom: 0.3em;
  }
  strong {
    color: #ed8936;
  }
  ul, ol {
    line-height: 1.5;
  }
  li {
    margin-bottom: 0.25em;
  }
  img {
    display: block;
    margin: 0 auto;
    max-height: 380px;
    max-width: 100%;
  }
  .columns img, .columns-3 img {
    max-height: 360px;
  }
  .columns {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 30px;
  }
  .columns-3 {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 20px;
  }
  .stat {
    font-size: 2.2em;
    color: #ed8936;
    font-weight: bold;
    line-height: 1;
  }
  .label {
    font-size: 0.85em;
    color: #4a5568;
  }
  table {
    margin: 0 auto;
  }
  footer, header {
    color: #718096;
    font-size: 0.7em;
  }
  code {
    background: #edf2f7;
    color: #c05621;
    padding: 2px 6px;
    border-radius: 3px;
  }
---

<!-- _class: lead -->

# Eksploracja Danych – Etap 1

## Stack Overflow Developer Survey 2017

Gabriel Myszkier · Jan Bancerewicz · Franciszek Fabiński

8 maja 2026

---

# Cel eksploracji

## Co chcemy odkryć?

- **Charakterystyka społeczności** programistów: kim są respondenci, jak pracują, czego używają
- **Czynniki wpływające na zarobki** i satysfakcję zawodową
- **Wzorce w odpowiedziach** – czy postawy i opinie tworzą spójne grupy
- **Ocena jakości danych** pod kątem dalszej eksploracji (klasyfikacja, klastrowanie)

## Kryteria sukcesu

Poznanie całości zbioru danych, identyfikacja problemów jakościowych oraz wyłonienie hipotez do dalszej analizy w kolejnym etapie.

---

# Zbiór danych – Stack Overflow

<div class="columns">

<div>

## Czym jest źródło?

- **Stack Overflow** – największe forum programistów na świecie (od 2008)
- **Coroczna ankieta** od 2011 dla społeczności
- **Edycja 2017** – siódma edycja badania
- Tematy: doświadczenie, technologie, rynek pracy, rekrutacja, opinie

</div>

<div>

## Pliki

- `survey_results_public.csv` – odpowiedzi
- `survey_results_schema.csv` – mapa: nazwa kolumny -> pełne pytanie
- Dokument PDF z metodyką

**Schemat** zawiera 154 wpisy (153 pytania + Respondent ID).

</div>

</div>

---

# Skala zbioru

<div class="columns-3">

<div style="text-align:center;">
<div class="stat">51 392</div>
<div class="label">przykładów</div>
</div>

<div style="text-align:center;">
<div class="stat">154</div>
<div class="label">kolumny</div>
</div>

<div style="text-align:center;">
<div class="stat">~7,9 mln</div>
<div class="label">komórek danych</div>
</div>

</div>

<br>

## Kontekst kompletności

- Strona badania deklaruje **64 000** odpowiedzi – w pliku publicznym znajduje się **80,3%** z nich
- Brakujące **19,7%** zostało prawdopodobnie odfiltrowane przez organizatorów (niska jakość, niedbałe lub złośliwe wpisy)
- **45,3%** wszystkich komórek to wartości NA – powodu pytań warunkowych i opcjonalnych

---

# Typy atrybutów i charakterystyka ankiety

<div class="columns">

<div>

## 43 nominalnych · 107 porządkowych · 3 numeryczne

- **Nominalne (43)**: 20 jednokrotnego wyboru + 23 wielokrotnego wyboru, część z opcją własnej odpowiedzi
- **Porządkowe (107)**: dominuje **skala Likerta 1–5** – Agreement (44), Importance (26), Satisfaction (6), plus 11 pytań Influence
- **Numeryczne (3)**: 3 ciągłe (płaca i godziny w tygodniu)

</div>

<div>

## Pytania warunkowe i braki

- **37 pytań** wyświetlanych warunkowo
- **2 pytania** wyświetlane losowo
- **1 pytanie** o bardziej skomplikowanym warunku wyświetlania
- Wiele pytań **nie wymagało odpowiedzi**
- Pusta odpowiedź `"NA"` -> pandas interpretuje jako `NaN` -> **nie wymaga dodatkowej obróbki**

</div>

</div>

---

<!-- _class: lead -->

# Atrybuty numeryczne

## Salary · ExpectedSalary · HoursPerWeek

---

# Histogramy atrybutów numerycznych
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

![h:450](images/04_histogramy_num.png)

Silne piki przy 0 sugerują brak deklarowania pełnych kwot.

---

# Wykresy pudełkowe i wartości oddalone

![w:720](images/05_boxploty_num.png)

<div class="columns">

<div>

## Wartości oddalone

- **Salary**: 157 odst. (~1,2%)
- **ExpectedSalary**: 26 odst. (~1%)
- **HoursPerWeek**: 2 332 odst. – wynik silnej koncentracji przy 0–1 h

</div>

<div>


## Wniosek

Outliery **nie są skrajnie odległe** od reszty rozkładu – wskazuje to na **dobrą filtrację** danych przed publikacją oraz formularz wymuszający format wejścia.

</div>

</div>

---

# Problem z walutą
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

<div class="columns">

<div>

![w:800](images/06_currency_dist.png)

</div>

<div>

## Salary i ExpectedSalary podawane w **walucie respondenta**

(pytanie `Currency`)

- USD ~32%, EUR ~27%, GBP ~10%, INR ~10%
- 8 najczęstszych walut pokrywa **~90%** odpowiedzi

## Strategia

Pomnożyć kwoty przez kursy z **30 czerwca 2017** (data publikacji danych) – źródło: exchange-rates.org.

</div>

</div>

---

# Salary i ExpectedSalary – przed przeliczeniem (1/2)

<div class="columns">

<div>

![w:550](images/07_salary_per_currency_USD_EUR.png)

**USD** (n=4 288, mediana 90k) i **EUR** (n=3 182, mediana 41k)

</div>

<div>

![w:550](images/08_salary_per_currency_GBP_INR.png)

**GBP** (n=1 383, mediana 49k) i **INR** (n=795, mediana 7k)

</div>

</div>

---

# Salary i ExpectedSalary – przed przeliczeniem (2/2)

<div class="columns">

<div>

![w:550](images/09_salary_per_currency_CAD_PLN.png)

**CAD** (n=662, mediana 53k) i **PLN** (n=311, mediana 20k)

</div>

<div>

![w:550](images/10_salary_per_currency_AUD_RUB.png)

**AUD** (n=270, mediana 66k) i **RUB** (n=187, mediana 15k)

</div>

</div>

---

# 8 walut – wykresy pudełkowe

<div class="columns">

<div>

![w:480](images/11_boxplot_per_currency_raw.png)

**Przed przeliczeniem** – mediany w jednostkach lokalnych są **nieporównywalne** (PLN 20k vs USD 90k).

</div>

<div>

![w:480](images/12_boxplot_per_currency_USD.png)

**Po przeliczeniu na USD** – teraz widać hierarchię: USD ≈ \$90k, GBP ≈ \$63k, AUD ≈ \$51k, EUR ≈ \$47k, CAD ≈ \$41k.

</div>

</div>

---

# Salary i ExpectedSalary – łącznie w USD
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

<div class="columns">

<div>

![h:550](images/15_all_currencies_combined_capped.png)
</div>

<div>

**n = 11 078** (Salary), mediana **\$56 998** · **ExpectedSalary** mediana **\$35 000**. Globalna mediana niższa niż w USA z powodu krajów rozwijających się (Indie, Rosja).
</div>

</div>



---

# Atrybuty porządkowe – skala 0–10

![w:1000](images/18_numeric_0_10.png)

<div class="columns-3">

<div>

### CareerSatisfaction
Mediana **8** – wysoka satysfakcja z kariery

</div>

<div>

### JobSatisfaction
Mediana **7** – niższa od ogólnej kariery

</div>

<div>

### StackOverflowSatisfaction
Mediana **9** – najwyższa, silna lojalność

</div>

</div>

---

<!-- _class: lead -->

# Atrybuty Likerta

## 4 grupy tematyczne, łącznie ~75 pytań

---

# Agreement (44 pytania) i Importance (26 pytań)
<style scoped>  
  img {  
    max-height: 420px;  
  }  
</style>

<div class="columns">

<div>

![w:460](images/19_agreement_likert.png)

### Agreement
Postawy o pracy, narzędziach, SO

</div>

<div>

![w:460](images/20_importance_likert.png)

### Importance
Priorytety w pracy/rekrutacji – **rola, kompensacja i komunikacja na szczycie**.

</div>

</div>

---

# Satisfaction (sprzęt) i Influence (wpływ na zakupy)
<style scoped>  
  img {  
    max-height: 420px;  
  }  
</style>

<div class="columns">

<div>

![w:460](images/21_satisfaction_likert.png)

### Satisfaction
Sprzęt: monitor, CPU, RAM, dysk – **dominują oceny 4 i 5** (zadowolenie).

</div>

<div>

![w:460](images/22_influence_likert.png)

### Influence
Wpływ na decyzje zakupowe – **dominuje "1: brak wpływu"** dla większości kategorii.

</div>

</div>

---

<!-- _class: lead -->

# Atrybuty kategoryczne i wielokrotnego wyboru

## Kim są respondenci, jak pracują, czego używają

---

# Pytania kategoryczne – część 1
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

<div class="columns">

<div>

![w:450](images/23_categorical_part1.png)

</div>
<div>

Profesja, kraj, edukacja, zatrudnienie, firma, doświadczenie. Dominują: USA + Indie, Bachelor's degree, full-time, Web/Full-stack.

</div>
</div>

---

# Pytania kategoryczne – części 2 i 3

<div class="columns">

<div>

![w:460](images/24_categorical_part2.png)

### Środowisko pracy
Currency, godzina rozpoczęcia, kontrola wersji, commity, tabs vs spaces, Overpaid (mediana: somewhat underpaid).

</div>

<div>

![w:460](images/25_categorical_part3.png)

### Aktywność na Stack Overflow
Większość znajduje odpowiedzi **kilka razy w tygodniu**, ale rzadko zadaje pytania.

</div>

</div>

---

# Multi-select – typy developerów, technologie
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

<div class="columns">
<div>

![h:550](images/26_multiselect_part1.png)
</div>
<div>

**Web developer** dominuje (~50%), **MobileDeveloper** głównie Android+iOS, **Self-taught** w 50%+ przypadków, **Vacation/days off** najważniejszym benefitem.
</div>
</div>

---

# Multi-select – języki, frameworki, bazy, narzędzia
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

<div class="columns">
<div>

![h:500](images/27_multiselect_part2.png)
</div>
<div>

**JavaScript, SQL, Java, C#** najczęstsze · **Node.js, AngularJS, .NET Core** · **MySQL** · **VS, Notepad++, Sublime** · **Agile, Scrum**.
</div>
</div>

---

# Demografia respondentów

## Reprezentacyjność respondentów

- **Gender**: ~62% Mężczyźni, ~6% Kobiety
- **Race**: ~48% biali, długi ogon mniejszości
- **StackOverflowDevices**: ~70% Desktop, ~25% Android browser, ~10% iOS browser
- Najważniejsze metryki oceny pracownika: **Customer satisfaction** (~45%), **On time/in budget** (~35%)

Zbiór jest **silnie stronniczy** demograficznie – wnioski uogólniające na całą populację programistów wymagają ostrożności.

---

<!-- _class: lead -->

# Korelacje między atrybutami

## Czy wzorce w odpowiedziach układają się w grupy?

---

# Pełna macierz korelacji – 109x109
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

<div class="columns">

<div>

![h:550](images/28_corr_full_umasked.png)

</div>

<div>

## Problem ze spólnymi przykładami

Niektóre pary atrybutów nie mają, lub mają niewiele wspólnych przykładów. Zdecydowaliśmy wymaskować komórki macierzy o liczbie wspólnych przykładów mniejszej niż 500 (~1% zbioru).

</div>

</div>

---

# Wymaskowana macierz korelacji – 109x109
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

<div class="columns">

<div>

![h:550](images/29_corr_full.png)

</div>

<div>

## Trzy oczywiste klastry

### 1. Influence*
Pytania o wpływ na decyzje (Cloud, Servers, Database) – **silny blok** w prawym dolnym rogu.

### 2. EquipmentSatisfied*
CPU, RAM, RW, Storage – **wewnętrznie spójne**.

### 3. StackOverflow* (lewy górny róg)
JobSearch, JobListing, CompanyPage – **klaster zachowań związanych z pracą**.

</div>

</div>

---

# Korelacje wewnątrz grup Likerta

<div class="columns">

<div>

![w:480](images/30_corr_agreement.png)

### Agreement (44 pytania)
- **StackOverflowHelpful &harr; StackOverflowBetter** (r ≈ 0.45)
- ProblemSolving &harr; ChallengeMyself (r ≈ 0.42)
- ProblemSolving &harr; BuildingThings (r ≈ 0.40)

</div>

<div>

![w:480](images/31_corr_importance.png)

### Importance (26 pytań)
- ImportantHiringEducation &harr; EducationImportant (r ≈ 0.47)
- ImportantHiringCompanies &harr; ImportantHiringTitles (r ≈ 0.44)
- ImportantHiringRep &harr; ImportantHiringOpenSource (r ≈ 0.43)

</div>

</div>

---

# Korelacje między grupami

![w:1100](images/32_corr_cross_group.png)

**YearsCodedJob &harr; YearsProgram** (r ≈ 0.80) · **JobSatisfaction &harr; CareerSatisfaction** (r ≈ 0.65) · **StackOverflowSatisfaction** &harr; **StackOverflowBetter** (r ≈ 0.44), &harr; **Helpful** (r ≈ 0.41).

---

# Top 20 najmocniejszych korelacji
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

<div class="columns">

<div>

![h:520](images/33_top_positive_corr.png)

</div>

<div>

## Interpretacja

### Trywialne, ale potwierdzające
- **YearsCodedJob &harr; YearsProgram** (r ≈ 0.80)
- **YearsCodedJobPast &harr; YearsProgram** (r ≈ 0.74)
- **InfluenceCloud/Servers/Database** wzajemnie (r ≈ 0.7)

### Sprzęt i postawy
- **EquipmentSatisfied** RAM/CPU/RW (r ≈ 0.6–0.7)
- **JobSatisfaction &harr; CareerSatisfaction** (r ≈ 0.65)

</div>

</div>

---

# Top 20 najmocniejszych korelacji ujemnych
<style scoped>  
  img {  
    max-height: unset;  
  }  
</style>

<div class="columns">

<div>

![h:480](images/34_top_negative_corr.png)

</div>

<div>

## Interpretacja

### Najmocniejsze
- **InfluenceTechStack &harr; CompanySize** (r ≈ –0.34) – w większych firmach pojedynczy programista ma mniejszy wpływ
- **StackOverflowSatisfaction &harr; Moderation** (r ≈ –0.33)
- **HomeRemote &harr; CollaborateRemote** (r ≈ –0.3)

### Wzorzec
**CompanySize** ujemnie skorelowany z **wieloma Influence***. Korelacje są **stosunkowo słabe** (|r| < 0.4) – typowe dla danych ankietowych.

</div>

</div>

---

# Wstępne ustalenia o zbiorze

<div class="columns">

<div>

## Kim są respondenci?
- **Web developerzy** dominują (~50%)
- **Pełnoetatowi** zatrudnieni (~70%)
- **Mężczyźni** (~62%) z USA, Indii, UK, Niemiec
- **Bachelor's degree** (~45%) lub wyżej
- **Samoucy** w 50%+ przypadków

</div>

<div>

## Co cenią?
- Wysoka satysfakcja zawodowa (mediana 7–8/10)
- Bardzo wysoka satysfakcja ze Stack Overflow (9/10)
- W rekrutacji najwyżej cenią: **Communication**, **GettingThingsDone**, **Algorithms**
- Najmniej: **StackOverflow reputation**, **Open Source contributions**

</div>

</div>

---

# Jakość danych – ocena ogólna

<div class="columns">

<div>

## Mocne strony
- **Spójne kodowanie braków** (jednolite NA)
- **Brak konieczności ujednolicania formatów** (litery, daty, jednostki)
- **Odpowiedzi swobodne zostały zunifikowane** przez organizatorów przed publikacją
- **Niewiele wartości oddalonych** – formularz wymuszał format
- **Filtracja** przez organizatorów (51 392 / 64 000 = 80,3% opublikowanych)

</div>

<div>

## Wyzwania
- **45,3%** wszystkich komórek = NA – efekt warunkowych pytań, nie błąd jakości
- **Salary** i **ExpectedSalary** w **różnych walutach** – wymagają ujednolicenia
- **Stronnicza demografia** (mężczyźni, USA)
- Mała liczba prób w niektórych podgrupach (np. ExpectedSalary dla AUD: n=31)

</div>

</div>

---

# Podsumowanie i repozytorium

<div class="columns">

<div>

## Co osiągnęliśmy?
- **Poznanie** zbioru danych
- **Identyfikacja kluczowych grup** atrybutów: Influence, Equipment, StackOverflow – kandydaci do redukcji wymiarów
- **Ujednolicenie atrybutów numerycznych** (Salary/ExpectedSalary → USD)
- **Ocena jakości** – dane wysokiej jakości

<!-- Nie mieści się na slajdzie -->
<!-- **Czy dane są wystarczające?** Tak – dla planowanej eksploracji w kolejnych etapach (klasyfikacja roli developera, prognoza zarobków, analiza skupień postaw). -->

</div>

<div>

## Repozytorium

```
data-mining-project/
├── data/
├── notebooks/
├── scripts/
├── makefile
├── pyproject.toml
└── uv.lock
```

**Stack**: Python · Jupyter · uv · pandas · matplotlib · seaborn

`github.com/JanBancerewicz/data-mining-project`

</div>

</div>

---

<!-- _class: lead -->

# Dziękujemy

## Pytania?
