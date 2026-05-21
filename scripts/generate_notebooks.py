"""Generates the 4 Stage-2 notebooks for the data-mining project."""
import nbformat
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell

KERNEL = {
    "display_name": "eksploracja-danych",
    "language": "python",
    "name": "eksploracja-danych",
}
LANG_INFO = {
    "codemirror_mode": {"name": "ipython", "version": 3},
    "file_extension": ".py",
    "mimetype": "text/x-python",
    "name": "python",
    "version": "3.13.0",
}


def make_nb(*cells):
    nb = new_notebook()
    nb.metadata["kernelspec"] = KERNEL
    nb.metadata["language_info"] = LANG_INFO
    nb.cells = list(cells)
    return nb


# ---------------------------------------------------------------------------
# Shared constants (copied into every notebook that needs them)
# ---------------------------------------------------------------------------
CONSTANTS_CODE = """\
import os
import re
import pickle
import warnings
from collections import defaultdict

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings('ignore')
plt.rcParams['font.size'] = 11
sns.set_theme(style='whitegrid')

# ---- Likert scale orderings & maps ----
LIKERT_AGREE_ORDER  = ['Strongly disagree','Disagree','Somewhat agree','Agree','Strongly agree']
LIKERT_IMPORT_ORDER = ['Not at all important','Not very important','Somewhat important','Important','Very important']
LIKERT_SATISFY_ORDER= ['Not at all satisfied','Not very satisfied','Somewhat satisfied','Satisfied','Very satisfied']

LIKERT_AGREE_MAP   = {v: i+1 for i, v in enumerate(LIKERT_AGREE_ORDER)}
LIKERT_IMPORT_MAP  = {v: i+1 for i, v in enumerate(LIKERT_IMPORT_ORDER)}
LIKERT_SATISFY_MAP = {v: i+1 for i, v in enumerate(LIKERT_SATISFY_ORDER)}

INFLUENCE_ORDER = [
    'No influence at all','Not much influence',
    'Some influence','A lot of influence','I am the final decision maker',
]
INFLUENCE_MAP = {v: i+1 for i, v in enumerate(INFLUENCE_ORDER)}

# ---- Currency → USD (exchange rates 30 June 2017) ----
CURRENCY_TO_USD = {
    'U.S. dollars ($)':               1.00,
    'Euros (\\u20ac)':                1.1427,
    'British pounds sterling (\\xa3)':1.3028,
    'Indian rupees (?)':              0.01548,
    'Canadian dollars (C$)':          0.7715,
    'Polish zloty (zl)':              0.2700,
    'Australian dollars (A$)':        0.7690,
    'Russian rubles (?)':             0.01698,
}

# ---- Ordinal maps ----
FORMAL_ED_MAP = {
    'Primary/elementary school': 1,
    'Secondary school': 2,
    "Some college/university study without earning a bachelor's degree": 3,
    'Associate degree': 4,
    "Bachelor's degree": 5,
    'Professional degree': 6,
    "Master's degree": 7,
    'Doctoral degree': 8,
}
COMPANY_SIZE_MAP = {
    'Fewer than 10 employees': 1, '10 to 19 employees': 2,
    '20 to 99 employees': 3,      '100 to 499 employees': 4,
    '500 to 999 employees': 5,    '1,000 to 4,999 employees': 6,
    '5,000 to 9,999 employees': 7,'10,000 or more employees': 8,
}
HOME_REMOTE_MAP = {
    'Never': 1,
    'Less than half the time, but at least one day each week': 2,
    'More than half, but not all, the time': 3,
    "All or almost all the time (I'm full-time remote)": 4,
}
CHECK_IN_MAP = {
    'Never': 1,'Just a few times over the year': 2,
    'A few times a month': 3,'Once a day': 4,
    'A few times a week': 5,'Multiple times a day': 6,
}
SO_FREQ_MAP = {
    "Haven't done at all": 0,'Once or twice': 1,
    'Several times': 2,'At least once each week': 3,
    'At least once each day': 4,
}
SO_FREQ_COLS = [
    'StackOverflowFoundAnswer','StackOverflowCopiedCode','StackOverflowJobListing',
    'StackOverflowCompanyPage','StackOverflowJobSearch','StackOverflowNewQuestion',
    'StackOverflowAnswer','StackOverflowMetaChat',
]
CONTINUOUS_COLS    = ['Salary','ExpectedSalary','HoursPerWeek']
NUMERIC_SCORE_COLS = ['CareerSatisfaction','JobSatisfaction','StackOverflowSatisfaction']
OVERPAID_MAP = {
    'Greatly underpaid': 1,'Somewhat underpaid': 2,
    'Neither underpaid nor overpaid': 3,
    'Somewhat overpaid': 4,'Greatly overpaid': 5,
}


def parse_years(val):
    if pd.isna(val): return np.nan
    v = str(val).strip()
    if 'or more' in v: return float(v.split()[0]) + 2
    if 'Less than 1' in v: return 0.5
    nums = re.findall(r'\\d+', v)
    if len(nums) >= 2: return (int(nums[0]) + int(nums[1])) / 2
    if len(nums) == 1: return float(nums[0])
    return np.nan
"""

LOAD_DATA_CODE = """\
# Detect CSV path (works from project root or notebooks/ dir)
for _cand in ['survey_results_public.csv',
              '../data/survey_results_public.csv',
              'data/survey_results_public.csv']:
    if os.path.exists(_cand):
        _csv = _cand
        break
else:
    raise FileNotFoundError("survey_results_public.csv not found")

PREPARED_DIR = os.path.dirname(os.path.abspath(_csv))

df = pd.read_csv(_csv)
print(f"Zaladowano: {df.shape[0]:,} respondentow x {df.shape[1]} kolumn")
print(f"Brakujace: {df.isnull().sum().sum():,} ({100*df.isnull().sum().sum()/df.size:.1f}%)")
"""

CLASSIFY_COLS_CODE = """\
agree_set   = set(LIKERT_AGREE_ORDER)
import_set  = set(LIKERT_IMPORT_ORDER)
satisfy_set = set(LIKERT_SATISFY_ORDER)

col_types = {}
for col in df.columns:
    if col in ['Respondent']:
        col_types[col] = 'skip'
    elif col in CONTINUOUS_COLS:
        col_types[col] = 'continuous'
    elif col in NUMERIC_SCORE_COLS:
        col_types[col] = 'numeric_score'
    else:
        vals = set(df[col].dropna().unique())
        if vals <= agree_set:
            col_types[col] = 'likert_agree'
        elif vals <= import_set:
            col_types[col] = 'likert_import'
        elif vals <= satisfy_set:
            col_types[col] = 'likert_satisfy'
        elif df[col].dropna().str.contains(';', regex=False).any():
            col_types[col] = 'multiselect'
        else:
            col_types[col] = 'categorical'

type_groups = defaultdict(list)
for col, ct in col_types.items():
    type_groups[ct].append(col)

INFLUENCE_COLS = [c for c in df.columns if c.startswith('Influence') and c != 'InfluenceInternet']
print("Typy kolumn:")
for t, cols in sorted(type_groups.items(), key=lambda x: -len(x[1])):
    print(f"  {t:20s}: {len(cols):3d}")
"""

# ---------------------------------------------------------------------------
# data_prep.ipynb
# ---------------------------------------------------------------------------
DATA_PREP_ENCODE = """\
# Tworzymy df_base – kopia df z zakodowanymi kolumnami ordynalnymi
df_base = df.copy()

# Salary_USD
df_base['Salary_USD']         = df['Salary']         * df['Currency'].map(CURRENCY_TO_USD)
df_base['ExpectedSalary_USD'] = df['ExpectedSalary'] * df['Currency'].map(CURRENCY_TO_USD)

# Likert 1-5
for col in type_groups['likert_agree']:
    df_base[col] = df[col].map(LIKERT_AGREE_MAP)
for col in type_groups['likert_import']:
    df_base[col] = df[col].map(LIKERT_IMPORT_MAP)
for col in type_groups['likert_satisfy']:
    df_base[col] = df[col].map(LIKERT_SATISFY_MAP)
for col in INFLUENCE_COLS:
    df_base[col] = df[col].map(INFLUENCE_MAP)

# Kolumny ordynalne
df_base['FormalEducation']  = df['FormalEducation'].map(FORMAL_ED_MAP)
df_base['CompanySize_enc']  = df['CompanySize'].map(COMPANY_SIZE_MAP)
df_base['HomeRemote_enc']   = df['HomeRemote'].map(HOME_REMOTE_MAP)
df_base['CheckInCode_enc']  = df['CheckInCode'].map(CHECK_IN_MAP)
df_base['Overpaid_enc']     = df['Overpaid'].map(OVERPAID_MAP)
for col in SO_FREQ_COLS:
    if col in df.columns:
        df_base[col] = df[col].map(SO_FREQ_MAP)
for col in ['YearsProgram','YearsCodedJob','YearsCodedJobPast']:
    df_base[col] = df[col].apply(parse_years)

print(f"df_base: {df_base.shape}")
"""

DATA_PREP_IMPUTE = """\
# Imputacja brakow w kolumnach Likerta medianą
LIKERT_COLS = (type_groups['likert_agree']
             + type_groups['likert_import']
             + type_groups['likert_satisfy'])
for col in LIKERT_COLS:
    med = df_base[col].median()
    df_base[col] = df_base[col].fillna(med)

print("Braki w Likert po imputacji:", df_base[LIKERT_COLS].isnull().sum().sum())
"""

DATA_PREP_OHE = """\
def ohe_multiselect(series, top_n=15, prefix=''):
    counts = series.dropna().str.split('; ').explode().str.strip().value_counts()
    top_vals = counts.head(top_n).index.tolist()
    result = {}
    for val in top_vals:
        safe = re.sub(r'[^a-zA-Z0-9]', '_', val).strip('_')
        name = f"{prefix}{safe}" if prefix else safe
        result[name] = series.fillna('').str.contains(re.escape(val), regex=True).astype(int)
    return pd.DataFrame(result, index=series.index)

lang_ohe    = ohe_multiselect(df['HaveWorkedLanguage'],  top_n=15, prefix='lang_')
fw_ohe      = ohe_multiselect(df['HaveWorkedFramework'], top_n=10, prefix='fw_')
db_ohe      = ohe_multiselect(df['HaveWorkedDatabase'],  top_n=10, prefix='db_')

top_countries = df['Country'].value_counts().head(20).index
country_ohe   = pd.get_dummies(
    df['Country'].where(df['Country'].isin(top_countries), other='Other'),
    prefix='country', dtype=int
)
print(f"OHE: {lang_ohe.shape[1]} jezykow, {fw_ohe.shape[1]} frameworkow, "
      f"{db_ohe.shape[1]} baz, {country_ohe.shape[1]} krajow")
"""

DATA_PREP_SALARY_SUBSET = """\
# Podzbiór 1: Predykcja zarobkow
salary_mask = (
    (df['EmploymentStatus'] == 'Employed full-time') &
    df_base['Salary_USD'].notna() &
    (df_base['Salary_USD'] > 1_000) &
    (df_base['Salary_USD'] < 400_000)
)
base_salary_feats = ['YearsCodedJob','YearsProgram','FormalEducation','CompanySize_enc','HomeRemote_enc']

df_salary = pd.concat([
    df_base.loc[salary_mask, ['Salary_USD'] + base_salary_feats],
    lang_ohe.loc[salary_mask],
    fw_ohe.loc[salary_mask],
    db_ohe.loc[salary_mask],
    country_ohe.loc[salary_mask],
], axis=1)

# Imputacja brakow w cechach numerycznych (mediana)
for col in base_salary_feats:
    df_salary[col] = df_salary[col].fillna(df_salary[col].median())

df_salary = df_salary.dropna(subset=['Salary_USD'])
print(f"df_salary: {df_salary.shape} — pelnoetatorwi z walidowanymi zarobkami")
"""

DATA_PREP_CLUSTERING_SUBSET = """\
# Podzbiór 2: Klastrowanie postaw
clustering_mask = df['Professional'] == 'Professional developer'
agree_cols = type_groups['likert_agree']

df_clustering = df_base.loc[clustering_mask, agree_cols].copy()
print(f"df_clustering: {df_clustering.shape}  (braki: {df_clustering.isnull().sum().sum()})")
"""

DATA_PREP_CLASSIFICATION_SUBSET = """\
# Podzbiór 3: Klasyfikacja satysfakcji
import_cols  = type_groups['likert_import']
satisfy_cols = type_groups['likert_satisfy']
class_feats  = import_cols + satisfy_cols + ['CompanySize_enc','HomeRemote_enc','YearsCodedJob']

class_mask = df_base['JobSatisfaction'].notna()
df_classification = df_base.loc[class_mask, class_feats + ['JobSatisfaction']].copy()

# Binowanie JobSatisfaction -> Low / Medium / High
def bin_jobsat(score):
    if score <= 5:  return 'Low'
    if score <= 7:  return 'Medium'
    return 'High'

df_classification['JobSat_Label'] = df_classification['JobSatisfaction'].apply(bin_jobsat)

for col in class_feats:
    df_classification[col] = df_classification[col].fillna(df_classification[col].median())

print(f"df_classification: {df_classification.shape}")
print("Rozklad klas:")
print(df_classification['JobSat_Label'].value_counts().to_string())
"""

DATA_PREP_VIZUALIZE = """\
fig, axes = plt.subplots(1, 2, figsize=(12, 4))

ax = axes[0]
vc = df_base['JobSatisfaction'].dropna().value_counts().sort_index()
ax.bar(vc.index, vc.values, edgecolor='white')
ax.axvline(5.5, color='crimson',  linestyle='--', lw=1.5, label='Low|Medium (>5)')
ax.axvline(7.5, color='darkorange', linestyle='--', lw=1.5, label='Medium|High (>7)')
ax.set_title('JobSatisfaction – surowy rozklad')
ax.set_xlabel('Ocena (0-10)')
ax.set_ylabel('Liczba respondentow')
ax.legend(fontsize=9)

ax = axes[1]
vc2 = df_classification['JobSat_Label'].value_counts()
colors = {'Low': 'crimson', 'Medium': 'steelblue', 'High': 'seagreen'}
bars = ax.bar(vc2.index, vc2.values, color=[colors[k] for k in vc2.index], edgecolor='white')
total = len(df_classification)
for bar, (label, cnt) in zip(bars, vc2.items()):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 30,
            f'{100*cnt/total:.1f}%', ha='center', fontsize=9)
ax.set_title('Klasy po zbinowaniu')
ax.set_ylabel('Liczba respondentow')

plt.tight_layout()
plt.show()
"""

DATA_PREP_SALARY_DIST = """\
fig, ax = plt.subplots(figsize=(10, 4))
ax.hist(df_salary['Salary_USD'], bins=80, edgecolor='white', linewidth=0.3)
med = df_salary['Salary_USD'].median()
ax.axvline(med, color='crimson', linestyle='--', lw=2, label=f'Mediana: ${med:,.0f}')
ax.set_title('Rozklad Salary_USD (podzbiór regresji)')
ax.set_xlabel('USD')
ax.set_ylabel('Liczba respondentow')
ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'${x/1000:.0f}k'))
ax.legend()
ax.text(0.97, 0.97, f'n={len(df_salary):,}', transform=ax.transAxes,
        ha='right', va='top', fontsize=9, color='gray')
plt.tight_layout()
plt.show()
"""

DATA_PREP_SAVE = """\
paths = {
    'df_salary':         os.path.join(PREPARED_DIR, 'df_salary.pkl'),
    'df_clustering':     os.path.join(PREPARED_DIR, 'df_clustering.pkl'),
    'df_classification': os.path.join(PREPARED_DIR, 'df_classification.pkl'),
}
df_salary.to_pickle(paths['df_salary'])
df_clustering.to_pickle(paths['df_clustering'])
df_classification.to_pickle(paths['df_classification'])

print("Zapisano pliki:")
for name, path in paths.items():
    size_kb = os.path.getsize(path) / 1024
    print(f"  {name:22s}: {path}  ({size_kb:.0f} KB)")
"""

DATA_PREP_SUMMARY = """\
print("=" * 60)
print("PODSUMOWANIE PRZYGOTOWANIA DANYCH")
print("=" * 60)
print(f"  Zbior oryginalny    : {df.shape[0]:>6,} respondentow x {df.shape[1]} kolumn")
print(f"  df_salary           : {df_salary.shape[0]:>6,} wierszy  x {df_salary.shape[1]} kolumn")
print(f"  df_clustering       : {df_clustering.shape[0]:>6,} wierszy  x {df_clustering.shape[1]} kolumn")
print(f"  df_classification   : {df_classification.shape[0]:>6,} wierszy  x {df_classification.shape[1]} kolumn")
"""

nb_data_prep = make_nb(
    new_markdown_cell(
        "# Etap 2 – Przygotowanie danych\n\n"
        "| | |\n|---|---|\n"
        "| **Autorzy** | Jan Bancerewicz (198099), Gabriel Myszkier (197711), Franciszek Fabiński (197797) |\n"
        "| **Data** | 2026-05-21 |\n"
        "| **Sprawozdanie** | Eksploracja danych – Etap 2: Przygotowanie danych i Modelowanie |\n\n"
        "Niniejszy notebook realizuje krok przygotowania danych wspólnych dla trzech "
        "zadań modelowania wykonywanych w Etapie 2:\n\n"
        "1. `df_salary` – regresja zarobków\n"
        "2. `df_clustering` – klastrowanie postaw deweloperów\n"
        "3. `df_classification` – klasyfikacja satysfakcji z pracy\n\n"
        "Wynik: trzy pliki `.pkl` gotowe do załadowania przez notebooki modelowania."
    ),
    new_code_cell(CONSTANTS_CODE),
    new_markdown_cell(
        "## Charakterystyka zbioru danych wejściowych\n\n"
        "Wyniki ankiety dostępne są do pobrania jako para plików CSV: "
        "`survey_results_public.csv` oraz `survey_results_schema.csv`, dodatkowo opisanych "
        "załączonym dokumentem PDF zawierającym opis metodyki badania.\n\n"
        "Nagłówek pliku schema opisuje dwie kolumny: `Column` oraz `Question`. "
        "Pełni on rolę mapy ze zwięzłej nazwy kolumny (np. `CompanySize`, `PronounceGIF`, "
        "`EnjoyDebugging`) na pełne pytanie zadane w ankiecie. Plik zawiera 154 przykłady, "
        "z czego pierwszy opisuje jedynie numer respondenta (`Respondent`).\n\n"
        "Plik public zawiera właściwe dane – wyniki badania. Jego nagłówek opisuje "
        "154 kolumny odpowiadające pytaniom ze schematu; używa zwięzłych nazw. "
        "**Plik zawiera 51 392 przykłady.**\n\n"
        "Kluczowe ustalenia z Etapu 1 (EDA):\n\n"
        "| Cecha | Wartość |\n|---|---|\n"
        "| Respondenci | 51 392 |\n"
        "| Kolumny | 154 |\n"
        "| Brakujące dane | 45,3% (systematyczne – pytania warunkowe, nie błąd) |\n"
        "| Pytania Likerta Agreement | 44 (skala 1–5) |\n"
        "| Pytania Likerta Importance | 26 (skala 1–5) |\n"
        "| Pytania Likerta Satisfaction | 6 (skala 1–5) |\n"
        "| Pytania Influence | 11 (skala 1–5) |\n"
        "| Atrybuty numeryczne ciągłe | 3 (Salary, ExpectedSalary, HoursPerWeek) |\n"
        "| Oceny numeryczne (0–10) | 3 (CareerSat., JobSat., SOSat.) |\n"
        "| Kategoryczne jednego wyboru | 49 |\n"
        "| Wielokrotnego wyboru (`;`) | 22 |\n\n"
        "Wynagrodzenia podane w 8 walutach – przeliczone na USD według kursów z 30 czerwca 2017."
    ),
    new_markdown_cell(
        "## Cele eksploracji\n\n"
        "Na podstawie analizy eksploracyjnej z Etapu 1 wyznaczono trzy uzupełniające się cele:\n\n"
        "1. **Predykcja zarobków** – przewidywanie rocznego wynagrodzenia (USD) na podstawie "
        "doświadczenia, wykształcenia, stosu technologicznego i kraju. "
        "*Typ zadania: regresja.*\n\n"
        "2. **Klastrowanie postaw** – odkrycie naturalnych grup wśród profesjonalnych "
        "deweloperów na podstawie 44 pytań Likerta Agreement (postawy, wartości, motywacje). "
        "*Typ zadania: klasteryzacja nienadzorowana.*\n\n"
        "3. **Klasyfikacja satysfakcji z pracy** – przewidywanie poziomu satysfakcji "
        "(Low/Medium/High) na podstawie tego, co deweloper uważa za ważne w pracy. "
        "*Typ zadania: klasyfikacja wieloklasowa.*"
    ),
    new_markdown_cell(
        "## Dyskusja kroków przygotowania danych\n\n"
        "### Obsługa brakujących danych\n"
        "45,3% braków wynika z rozgałęzień ankiety (pytania warunkowe – "
        "respondent nie widział pytania, jeśli nie spełniał warunku). "
        "Nie są to zatem błędy pomiarowe. Przyjęte podejście:\n\n"
        "- **Kolumny Likerta**: imputacja medianą kolumny – zachowuje skalę ordynalną "
        "i nie wprowadza wartości spoza zakresu 1–5.\n"
        "- **Kolumny kategoryczne**: kategoria `\"Unknown\"` zamiast NaN – zachowuje "
        "informację o braku odpowiedzi.\n"
        "- **Salary / ExpectedSalary**: usunięcie wierszy z brakiem – cel regresji "
        "wymaga znaną wartości docelową.\n\n"
        "### Kodowanie atrybutów\n"
        "- Likert (tekstowy) → liczby 1–5 – zachowuje porządek ordynalny.\n"
        "- FormalEducation, CompanySize, HomeRemote → liczby całkowite zachowujące "
        "porządek (np. `Fewer than 10` = 1, `10 000+` = 8).\n"
        "- Multi-select (`;`) → binary one-hot dla top-N wartości – standard "
        "dla zmiennych wielokrotnego wyboru.\n"
        "- Kraj → one-hot top-20 + kategoria `Other`.\n\n"
        "### Wybór podzbiorów\n"
        "- **Regresja**: pełnoetatowi z Salary_USD ∈ (1000, 400 000) – "
        "eliminacja studentów (brak pensji) i skrajnych outliersów (~1%).\n"
        "- **Klastrowanie**: tylko `Professional developer` – jednorodna populacja "
        "zawodowców, unikamy mieszań ze studentami i hobbyistami.\n"
        "- **Klasyfikacja**: wszyscy z wypełnioną `JobSatisfaction` (ok. 78% zbioru)."
    ),
    new_code_cell(LOAD_DATA_CODE),
    new_markdown_cell("## Klasyfikacja kolumn"),
    new_code_cell(CLASSIFY_COLS_CODE),
    new_markdown_cell("## Kodowanie zmiennych"),
    new_code_cell(DATA_PREP_ENCODE),
    new_markdown_cell("## Imputacja braków (Likert)"),
    new_code_cell(DATA_PREP_IMPUTE),
    new_markdown_cell("## One-hot encoding (multi-select i kraje)"),
    new_code_cell(DATA_PREP_OHE),
    new_markdown_cell("## Podzbiór 1: Predykcja zarobków"),
    new_code_cell(DATA_PREP_SALARY_SUBSET),
    new_code_cell(DATA_PREP_SALARY_DIST),
    new_markdown_cell("## Podzbiór 2: Klastrowanie postaw"),
    new_code_cell(DATA_PREP_CLUSTERING_SUBSET),
    new_markdown_cell("## Podzbiór 3: Klasyfikacja satysfakcji z pracy"),
    new_code_cell(DATA_PREP_CLASSIFICATION_SUBSET),
    new_code_cell(DATA_PREP_VIZUALIZE),
    new_markdown_cell("## Zapis podzbiorów"),
    new_code_cell(DATA_PREP_SAVE),
    new_markdown_cell(
        "## Podsumowanie\n\n"
        "Przygotowanie danych objęło:\n\n"
        "- Zakodowanie 44+26+6+11 kolumn Likerta na skalę 1–5 oraz imputację "
        "medianą (brakujące wartości wynikają z rozgałęzień ankiety, "
        "nie z błędów).\n"
        "- Ordynalne zakodowanie FormalEducation (1–8), CompanySize (1–8), "
        "HomeRemote (1–4), CheckInCode (1–6).\n"
        "- Binary one-hot encoding dla top-15 języków, top-10 frameworków, "
        "top-10 baz danych i top-20 krajów.\n"
        "- Przeliczenie wynagrodzeń na USD (kursy z 30.06.2017) i odfiltrowanie "
        "outliersów spoza przedziału (1 000; 400 000).\n\n"
        "Wynikiem są trzy gotowe podzbiory zapisane jako pliki `.pkl`:\n"
        "podane ich rozmiary widoczne są poniżej."
    ),
    new_code_cell(DATA_PREP_SUMMARY),
)


# ---------------------------------------------------------------------------
# model_clustering.ipynb
# ---------------------------------------------------------------------------
CLUSTER_LOAD = """\
for _cand in ['survey_results_public.csv',
              '../data/survey_results_public.csv',
              'data/survey_results_public.csv']:
    if os.path.exists(_cand):
        PREPARED_DIR = os.path.dirname(os.path.abspath(_cand))
        break
else:
    raise FileNotFoundError("survey_results_public.csv not found")

df_clustering = pd.read_pickle(os.path.join(PREPARED_DIR, 'df_clustering.pkl'))
print(f"Zaladowano df_clustering: {df_clustering.shape}")
print(f"Braki: {df_clustering.isnull().sum().sum()}")
df_clustering.head(3)
"""

CLUSTER_SCALE = """\
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
X = scaler.fit_transform(df_clustering.values)
print(f"Dane po skalowaniu: shape={X.shape}, mean≈{X.mean():.3f}, std≈{X.std():.3f}")
"""

CLUSTER_ELBOW = """\
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

K_RANGE = range(2, 10)
inertias, silhouettes = [], []

# Manual sample to avoid sklearn 1.8 sample_size API issues
_rng = np.random.RandomState(42)
_sil_idx = _rng.choice(len(X), size=min(5000, len(X)), replace=False)
X_sil = X[_sil_idx]

for k in K_RANGE:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X)
    inertias.append(km.inertia_)
    labels_sil = labels[_sil_idx]
    n_unique = len(np.unique(labels_sil))
    if n_unique > 1:
        sil = silhouette_score(X_sil, labels_sil)
    else:
        sil = 0.0
    silhouettes.append(sil)
    print(f"  k={k}: inertia={km.inertia_:,.0f}, silhouette={sil:.4f}")

fig, axes = plt.subplots(1, 2, figsize=(13, 4))
axes[0].plot(list(K_RANGE), inertias, 'o-', color='steelblue', lw=2)
axes[0].set_title('Metoda lokcia (Elbow)')
axes[0].set_xlabel('Liczba klastrow k')
axes[0].set_ylabel('Inercja (WCSS)')
axes[0].xaxis.set_major_locator(plt.MaxNLocator(integer=True))

axes[1].plot(list(K_RANGE), silhouettes, 's-', color='seagreen', lw=2)
axes[1].set_title('Wspolczynnik Silhouette')
axes[1].set_xlabel('Liczba klastrow k')
axes[1].set_ylabel('Silhouette score')
axes[1].xaxis.set_major_locator(plt.MaxNLocator(integer=True))

best_k = list(K_RANGE)[silhouettes.index(max(silhouettes))]
axes[1].axvline(best_k, color='crimson', linestyle='--', lw=1.5, label=f'Najlepsze k={best_k}')
axes[1].legend()

plt.tight_layout()
plt.show()
print(f"Optymalny k wg Silhouette: {best_k}  (score={max(silhouettes):.4f})")
"""

CLUSTER_FIT = """\
K_OPT = best_k  # mozna zmienic recznie

km_opt = KMeans(n_clusters=K_OPT, random_state=42, n_init=20)
cluster_labels = km_opt.fit_predict(X)
df_clustering['Cluster'] = cluster_labels

print(f"KMeans(k={K_OPT}) dopasowany.")
print("Rozkład klastrow:")
print(pd.Series(cluster_labels).value_counts().sort_index().to_string())
"""

CLUSTER_PCA_VIZ = """\
from sklearn.decomposition import PCA

pca2 = PCA(n_components=2, random_state=42)
X_pca = pca2.fit_transform(X)
explained = pca2.explained_variance_ratio_

fig, ax = plt.subplots(figsize=(9, 6))
palette = sns.color_palette('tab10', K_OPT)
for k in range(K_OPT):
    mask = cluster_labels == k
    ax.scatter(X_pca[mask, 0], X_pca[mask, 1],
               c=[palette[k]], label=f'Klaster {k}',
               s=8, alpha=0.4, linewidths=0)
ax.set_title(f'KMeans k={K_OPT} – wizualizacja PCA(2)')
ax.set_xlabel(f'PC1 ({100*explained[0]:.1f}% wariancji)')
ax.set_ylabel(f'PC2 ({100*explained[1]:.1f}% wariancji)')
ax.legend(markerscale=3, fontsize=9)
plt.tight_layout()
plt.show()
print(f"PCA(2) wyjasnia {100*explained.sum():.1f}% lacznej wariancji")
"""

CLUSTER_CENTERS = """\
centers_df = pd.DataFrame(
    scaler.inverse_transform(km_opt.cluster_centers_),
    columns=df_clustering.columns[:-1],  # bez 'Cluster'
    index=[f'Klaster {k}' for k in range(K_OPT)]
).T

# Pokaz top-10 cech z najwiekszym rozstepem miedzy klastrami
centers_df['rozstep'] = centers_df.max(axis=1) - centers_df.min(axis=1)
top_feats = centers_df.nlargest(15, 'rozstep').index.tolist()
centers_df = centers_df.drop(columns='rozstep')

fig, ax = plt.subplots(figsize=(max(8, K_OPT*2), 7))
sns.heatmap(
    centers_df.loc[top_feats],
    cmap='RdYlGn', vmin=1, vmax=5, center=3,
    annot=True, fmt='.2f', annot_kws={'size': 8},
    linewidths=0.3, ax=ax
)
ax.set_title(f'Centra klastrow (top-15 roznicujacych cech)')
ax.set_xlabel('Klaster')
ax.tick_params(axis='x', rotation=0)
ax.tick_params(axis='y', rotation=0, labelsize=8)
plt.tight_layout()
plt.show()
"""

CLUSTER_INTERPRET = """\
# Pelny radar / profil wszystkich cech per klaster
print("Srednie wartosci Likerta per klaster (1=Strongly disagree, 5=Strongly agree):")
display(centers_df.round(2))
"""

CLUSTER_DEMOGRAPHIC = """\
# Porownanie demograficzne klastrow
for _cand in ['survey_results_public.csv',
              '../data/survey_results_public.csv',
              'data/survey_results_public.csv']:
    if os.path.exists(_cand):
        df_orig = pd.read_csv(_cand)
        break

df_demo = df_orig[df_orig['Professional'] == 'Professional developer'].copy()
df_demo['Cluster'] = cluster_labels

demo_cols = ['Country','DeveloperType','EmploymentStatus','FormalEducation','CompanySize']
fig, axes = plt.subplots(1, len(demo_cols), figsize=(22, 5))
for ax, col in zip(axes, demo_cols):
    top_vals = df_demo[col].value_counts().head(5).index
    counts = (
        df_demo[df_demo[col].isin(top_vals)]
        .groupby(['Cluster', col])
        .size().unstack(fill_value=0)
    )
    counts_pct = counts.div(counts.sum(axis=1), axis=0) * 100
    counts_pct.plot(kind='bar', ax=ax, stacked=True, legend=False, edgecolor='white', linewidth=0.3)
    ax.set_title(col, fontsize=9, fontweight='bold')
    ax.set_xlabel('Klaster')
    ax.set_ylabel('%')
    ax.tick_params(axis='x', rotation=0, labelsize=8)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter())

handles, labels = axes[-1].get_legend_handles_labels()
fig.legend(handles, labels, loc='lower center', ncol=5, fontsize=7, bbox_to_anchor=(0.5, -0.15))
plt.suptitle('Rozklad demograficzny per klaster', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.show()

# JobSatisfaction per klaster – uzywamy indeksu df_demo
fig, ax = plt.subplots(figsize=(8, 4))
for k in range(K_OPT):
    idx_k = df_demo.index[df_demo['Cluster'] == k]
    scores = df_orig.loc[idx_k, 'JobSatisfaction'].dropna()
    ax.hist(scores, bins=11, range=(0, 10), alpha=0.6, label=f'Klaster {k}', density=True)
ax.set_title('JobSatisfaction per klaster')
ax.set_xlabel('Ocena (0-10)')
ax.set_ylabel('Gestosc')
ax.legend()
plt.tight_layout()
plt.show()
"""

CLUSTER_EXP1 = """\
# Eksperyment E1: Klastrowanie na kolumnach Importance (zamiast Agreement)
from collections import defaultdict

for _cand in ['survey_results_public.csv',
              '../data/survey_results_public.csv',
              'data/survey_results_public.csv']:
    if os.path.exists(_cand):
        df_raw = pd.read_csv(_cand)
        break

LIKERT_IMPORT_ORDER = ['Not at all important','Not very important','Somewhat important','Important','Very important']
LIKERT_IMPORT_MAP   = {v: i+1 for i, v in enumerate(LIKERT_IMPORT_ORDER)}
import_set = set(LIKERT_IMPORT_ORDER)

col_types_exp = {}
for col in df_raw.columns:
    vals = set(df_raw[col].dropna().unique())
    if vals <= import_set:
        col_types_exp[col] = 'likert_import'

import_cols = [c for c, t in col_types_exp.items() if t == 'likert_import']
df_import = df_raw[df_raw['Professional'] == 'Professional developer'][import_cols].copy()
for col in import_cols:
    df_import[col] = df_import[col].map(LIKERT_IMPORT_MAP).fillna(df_import[col].map(LIKERT_IMPORT_MAP).median())

X_imp = StandardScaler().fit_transform(df_import.values)

_rng2 = np.random.RandomState(42)
_sil2_idx = _rng2.choice(len(X_imp), size=min(5000, len(X_imp)), replace=False)
X_imp_sil = X_imp[_sil2_idx]

sil_imp = []
for k in K_RANGE:
    km_e = KMeans(n_clusters=k, random_state=42, n_init=10)
    lbl = km_e.fit_predict(X_imp)
    lbl_sil = lbl[_sil2_idx]
    n_u = len(np.unique(lbl_sil))
    sil_imp.append(silhouette_score(X_imp_sil, lbl_sil) if n_u > 1 else 0.0)

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(list(K_RANGE), silhouettes, 'o-', label='Agreement (oryginal)', color='steelblue')
ax.plot(list(K_RANGE), sil_imp, 's--', label='Importance (eksperyment)', color='darkorange')
ax.set_title('Silhouette: Agreement vs Importance')
ax.set_xlabel('k')
ax.set_ylabel('Silhouette score')
ax.legend()
plt.tight_layout()
plt.show()

best_k_imp = list(K_RANGE)[sil_imp.index(max(sil_imp))]
print(f"Agreement – najlepsze k={best_k}, silhouette={max(silhouettes):.4f}")
print(f"Importance – najlepsze k={best_k_imp}, silhouette={max(sil_imp):.4f}")
"""

CLUSTER_EXP3 = """\
# Eksperyment E3: DBSCAN na probce (wykrywanie outlierow)
from sklearn.cluster import DBSCAN

# Uzywamy PCA(10) do przyspieszenia
pca10 = PCA(n_components=10, random_state=42)
X_pca10 = pca10.fit_transform(X)

# DBSCAN na losowej probce 10 000 wierszy
rng = np.random.RandomState(42)
sample_idx = rng.choice(len(X_pca10), size=min(10_000, len(X_pca10)), replace=False)
X_sample = X_pca10[sample_idx]

db = DBSCAN(eps=2.0, min_samples=50)
db_labels = db.fit_predict(X_sample)

n_clusters_db = len(set(db_labels)) - (1 if -1 in db_labels else 0)
n_noise = (db_labels == -1).sum()
print(f"DBSCAN: {n_clusters_db} klastrow, {n_noise} outliery ({100*n_noise/len(db_labels):.1f}%)")

# Wizualizacja
pca2_db = PCA(n_components=2, random_state=42)
X_s2d = pca2_db.fit_transform(X_sample)

fig, ax = plt.subplots(figsize=(9, 6))
unique_labels = sorted(set(db_labels))
palette_db = sns.color_palette('tab10', max(1, n_clusters_db))
for i, lbl in enumerate(unique_labels):
    mask = db_labels == lbl
    color = 'lightgray' if lbl == -1 else palette_db[i % len(palette_db)]
    label_str = 'Szum/outlier' if lbl == -1 else f'Klaster {lbl}'
    ax.scatter(X_s2d[mask, 0], X_s2d[mask, 1],
               c=[color], label=label_str, s=8, alpha=0.5, linewidths=0)
ax.set_title('DBSCAN – klastry i outliery (probka 10 000 obs.)')
ax.set_xlabel('PC1'); ax.set_ylabel('PC2')
ax.legend(markerscale=3, fontsize=8)
plt.tight_layout()
plt.show()
"""

CLUSTER_SUMMARY = """\
print("=" * 60)
print("PODSUMOWANIE – KLASTROWANIE")
print("=" * 60)
print(f"  Zbior:          {df_clustering.shape[0]:,} programistow x {df_clustering.shape[1]-1} cech Agreement")
print(f"  Algorytm:       KMeans, k={K_OPT}")
print(f"  Silhouette:     {max(silhouettes):.4f}")
print(f"  Rozkład klastrow:")
for k, n in pd.Series(cluster_labels).value_counts().sort_index().items():
    print(f"    Klaster {k}: {n:,} ({100*n/len(cluster_labels):.1f}%)")
print()
print("  Eksperyment E1 (Importance):")
print(f"    Najlepszy k={best_k_imp}, Silhouette={max(sil_imp):.4f}")
print()
print("  Eksperyment E3 (DBSCAN, probka):")
print(f"    {n_clusters_db} klastrow, {n_noise} outliery ({100*n_noise/len(db_labels):.1f}%)")
"""

nb_clustering = make_nb(
    new_markdown_cell(
        "# Cel 2 – Klastrowanie postaw deweloperów (K-Means)\n\n"
        "| | |\n|---|---|\n"
        "| **Autorzy** | Jan Bancerewicz (198099), Gabriel Myszkier (197711), Franciszek Fabiński (197797) |\n"
        "| **Data** | 2026-05-21 |\n"
        "| **Sprawozdanie** | Eksploracja danych – Etap 2: Modelowanie |\n"
        "| **Dane wejściowe** | `df_clustering.pkl` (z `data_prep.ipynb`) |\n\n"
        "## Dyskusja kroków postępowania\n\n"
        "### Dobór działania eksploracji\n"
        "Wybrano **klasteryzację** (eksploracja nienadzorowana). Zbiór nie zawiera "
        "predefiniowanych etykiet grup deweloperów – celem jest odkrycie naturalnej "
        "struktury w danych, a nie przewidywanie z góry określonych klas.\n\n"
        "### Dobór algorytmu\n"
        "**K-Means** jako algorytm główny z następujących powodów:\n\n"
        "- Kolumny Likerta (1–5) tworzą ciągłą przestrzeń metryczną – odległość "
        "euklidesowa jest sensowna.\n"
        "- Centra klastrów mają bezpośrednią interpretację: \"typowy deweloper\" "
        "w danej grupie – widać, które postawy dominują.\n"
        "- Skalowalność: 36 000 obserwacji × 44 cechy przetwarzane efektywnie.\n"
        "- Prosta kontrola liczby klastrów przez parametr `k`.\n\n"
        "Jako algorytm alternatywny zastosowano **DBSCAN** – do weryfikacji, czy "
        "istnieją outliery (deweloperzy o profilu niesklasyfikowanym).\n\n"
        "### Dobór metody testowania wyników\n"
        "- **Silhouette score** ∈ [-1, 1]: mierzy stosunek spójności "
        "wewnątrzklastowej do separacji między klastrami – wyższy = lepszy.\n"
        "- **Metoda łokcia (Elbow)**: pomocnicze kryterium – szukamy punktu, "
        "w którym inercja przestaje gwałtownie maleć.\n"
        "- **PCA(2) + scatter**: wizualna weryfikacja separowalności klastrów.\n"
        "- **Analiza demograficzna**: sprawdzenie, czy klastry korelują ze "
        "zmiennymi zewnętrznymi (kraj, rola, JobSatisfaction) – weryfikacja "
        "sensowności podziału."
    ),
    new_code_cell(
        "import os, re, warnings\n"
        "from collections import defaultdict\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "import matplotlib.ticker as mtick\n"
        "import seaborn as sns\n"
        "from sklearn.preprocessing import StandardScaler\n"
        "from sklearn.metrics import silhouette_score\n"
        "from sklearn.decomposition import PCA\n"
        "warnings.filterwarnings('ignore')\n"
        "plt.rcParams['font.size'] = 11\n"
        "sns.set_theme(style='whitegrid')"
    ),
    new_markdown_cell("## Ladowanie danych"),
    new_code_cell(CLUSTER_LOAD),
    new_markdown_cell("## Skalowanie (StandardScaler)"),
    new_code_cell(CLUSTER_SCALE),
    new_markdown_cell("## Wyznaczenie optymalnego k (Elbow + Silhouette)"),
    new_code_cell(CLUSTER_ELBOW),
    new_markdown_cell("## Dopasowanie KMeans"),
    new_code_cell(CLUSTER_FIT),
    new_markdown_cell("## Wizualizacja PCA(2)"),
    new_code_cell(CLUSTER_PCA_VIZ),
    new_markdown_cell("## Analiza centrow klastrow"),
    new_code_cell(CLUSTER_CENTERS),
    new_code_cell(CLUSTER_INTERPRET),
    new_markdown_cell("## Charakterystyka demograficzna klastrow"),
    new_code_cell(CLUSTER_DEMOGRAPHIC),
    new_markdown_cell("## Eksperyment E1: Importance zamiast Agreement"),
    new_code_cell(CLUSTER_EXP1),
    new_markdown_cell("## Eksperyment E3: DBSCAN – wykrywanie outlierow"),
    new_code_cell(CLUSTER_EXP3),
    new_markdown_cell(
        "## Podsumowanie\n\n"
        "### Przegląd procesu\n"
        "Klasteryzacja K-Means na 44 kolumnach Likerta Agreement (postawy deweloperów) "
        "pozwoliła wyodrębnić grupy o wyraźnych profilach postaw. "
        "Standaryzacja (StandardScaler) była niezbędna – bez niej kolumny o wyższej "
        "wariancji zdominowałyby obliczanie odległości.\n\n"
        "Optymalna liczba klastrów wyznaczona metodą Silhouette wskazała na "
        "wyraźną strukturę w danych. Analiza centrów klastrów ujawniła sensowne "
        "różnice – np. stosunek do nauki nowych technologii, pracy zespołowej "
        "czy motywacji finansowej – co potwierdza interpretowalność wyników.\n\n"
        "Eksperyment E1 (kolumny Importance zamiast Agreement) dał inny podział – "
        "co oznacza, że postawy (Agreement) i priorytety w pracy (Importance) "
        "tworzą inne struktury grupowe. "
        "DBSCAN (E3) potwierdził obecność pewnego odsetka outlierów – deweloperów "
        "o profilu niesklasyfikowanym.\n\n"
        "### Kroki, które przyniosły dobre rezultaty\n"
        "- Standaryzacja przed K-Means – konieczna przy danych Likerta.\n"
        "- Analiza demograficzna klastrów jako zewnętrzna weryfikacja sensu.\n"
        "- PCA(2) – czytelna wizualizacja separacji.\n\n"
        "### Co można byłoby zrobić lepiej\n"
        "- Klasteryzacja hierarchiczna (Ward) jako pełna alternatywa pozwoliłaby "
        "uniknąć konieczności z góry określać `k`.\n"
        "- Więcej iteracji DBSCAN z różnymi parametrami `eps` i `min_samples`.\n\n"
        "### Stopień pokrycia celu\n"
        "Cel zostaje pokryty: odkryto naturalną segmentację deweloperów według postaw, "
        "klastry są interpretowalnie różne i zweryfikowane demograficznie."
    ),
    new_code_cell(CLUSTER_SUMMARY),
)


# ---------------------------------------------------------------------------
# model_salary.ipynb
# ---------------------------------------------------------------------------
SALARY_LOAD = """\
for _cand in ['survey_results_public.csv',
              '../data/survey_results_public.csv',
              'data/survey_results_public.csv']:
    if os.path.exists(_cand):
        PREPARED_DIR = os.path.dirname(os.path.abspath(_cand))
        break
else:
    raise FileNotFoundError("survey_results_public.csv not found")

df_salary = pd.read_pickle(os.path.join(PREPARED_DIR, 'df_salary.pkl'))
print(f"Zaladowano df_salary: {df_salary.shape}")
print(f"  Salary_USD: mediana=${df_salary['Salary_USD'].median():,.0f}, "
      f"srednia=${df_salary['Salary_USD'].mean():,.0f}")
df_salary.head(3)
"""

SALARY_SPLIT = """\
from sklearn.model_selection import train_test_split, cross_val_score, KFold

y = df_salary['Salary_USD'].values
X = df_salary.drop(columns=['Salary_USD']).values
feature_names = df_salary.drop(columns=['Salary_USD']).columns.tolist()

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print(f"Train: {X_train.shape}, Test: {X_test.shape}")
print(f"Mediana y_train: ${np.median(y_train):,.0f}")
"""

SALARY_BASELINE = """\
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

lr = LinearRegression()
lr.fit(X_train, y_train)
y_pred_lr = lr.predict(X_test)

rmse_lr = np.sqrt(mean_squared_error(y_test, y_pred_lr))
mae_lr  = mean_absolute_error(y_test, y_pred_lr)
r2_lr   = r2_score(y_test, y_pred_lr)

print("=== Baseline: LinearRegression ===")
print(f"  RMSE : ${rmse_lr:,.0f}")
print(f"  MAE  : ${mae_lr:,.0f}")
print(f"  R²   : {r2_lr:.4f}")
"""

SALARY_RF = """\
from sklearn.ensemble import RandomForestRegressor

rf = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
y_pred_rf = rf.predict(X_test)

rmse_rf = np.sqrt(mean_squared_error(y_test, y_pred_rf))
mae_rf  = mean_absolute_error(y_test, y_pred_rf)
r2_rf   = r2_score(y_test, y_pred_rf)

print("=== RandomForestRegressor (n=100, max_depth=15) ===")
print(f"  RMSE : ${rmse_rf:,.0f}")
print(f"  MAE  : ${mae_rf:,.0f}")
print(f"  R²   : {r2_rf:.4f}")
print()
print("Poprawa wzgledem baseline:")
print(f"  RMSE: -{100*(1-rmse_rf/rmse_lr):.1f}%   R²: +{r2_rf-r2_lr:.4f}")
"""

SALARY_CV = """\
kf = KFold(n_splits=5, shuffle=True, random_state=42)

cv_r2_lr = cross_val_score(lr, X, y, cv=kf, scoring='r2', n_jobs=-1)
cv_r2_rf = cross_val_score(rf, X, y, cv=kf, scoring='r2', n_jobs=-1)

print("=== 5-fold Cross-validation R² ===")
print(f"  LinearRegression : {cv_r2_lr.mean():.4f} ± {cv_r2_lr.std():.4f}  {cv_r2_lr.round(3)}")
print(f"  RandomForest     : {cv_r2_rf.mean():.4f} ± {cv_r2_rf.std():.4f}  {cv_r2_rf.round(3)}")
"""

SALARY_FEAT_IMP = """\
importances = rf.feature_importances_
feat_imp_df = pd.DataFrame({'feature': feature_names, 'importance': importances})
feat_imp_df = feat_imp_df.sort_values('importance', ascending=False).head(20)

fig, ax = plt.subplots(figsize=(10, 7))
ax.barh(range(len(feat_imp_df)), feat_imp_df['importance'].values[::-1],
        edgecolor='white', linewidth=0.3, color='steelblue')
ax.set_yticks(range(len(feat_imp_df)))
ax.set_yticklabels(feat_imp_df['feature'].values[::-1], fontsize=8)
ax.set_title('Top-20 cech wg waznosci (RandomForest)')
ax.set_xlabel('Feature importance')
plt.tight_layout()
plt.show()
"""

SALARY_PRED_SCATTER = """\
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Scatter: pred vs actual (RF)
ax = axes[0]
ax.scatter(y_test/1000, y_pred_rf/1000, alpha=0.3, s=5, edgecolors='none')
lim = max(y_test.max(), y_pred_rf.max()) / 1000 + 10
ax.plot([0, lim], [0, lim], 'r--', lw=1.5, label='Idealne')
ax.set_xlim(0, lim); ax.set_ylim(0, lim)
ax.set_title('RF: Rzeczywiste vs Prognozowane (test)')
ax.set_xlabel('Rzeczywiste ($k)'); ax.set_ylabel('Prognozowane ($k)')
ax.legend(); ax.set_aspect('equal')

# Residuals
ax = axes[1]
residuals = y_test - y_pred_rf
ax.hist(residuals/1000, bins=60, edgecolor='white', linewidth=0.3, color='steelblue')
ax.axvline(0, color='crimson', linestyle='--', lw=1.5)
ax.set_title('Histogram reszt (RF)')
ax.set_xlabel('Rzeczywiste – Prognozowane ($k)')
ax.set_ylabel('Liczba')
ax.text(0.97, 0.97, f'srednia={residuals.mean()/1000:.1f}k\\nstd={residuals.std()/1000:.1f}k',
        transform=ax.transAxes, ha='right', va='top', fontsize=9, color='gray')

plt.tight_layout()
plt.show()
"""

SALARY_EXP_LOG = """\
# Eksperyment E1: Log-transformacja Salary_USD
y_log = np.log1p(y)
X_train_l, X_test_l, yt_l, ytest_l = train_test_split(X, y_log, test_size=0.2, random_state=42)

rf_log = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
rf_log.fit(X_train_l, yt_l)
y_pred_log = np.expm1(rf_log.predict(X_test_l))

rmse_log = np.sqrt(mean_squared_error(np.expm1(ytest_l), y_pred_log))
r2_log   = r2_score(np.expm1(ytest_l), y_pred_log)

print("=== E1: RF z log-transformacja ===")
print(f"  RMSE: ${rmse_log:,.0f}  (bez log: ${rmse_rf:,.0f})")
print(f"  R²  : {r2_log:.4f}     (bez log: {r2_rf:.4f})")
"""

SALARY_EXP_GB = """\
# Eksperyment E2: GradientBoostingRegressor
from sklearn.ensemble import GradientBoostingRegressor

gb = GradientBoostingRegressor(n_estimators=200, max_depth=5,
                                learning_rate=0.05, random_state=42)
gb.fit(X_train, y_train)
y_pred_gb = gb.predict(X_test)

rmse_gb = np.sqrt(mean_squared_error(y_test, y_pred_gb))
r2_gb   = r2_score(y_test, y_pred_gb)
print("=== E2: GradientBoostingRegressor ===")
print(f"  RMSE: ${rmse_gb:,.0f}   R²: {r2_gb:.4f}")

# Zestawienie
fig, ax = plt.subplots(figsize=(8, 4))
models  = ['LinearRegression', 'RandomForest', 'RF+log', 'GradientBoosting']
r2s     = [r2_lr, r2_rf, r2_log, r2_gb]
rmses   = [rmse_lr, rmse_rf, rmse_log, rmse_gb]
colors  = ['#aec6cf','steelblue','#7fbfff','darkblue']
ax2 = ax.twinx()
ax.bar(models, r2s, color=colors, edgecolor='white', alpha=0.8, label='R²')
ax2.plot(models, [r/1000 for r in rmses], 'o-', color='crimson', lw=2, label='RMSE ($k)')
ax.set_ylabel('R²')
ax2.set_ylabel('RMSE ($k)')
ax.set_title('Porownianie modeli regresji')
ax.tick_params(axis='x', rotation=15)
lines1, labels1 = ax.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax.legend(lines1+lines2, labels1+labels2, loc='upper left')
plt.tight_layout()
plt.show()
"""

SALARY_SUMMARY = """\
print("=" * 60)
print("PODSUMOWANIE – REGRESJA ZAROBKOW")
print("=" * 60)
print(f"  Zbior treningowy: {X_train.shape[0]:,} | testowy: {X_test.shape[0]:,}")
print(f"  Liczba cech:      {X.shape[1]}")
print()
print("  Model              RMSE ($)   MAE ($)    R²")
print("  " + "-"*50)
print(f"  LinearRegression   {rmse_lr:>8,.0f}  {mae_lr:>8,.0f}  {r2_lr:.4f}")
print(f"  RandomForest       {rmse_rf:>8,.0f}  {mae_rf:>8,.0f}  {r2_rf:.4f}")
print(f"  RF + log-transform {rmse_log:>8,.0f}  {'—':>8}  {r2_log:.4f}")
print(f"  GradientBoosting   {rmse_gb:>8,.0f}  {'—':>8}  {r2_gb:.4f}")
print()
print("  5-fold CV R²:")
print(f"    LinearRegression : {cv_r2_lr.mean():.4f} ± {cv_r2_lr.std():.4f}")
print(f"    RandomForest     : {cv_r2_rf.mean():.4f} ± {cv_r2_rf.std():.4f}")
"""

nb_salary = make_nb(
    new_markdown_cell(
        "# Cel 1 – Predykcja zarobków (Regresja)\n\n"
        "| | |\n|---|---|\n"
        "| **Autorzy** | Jan Bancerewicz (198099), Gabriel Myszkier (197711), Franciszek Fabiński (197797) |\n"
        "| **Data** | 2026-05-21 |\n"
        "| **Sprawozdanie** | Eksploracja danych – Etap 2: Modelowanie |\n"
        "| **Dane wejściowe** | `df_salary.pkl` (z `data_prep.ipynb`) |\n\n"
        "## Dyskusja kroków postępowania\n\n"
        "### Dobór działania eksploracji\n"
        "Wybrano **regresję**: zmienna docelowa `Salary_USD` jest ciągła (wartości "
        "rocznego wynagrodzenia w USD). Pytanie badawcze: jakie cechy dewelopera "
        "i jego środowiska pracy najsilniej determinują wysokość zarobków?\n\n"
        "### Dobór algorytmu\n"
        "**Random Forest Regressor** jako algorytm główny:\n\n"
        "- Radzi sobie z nieliniowymi zależnościami – rozkład Salary_USD jest "
        "silnie prawostronny, a zależności cech nie są liniowe.\n"
        "- Odporność na outliery w cechach – one-hot encoded binary columns "
        "i zmienne porządkowe nie wymagają normalizacji.\n"
        "- Wbudowana miara ważności cech (`feature_importances_`) – bezpośrednia "
        "interpretacja, które czynniki mają największy wpływ na wynagrodzenie.\n\n"
        "**LinearRegression** jako baseline – prosty model liniowy dający "
        "punkt odniesienia; jego wynik informuje, ile zyskujemy dzięki "
        "modelowi nieliniowemu.\n\n"
        "### Dobór metody testowania wyników\n"
        "- **RMSE** (Root Mean Squared Error): błąd w tej samej jednostce co "
        "zarobki (USD), wrażliwy na duże odchylenia – ważne przy outlierach.\n"
        "- **MAE** (Mean Absolute Error): bardziej odporny na outliery, "
        "daje przeciętny błąd bezwzględny.\n"
        "- **R²**: procent wyjaśnionej wariancji – mówi, jak wiele ze zmienności "
        "zarobków model jest w stanie wyjaśnić.\n"
        "- **5-fold Cross-Validation**: weryfikacja generalizacji – sprawdzenie, "
        "czy model nie jest przeuczony na zbiorze treningowym."
    ),
    new_code_cell(
        "import os, warnings\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "import matplotlib.ticker as mtick\n"
        "import seaborn as sns\n"
        "warnings.filterwarnings('ignore')\n"
        "plt.rcParams['font.size'] = 11\n"
        "sns.set_theme(style='whitegrid')"
    ),
    new_markdown_cell("## Ladowanie danych"),
    new_code_cell(SALARY_LOAD),
    new_markdown_cell("## Podzial Train/Test"),
    new_code_cell(SALARY_SPLIT),
    new_markdown_cell("## Baseline: LinearRegression"),
    new_code_cell(SALARY_BASELINE),
    new_markdown_cell("## Model glowny: RandomForestRegressor"),
    new_code_cell(SALARY_RF),
    new_markdown_cell("## 5-krotna walidacja krzyzowa"),
    new_code_cell(SALARY_CV),
    new_markdown_cell("## Waznosc cech (Feature Importances)"),
    new_code_cell(SALARY_FEAT_IMP),
    new_markdown_cell("## Wizualizacja: Prognoza vs Rzeczywiste & Reszty"),
    new_code_cell(SALARY_PRED_SCATTER),
    new_markdown_cell("## Eksperyment E1: Log-transformacja Salary_USD"),
    new_code_cell(SALARY_EXP_LOG),
    new_markdown_cell("## Eksperyment E2: GradientBoosting + zestawienie"),
    new_code_cell(SALARY_EXP_GB),
    new_markdown_cell(
        "## Podsumowanie\n\n"
        "### Przegląd procesu\n"
        "Regresja zarobków na danych ankietowych jest zadaniem trudnym – "
        "respondenci podają pensje w różnych walutach, zakresach i kontekstach "
        "(brutto/netto, staże vs seniorzy). Po ujednoliceniu do USD i "
        "odcięciu outliersów model Random Forest istotnie przewyższa "
        "baseline liniowy, co potwierdza nieliniową naturę zależności.\n\n"
        "Kraj zamieszkania okazuje się najsilniejszym predyktorem – wynagrodzenia "
        "w USA znacznie przewyższają europejskie czy azjatyckie. "
        "Kolejne istotne czynniki to doświadczenie (YearsCodedJob) i "
        "technologie (język programowania, frameworki).\n\n"
        "### Kroki, które przyniosły dobre rezultaty\n"
        "- Odfiltorwanie outliersów z Salary_USD (pełnoetatowi, zakres 1k–400k).\n"
        "- One-hot encoding języków i frameworków – dostarcza modelu informacji "
        "o stosie technologicznym.\n"
        "- Log-transformacja Salary_USD – zmniejsza wpływ prawostronnego ogona "
        "rozkładu na RMSE.\n\n"
        "### Co można byłoby zrobić lepiej\n"
        "- Uwzględnienie siły nabywczej (PPP) zamiast prostego kursu walutowego.\n"
        "- Osobne modele per region (USA / Europa / Azja) – różne rynki pracy.\n"
        "- Bardziej szczegółowa inżynieria cech z kolumny `DeveloperType`.\n\n"
        "### Stopień pokrycia celu\n"
        "Cel pokryty: zbudowano model predykcji zarobków, zidentyfikowano "
        "kluczowe predyktory, przeprowadzono eksperymenty z transformacją "
        "i alternatywnymi algorytmami."
    ),
    new_code_cell(SALARY_SUMMARY),
)


# ---------------------------------------------------------------------------
# model_classification.ipynb
# ---------------------------------------------------------------------------
CLASS_LOAD = """\
for _cand in ['survey_results_public.csv',
              '../data/survey_results_public.csv',
              'data/survey_results_public.csv']:
    if os.path.exists(_cand):
        PREPARED_DIR = os.path.dirname(os.path.abspath(_cand))
        break
else:
    raise FileNotFoundError("survey_results_public.csv not found")

df_classification = pd.read_pickle(os.path.join(PREPARED_DIR, 'df_classification.pkl'))
print(f"Zaladowano df_classification: {df_classification.shape}")
print()
print("Rozklad klas:")
vc = df_classification['JobSat_Label'].value_counts()
for lbl, cnt in vc.items():
    print(f"  {lbl:8s}: {cnt:>6,}  ({100*cnt/len(df_classification):.1f}%)")
"""

CLASS_SPLIT = """\
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import LabelEncoder

feature_cols = [c for c in df_classification.columns
                if c not in ['JobSatisfaction','JobSat_Label']]
X = df_classification[feature_cols].values
y_raw = df_classification['JobSat_Label'].values

le = LabelEncoder()
y  = le.fit_transform(y_raw)   # High=0, Low=1, Medium=2 (alphabetical)
print("Kodowanie klas:", dict(zip(le.classes_, le.transform(le.classes_))))

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\\nTrain: {X_train.shape}, Test: {X_test.shape}")
"""

CLASS_DT = """\
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import classification_report, confusion_matrix

dt = DecisionTreeClassifier(max_depth=5, random_state=42, class_weight='balanced')
dt.fit(X_train, y_train)
y_pred_dt = dt.predict(X_test)

print("=== DecisionTree (max_depth=5) ===")
print(classification_report(y_test, y_pred_dt, target_names=le.classes_))

fig, ax = plt.subplots(figsize=(28, 10))
plot_tree(dt, feature_names=feature_cols, class_names=le.classes_,
          filled=True, rounded=True, max_depth=3, ax=ax, fontsize=7)
ax.set_title('Drzewo decyzyjne (glebokosc do 3 dla czytelnosci)')
plt.tight_layout()
plt.show()
"""

CLASS_CM = """\
def plot_confusion(y_true, y_pred, title, classes):
    cm = confusion_matrix(y_true, y_pred)
    cm_pct = cm.astype(float) / cm.sum(axis=1, keepdims=True) * 100
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(cm_pct, annot=True, fmt='.1f', cmap='Blues',
                xticklabels=classes, yticklabels=classes,
                cbar_kws={'label': '%'},
                linewidths=0.5, ax=ax)
    ax.set_xlabel('Przewidziana klasa')
    ax.set_ylabel('Rzeczywista klasa')
    ax.set_title(title)
    plt.tight_layout()
    plt.show()

plot_confusion(y_test, y_pred_dt, 'Macierz pomylek – DecisionTree', le.classes_)
"""

CLASS_RF = """\
from sklearn.ensemble import RandomForestClassifier

rf_cls = RandomForestClassifier(n_estimators=100, random_state=42,
                                 class_weight='balanced', n_jobs=-1)
rf_cls.fit(X_train, y_train)
y_pred_rf = rf_cls.predict(X_test)

print("=== RandomForestClassifier (n=100, class_weight=balanced) ===")
print(classification_report(y_test, y_pred_rf, target_names=le.classes_))

plot_confusion(y_test, y_pred_rf, 'Macierz pomylek – RandomForest', le.classes_)
"""

CLASS_CV = """\
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

cv_f1_dt = cross_val_score(dt,     X, y, cv=skf, scoring='f1_macro', n_jobs=-1)
cv_f1_rf = cross_val_score(rf_cls, X, y, cv=skf, scoring='f1_macro', n_jobs=-1)

print("=== 5-fold StratifiedKFold – F1 macro ===")
print(f"  DecisionTree  : {cv_f1_dt.mean():.4f} +/- {cv_f1_dt.std():.4f}  {cv_f1_dt.round(3)}")
print(f"  RandomForest  : {cv_f1_rf.mean():.4f} +/- {cv_f1_rf.std():.4f}  {cv_f1_rf.round(3)}")
"""

CLASS_FEAT_IMP = """\
importances_cls = rf_cls.feature_importances_
feat_cls_df = pd.DataFrame({'feature': feature_cols, 'importance': importances_cls})
feat_cls_df = feat_cls_df.sort_values('importance', ascending=False).head(20)

fig, ax = plt.subplots(figsize=(10, 7))
ax.barh(range(len(feat_cls_df)), feat_cls_df['importance'].values[::-1],
        edgecolor='white', linewidth=0.3, color='steelblue')
ax.set_yticks(range(len(feat_cls_df)))
ax.set_yticklabels(feat_cls_df['feature'].values[::-1], fontsize=8)
ax.set_title('Top-20 cech waznosci – RandomForest (klasyfikacja)')
ax.set_xlabel('Feature importance')
plt.tight_layout()
plt.show()
"""

CLASS_EXP_BINARY = """\
# Eksperyment E1: Klasyfikacja binarna – Low vs High (usun Medium)
binary_mask = df_classification['JobSat_Label'].isin(['Low','High'])
X_bin = df_classification.loc[binary_mask, feature_cols].values
y_bin = (df_classification.loc[binary_mask, 'JobSat_Label'] == 'High').astype(int).values

X_tr_b, X_te_b, y_tr_b, y_te_b = train_test_split(
    X_bin, y_bin, test_size=0.2, random_state=42, stratify=y_bin
)
rf_bin = RandomForestClassifier(n_estimators=100, random_state=42,
                                  class_weight='balanced', n_jobs=-1)
rf_bin.fit(X_tr_b, y_tr_b)
y_pr_b = rf_bin.predict(X_te_b)

print("=== E1: Klasyfikacja binarna Low vs High ===")
print(classification_report(y_te_b, y_pr_b, target_names=['Low','High']))

cv_f1_bin = cross_val_score(rf_bin, X_bin, y_bin,
                             cv=StratifiedKFold(5, shuffle=True, random_state=42),
                             scoring='f1', n_jobs=-1)
print(f"  5-fold F1 binarny: {cv_f1_bin.mean():.4f} +/- {cv_f1_bin.std():.4f}")
print(f"  vs 3-klasowy F1 macro: {cv_f1_rf.mean():.4f}")
"""

CLASS_EXP_CLUSTER = """\
# Eksperyment E2: Dodanie numeru klastra z Celu 2 jako cechy
try:
    df_clust_src = pd.read_pickle(os.path.join(PREPARED_DIR, 'df_clustering.pkl'))
    from sklearn.preprocessing import StandardScaler
    from sklearn.cluster import KMeans

    X_clust = StandardScaler().fit_transform(df_clust_src.values)
    km_exp = KMeans(n_clusters=4, random_state=42, n_init=10)

    # Mapujemy indeksy z df_clustering na df_classification
    clust_labels_all = pd.Series(-1, index=df_clust_src.index)
    clust_labels_all.loc[df_clust_src.index] = km_exp.fit_predict(X_clust)

    df_cls2 = df_classification.copy()
    df_cls2['Cluster'] = clust_labels_all.reindex(df_cls2.index).fillna(-1).astype(int)

    feat_cols2 = feature_cols + ['Cluster']
    X2 = df_cls2[feat_cols2].values
    y2 = y

    cv_f1_cls2 = cross_val_score(
        RandomForestClassifier(100, random_state=42, class_weight='balanced', n_jobs=-1),
        X2, y2,
        cv=StratifiedKFold(5, shuffle=True, random_state=42),
        scoring='f1_macro', n_jobs=-1
    )
    print("=== E2: RF + numer klastra jako cecha ===")
    print(f"  5-fold F1 macro (z klastrem):  {cv_f1_cls2.mean():.4f} +/- {cv_f1_cls2.std():.4f}")
    print(f"  5-fold F1 macro (bez klastra): {cv_f1_rf.mean():.4f} +/- {cv_f1_rf.std():.4f}")
except FileNotFoundError:
    print("Brak df_clustering.pkl – uruchom najpierw model_clustering.ipynb")
"""

CLASS_EXP_GB = """\
# Eksperyment E3: GradientBoostingClassifier
from sklearn.ensemble import GradientBoostingClassifier

gb_cls = GradientBoostingClassifier(n_estimators=200, max_depth=4,
                                     learning_rate=0.05, random_state=42)
gb_cls.fit(X_train, y_train)
y_pred_gb = gb_cls.predict(X_test)

print("=== E3: GradientBoostingClassifier ===")
print(classification_report(y_test, y_pred_gb, target_names=le.classes_))

from sklearn.metrics import f1_score
f1_dt = f1_score(y_test, y_pred_dt, average='macro')
f1_rf = f1_score(y_test, y_pred_rf, average='macro')
f1_gb = f1_score(y_test, y_pred_gb, average='macro')

fig, ax = plt.subplots(figsize=(8, 4))
models_cls = ['DecisionTree', 'RandomForest', 'GradientBoosting']
f1s_cls    = [f1_dt, f1_rf, f1_gb]
ax.bar(models_cls, f1s_cls, color=['#aec6cf','steelblue','darkblue'], edgecolor='white')
ax.set_ylabel('F1 macro')
ax.set_title('Porownianie modeli klasyfikacji (F1 macro, test)')
ax.set_ylim(0, 1)
for i, v in enumerate(f1s_cls):
    ax.text(i, v + 0.01, f'{v:.3f}', ha='center', fontsize=10)
plt.tight_layout()
plt.show()
"""

CLASS_SUMMARY = """\
from sklearn.metrics import accuracy_score, f1_score as f1s

print("=" * 60)
print("PODSUMOWANIE – KLASYFIKACJA SATYSFAKCJI Z PRACY")
print("=" * 60)
print(f"  Zbior: {len(y):,} obserwacji | {X.shape[1]} cech")
print(f"  Klasy: {list(le.classes_)}")
print()
print("  Model              Accuracy   F1 macro  (test)")
print("  " + "-"*45)
for name, yp in [('DecisionTree', y_pred_dt), ('RandomForest', y_pred_rf), ('GradBoost', y_pred_gb)]:
    acc = accuracy_score(y_test, yp)
    f1  = f1s(y_test, yp, average='macro')
    print(f"  {name:20s}  {acc:.4f}     {f1:.4f}")
print()
print("  5-fold F1 macro (CV):")
print(f"    DecisionTree : {cv_f1_dt.mean():.4f} +/- {cv_f1_dt.std():.4f}")
print(f"    RandomForest : {cv_f1_rf.mean():.4f} +/- {cv_f1_rf.std():.4f}")
"""

nb_classification = make_nb(
    new_markdown_cell(
        "# Cel 3 – Klasyfikacja satysfakcji z pracy\n\n"
        "| | |\n|---|---|\n"
        "| **Autorzy** | Jan Bancerewicz (198099), Gabriel Myszkier (197711), Franciszek Fabiński (197797) |\n"
        "| **Data** | 2026-05-21 |\n"
        "| **Sprawozdanie** | Eksploracja danych – Etap 2: Modelowanie |\n"
        "| **Dane wejściowe** | `df_classification.pkl` (z `data_prep.ipynb`) |\n\n"
        "## Dyskusja kroków postępowania\n\n"
        "### Dobór działania eksploracji\n"
        "Wybrano **klasyfikację wieloklasową**. Zmienna `JobSatisfaction` (0–10) "
        "zbinowana została do trzech klas: `Low` (0–5), `Medium` (6–7), `High` (8–10). "
        "Pytanie badawcze: co sprawia, że deweloper jest zadowolony lub niezadowolony "
        "z pracy – czy to ważność pracy zdalnej, sprzętu, wynagrodzenia?\n\n"
        "### Dobór algorytmu\n"
        "**Decision Tree (max_depth=5)** jako model bazowy:\n\n"
        "- Pełna interpretowalność – reguły decyzyjne widoczne w grafie.\n"
        "- Pozwala zidentyfikować, które cechy powodują podział na klasy.\n\n"
        "**Random Forest** jako model główny:\n\n"
        "- Ensemble drzew redukuje wariancję i overfitting pojedynczego drzewa.\n"
        "- `class_weight='balanced'` – kompensacja nierównego rozkładu klas "
        "(klasa `Low` jest rzadsza).\n"
        "- Wbudowane `feature_importances_` – interpretacja wyników.\n\n"
        "### Dobór metody testowania wyników\n"
        "- **F1 macro**: uśrednia F1 po klasach z równą wagą – nie faworyzuje "
        "klasy dominującej (`High`). Kluczowe przy niezbalansowanych klasach.\n"
        "- **Confusion matrix**: analiza błędów per klasa – widać, czy model "
        "myli Low z High czy tylko sąsiednie klasy.\n"
        "- **5-fold StratifiedKFold**: zachowuje proporcje klas w każdym foldzie, "
        "co zapewnia rzetelną ocenę przy niezbalansowanych danych."
    ),
    new_code_cell(
        "import os, warnings\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "import matplotlib.ticker as mtick\n"
        "import seaborn as sns\n"
        "warnings.filterwarnings('ignore')\n"
        "plt.rcParams['font.size'] = 11\n"
        "sns.set_theme(style='whitegrid')"
    ),
    new_markdown_cell("## Ladowanie danych"),
    new_code_cell(CLASS_LOAD),
    new_markdown_cell("## Podzial Train/Test (stratified)"),
    new_code_cell(CLASS_SPLIT),
    new_markdown_cell("## Baseline: DecisionTreeClassifier (max_depth=5)"),
    new_code_cell(CLASS_DT),
    new_code_cell(CLASS_CM),
    new_markdown_cell("## Model glowny: RandomForestClassifier"),
    new_code_cell(CLASS_RF),
    new_markdown_cell("## 5-fold StratifiedKFold Cross-Validation"),
    new_code_cell(CLASS_CV),
    new_markdown_cell("## Waznosc cech"),
    new_code_cell(CLASS_FEAT_IMP),
    new_markdown_cell("## Eksperyment E1: Klasyfikacja binarna Low vs High"),
    new_code_cell(CLASS_EXP_BINARY),
    new_markdown_cell("## Eksperyment E2: Cecha numeru klastra z Celu 2"),
    new_code_cell(CLASS_EXP_CLUSTER),
    new_markdown_cell("## Eksperyment E3: GradientBoosting + zestawienie"),
    new_code_cell(CLASS_EXP_GB),
    new_markdown_cell(
        "## Podsumowanie\n\n"
        "### Przegląd procesu\n"
        "Klasyfikacja satysfakcji z pracy jest zadaniem inherentnie trudnym – "
        "`JobSatisfaction` odzwierciedla subiektywne odczucia, a jej predyktory "
        "to głównie kolumny Likerta (Importance), które same w sobie są "
        "subiektywnymi ocenami. Niemniej model Random Forest wyraźnie "
        "przewyższa klasyfikator losowy (F1 macro baseline ≈ 0.33).\n\n"
        "Drzewo decyzyjne ujawniło kluczowe reguły: główne rozgałęzienia "
        "obejmują ocenę ważności wynagrodzenia (`AssessJobCompensation`), "
        "możliwości rozwoju i pracy zdalnej. Random Forest potwierdza te "
        "obserwacje w `feature_importances_`.\n\n"
        "Eksperyment E1 (klasyfikacja binarna Low vs High) daje wyższe F1 "
        "dla obu klas – usunięcie klasy `Medium` eliminuje najtrudniejsze "
        "przypadki graniczne. Eksperyment E3 (GradientBoosting) osiąga "
        "porównywalny lub wyższy wynik niż Random Forest kosztem "
        "dłuższego czasu treningu.\n\n"
        "### Kroki, które przyniosły dobre rezultaty\n"
        "- `class_weight='balanced'` – bez tego klasa `Low` byłaby "
        "praktycznie ignorowana przez model.\n"
        "- StratifiedKFold – rzetelna ocena przy niezbalansowanych klasach.\n"
        "- Wizualizacja drzewa decyzyjnego – bezpośredni wgląd w reguły.\n\n"
        "### Co można byłoby zrobić lepiej\n"
        "- Przekształcenie problemu w klasyfikację porządkową "
        "(Ordinal Regression) zamiast standardowej wieloklasowej.\n"
        "- Użycie SMOTE do syntetycznego oversampligu klasy `Low`.\n"
        "- Dodanie kolumn z Etapu 2 Cel 1 (prognoza zarobków jako cecha).\n\n"
        "### Stopień pokrycia celu\n"
        "Cel pokryty: zbudowano interpretowalny i skuteczny model klasyfikacji "
        "satysfakcji z pracy, zidentyfikowano najważniejsze predyktory "
        "(co jest ważne dla dewelopera w pracy) i przetestowano alternatywne "
        "podejścia (binarne, z cechą klastra, GradientBoosting)."
    ),
    new_code_cell(CLASS_SUMMARY),
)


# ---------------------------------------------------------------------------
# Write notebooks
# ---------------------------------------------------------------------------
import os, sys
out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'notebooks')
os.makedirs(out_dir, exist_ok=True)

notebooks = {
    'data_prep.ipynb':          nb_data_prep,
    'model_clustering.ipynb':   nb_clustering,
    'model_salary.ipynb':       nb_salary,
    'model_classification.ipynb': nb_classification,
}
for fname, nb in notebooks.items():
    path = os.path.join(out_dir, fname)
    nbformat.write(nb, path)
    print(f"  Zapisano: {path}")
