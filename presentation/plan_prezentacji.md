# Plan prezentacji — Eksploracja Danych, Etap 1

**Stack Overflow Developer Survey 2017**
Gabriel Myszkier · Jan Bancerewicz · Franciszek Fabiński

**Łączny czas: ~15 minut · 33 slajdy · ~25–30s/slajd**

---

## Struktura wysokopoziomowa

| # | Sekcja | Slajdy | Minuty |
|---|--------|--------|--------|
| 1 | Wprowadzenie i cel | 1–2 | 1:00 |
| 2 | Charakterystyka zbioru | 3–6 | 2:30 |
| 3 | Atrybuty numeryczne i waluty | 7–14 | 4:00 |
| 4 | Atrybuty Likerta | 15–17 | 1:30 |
| 5 | Kategoryczne i multi-select | 18–23 | 2:30 |
| 6 | Korelacje | 24–29 | 2:30 |
| 7 | Wnioski i jakość danych | 30–33 | 1:00 |

---

## Slajd 1 — Tytułowy

**Co jest na slajdzie:** Tytuł "Eksploracja Danych — Etap 1", podtytuł "Stack Overflow Developer Survey 2017", autorzy: Gabriel Myszkier, Jan Bancerewicz, Franciszek Fabiński, data 8 maja 2026. Tło: gradient granatowy.

**Co mówić (ok. 30s):**

> Dzień dobry. W ramach pierwszego etapu projektu z Eksploracji Danych analizowaliśmy wyniki ankiety Stack Overflow Developer Survey z 2017 roku. Dziś przedstawimy wyniki tej eksploracji — co znaleźliśmy w danych, jakie wzorce się ujawniły i jakie wnioski stąd wyciągnęliśmy dla kolejnych etapów projektu.

---

## Slajd 2 — Cel eksploracji

**Co jest na slajdzie:** Cztery cele eksploracji (charakterystyka społeczności, czynniki płacowe, wzorce w odpowiedziach, ocena jakości) plus krótkie kryteria sukcesu.

**Co mówić (ok. 35s):**

> Naszym celem była pełna inwentaryzacja zbioru. Konkretnie, chcieliśmy odpowiedzieć na cztery pytania: kim są respondenci i jak pracują, co wpływa na ich zarobki, czy ich postawy układają się w spójne grupy, oraz — co ważne dla kolejnych etapów — czy te dane są wystarczająco dobre dla planowanej klasyfikacji i klastrowania. Nie projektowaliśmy modeli — to etap czysto eksploracyjny, którego efektem są hipotezy i mapa terenu.

---

## Slajd 3 — Zbiór danych: Stack Overflow

**Co jest na slajdzie:** Dwie kolumny — opis Stack Overflow jako źródła oraz opis plików: `survey_results_public.csv`, `survey_results_schema.csv`, dokument metodyki PDF.

**Co mówić (ok. 30s):**

> Stack Overflow to największa społeczność programistów na świecie, a od 2011 roku co roku przeprowadza wśród swoich użytkowników ankietę. Analizowaliśmy edycję 2017 — siódmą z kolei. Dane przychodzą w dwóch plikach CSV: jednym z odpowiedziami i drugim ze schematem, czyli mapą zwięzłej nazwy kolumny — na przykład `CompanySize` — na pełną treść pytania zadanego respondentowi. Schemat zawiera 154 wpisy, czyli 153 rzeczywiste pytania plus identyfikator respondenta.

---

## Slajd 4 — Skala zbioru

**Co jest na slajdzie:** Trzy duże liczby: 51 392 respondentów, 154 kolumny, ~7,9 mln komórek. Pod nimi sekcja "Kontekst kompletności" z trzema kluczowymi faktami.

**Co mówić (ok. 35s):**

> Zbiór ma rozsądny rozmiar — 51 tysięcy respondentów i 154 kolumny, czyli prawie 8 milionów komórek danych. Ale są dwa istotne zastrzeżenia. Po pierwsze, organizatorzy deklarują, że ankietę wypełniło 64 tysiące osób — w pliku publicznym jest tylko 80 procent z nich. Pozostałe 20 procent zostało prawdopodobnie odfiltrowane jako odpowiedzi niskiej jakości. To dobry znak — oznacza, że dane przeszły wstępną kuratelę. Po drugie, aż 45 procent wszystkich komórek to NA — ale to nie jest błąd, tylko efekt pytań warunkowych, do czego za chwilę wrócimy.

---

## Slajd 5 — Typy atrybutów i mechanika ankiety

**Co jest na slajdzie:** Dwie kolumny: po lewej rozkład 71 nominalnych / 76 porządkowych / 6 numerycznych, po prawej mechanika pytań warunkowych i kodowanie braków.

**Co mówić (ok. 40s):**

> Kolumny dzielą się na trzy typy. Najliczniejsze są atrybuty nominalne — 71, w tym 49 jednokrotnego wyboru i 22 wielokrotnego wyboru. Atrybutów porządkowych jest 76 — dominuje skala Likerta od 1 do 5: 44 pytania o zgodę, 26 o ważność, 6 o satysfakcję ze sprzętu, plus 11 pytań o wpływ na decyzje zakupowe. Numerycznych jest 6 — trzy ciągłe, w tym dwa o płacę i godziny pracy, oraz trzy oceny w skali 0 do 10. Po prawej stronie mamy ważną mechanikę: 37 pytań było wyświetlanych warunkowo — odpowiedź na poprzednie pytanie decydowała, czy respondent w ogóle widzi to kolejne. To skutkuje dużą liczbą NA, ale systematycznych, nie przypadkowych. Pandas interpretuje "NA" jako NaN bezpośrednio — nie musimy nic prefiltrować.

---

## Slajd 6 — Tytuł sekcji "Atrybuty numeryczne"

**Co jest na slajdzie:** Slajd przerywnik z tytułem sekcji na granatowym tle. Podtytuł: "Salary · ExpectedSalary · HoursPerWeek".

**Co mówić (ok. 5s):**

> Przejdźmy do trzech atrybutów numerycznych.

---

## Slajd 7 — Histogramy atrybutów numerycznych

**Co jest na slajdzie:** Trzy histogramy: Salary (mediana 50 000), ExpectedSalary (mediana 29 364), HoursPerWeek (mediana 1).

**Co mówić (ok. 40s):**

> Tu widzimy histogramy wszystkich trzech kolumn numerycznych. Salary — czyli pensja — ma medianę 50 tysięcy w jednostkach lokalnej waluty. ExpectedSalary, czyli oczekiwana pensja po studiach, jest niższa — 29 tysięcy. Co ciekawe, oba rozkłady mają silny pik przy zerze. Może to oznaczać studentów, wolontariuszy, albo osoby, które po prostu nie chciały podać kwoty. HoursPerWeek to godziny tygodniowo poświęcane na poszukiwanie pracy — mediana to jedna godzina, ale widać też wyraźny pik przy 40 godzinach, co prawdopodobnie odpowiada osobom aktywnie szukającym pracy w pełnym wymiarze.

---

## Slajd 8 — Wykresy pudełkowe i wartości oddalone

**Co jest na slajdzie:** Po lewej trzy boxploty, po prawej tekst z liczbami outlierów (Salary 157, ExpectedSalary 26, HoursPerWeek 2 332) i interpretacją.

**Co mówić (ok. 35s):**

> Wykresy pudełkowe potwierdzają to, co widzieliśmy na histogramach, ale dodają informację o wartościach oddalonych. Najciekawszy jest HoursPerWeek — ponad 2 tysiące outlierów, ale to wynika z tego, że zdecydowana większość osób siedzi w okolicach zera, więc wszystko powyżej kilku godzin staje się formalnie outlierem. Co ważne — żadne z tych wartości oddalonych nie są **skrajnie** odległe od reszty rozkładu. To wskazuje na dwa fakty: formularz najwyraźniej wymuszał poprawny format wejścia, oraz organizatorzy odfiltrowali ewidentne śmieci przed publikacją. Konkretnie, dla Salary outlierów jest tylko 1,2 procent.

---

## Slajd 9 — Problem z walutą

**Co jest na slajdzie:** Po lewej wykres Currency (USD ~32%, EUR ~27%, GBP ~10%, INR ~10%, ...). Po prawej wyjaśnienie problemu i zapowiedź strategii.

**Co mówić (ok. 30s):**

> Tu pojawia się ważny problem. Salary i ExpectedSalary były podawane w walucie respondenta — w pytaniu Currency było 17 walut do wyboru. Mediana 50 tysięcy z poprzedniego slajdu jest więc kompletnie bezużyteczna, bo łączy 50 tysięcy dolarów amerykańskich z 50 tysiącami rupii indyjskich. Na szczęście 8 najczęstszych walut pokrywa około 90 procent wszystkich odpowiedzi. Resztą można się nie przejmować statystycznie.

---

## Slajd 10 — Strategia ujednolicenia

(Łączony ze slajdem 9 — strategia jest opisana tam jako dolny blok prawej kolumny.)

**Co mówić (ok. 15s — kontynuacja):**

> Strategia jest prosta: rozdzielić rekordy według waluty, pomnożyć kwoty przez kursy z 30 czerwca 2017, czyli daty publikacji surowych wyników ankiety, i wszystko przeliczyć na dolary. Kursy wzięliśmy z exchange-rates.org.

---

## Slajd 11 — Salary i ExpectedSalary przed przeliczeniem (USD/EUR i GBP/INR)

**Co jest na slajdzie:** Cztery histogramy w siatce — USD, EUR, GBP, INR — każdy z medianą.

**Co mówić (ok. 30s):**

> Zanim wszystko sprowadzimy do dolarów, popatrzmy na surowe rozkłady. USD ma medianę 90 tysięcy — najwyższą. EUR — 41 tysięcy. GBP — 49 tysięcy. INR — czyli rupie — 7 tysięcy. Te liczby są **w lokalnych walutach**, więc nadal nieporównywalne. Ale już widać kształty rozkładów — USD jest mniej skoszony niż INR, gdzie ogon ciągnie się daleko z niewielką liczbą wysokich pensji.

---

## Slajd 12 — Salary i ExpectedSalary przed przeliczeniem (CAD/PLN i AUD/RUB)

**Co jest na slajdzie:** Cztery histogramy CAD, PLN, AUD, RUB.

**Co mówić (ok. 25s):**

> Pozostałe cztery waluty wyglądają podobnie — silny pik przy zero u góry rozkładu, długi prawy ogon. Polski złoty ma medianę 20 tysięcy, dolar australijski 66 tysięcy, dolar kanadyjski 53 tysiące. Mediana RUB to 15 tysięcy rubli. Same liczby nadal są nieporównywalne — przejdźmy do ujednolicenia.

---

## Slajd 13 — 8 walut: wykresy pudełkowe (przed i po)

**Co jest na slajdzie:** Dwa boxploty obok siebie — z lewej strony "przed przeliczeniem", z prawej "po przeliczeniu na USD".

**Co mówić (ok. 40s):**

> To kluczowy slajd. Po lewej te same dane bez ujednolicenia — widać, że PLN i RUB mają mediany w okolicach 15-20 tysięcy, a USD przy 90 tysiącach. To **oczywiście nieprawda** w sensie siły nabywczej — to po prostu inne jednostki waluty. Po prawej te same dane po przemnożeniu przez kursy. Teraz widać prawdziwą hierarchię: dolar amerykański około 90 tysięcy, brytyjski funt 63 tysiące, dolar australijski 51, euro 47, dolar kanadyjski 41, polski złoty około 5 tysięcy, rupie indyjskie i ruble — niemal niewidoczne na skali. To pokazuje skalę dysproporcji w globalnym rynku programistycznym.

---

## Slajd 14 — Salary i ExpectedSalary łącznie w USD

**Co jest na slajdzie:** Dwa histogramy — Salary i ExpectedSalary — z wszystkich walut po przeliczeniu na USD. Globalna mediana 56 998 USD i 35 000 USD.

**Co mówić (ok. 30s):**

> Tu mamy wszystko razem — wszystkie waluty przeliczone i połączone. Globalna mediana Salary to prawie 57 tysięcy dolarów, a ExpectedSalary to 35 tysięcy. Globalna mediana jest **niższa** niż w samym USA, bo do puli dorzucamy kraje rozwijające się — Indie i Rosję — które mocno ciągną medianę w dół. To ważne: jeśli będziemy modelować zarobki w kolejnych etapach, trzeba uwzględnić kraj jako predyktor, inaczej model będzie niedokładny.

---

## Slajd 15 — Atrybuty porządkowe — skala 0–10

**Co jest na slajdzie:** Trzy histogramy obok siebie: CareerSatisfaction (mediana 8), JobSatisfaction (mediana 7), StackOverflowSatisfaction (mediana 9).

**Co mówić (ok. 30s):**

> W zbiorze są też trzy atrybuty na skali 0-10. Wszystkie trzy są mocno przesunięte w prawo — programiści są ogólnie zadowoleni. Mediana satysfakcji z kariery to 8, z bieżącej pracy 7 — czyli kariera oceniana jest wyżej niż konkretna obecna posada, co ma sens. Najwyższa mediana — 9 — to satysfakcja ze Stack Overflow. Programiści naprawdę kochają to forum, co potem zobaczymy też w korelacjach.

---

## Slajd 16 — Tytuł sekcji "Atrybuty Likerta"

**Co jest na slajdzie:** Slajd przerywnik. Podtytuł: "4 grupy tematyczne, łącznie ~75 pytań".

**Co mówić (ok. 5s):**

> Przejdźmy do największej grupy — atrybutów Likerta.

---

## Slajd 17 — Agreement (44 pytania) i Importance (26 pytań)

**Co jest na slajdzie:** Dwa zbiorcze obrazy z wieloma małymi histogramami pytań Likerta. Po lewej Agreement, po prawej Importance.

**Co mówić (ok. 40s):**

> Pytania Likerta podzieliliśmy na cztery grupy tematyczne. Pierwsze dwie widzimy tu. Po lewej "Agreement" — 44 pytania o postawy, na przykład "lubię rozwiązywać problemy", "dbam o równowagę pracy i życia", "czuję więź z innymi programistami". W większości z nich dominują odpowiedzi 4 i 5 — czyli zgody. Po prawej "Importance" — 26 pytań o priorytety, na przykład w rekrutacji albo przy ocenie ofert pracy. Tu też dominują wysokie oceny, zwłaszcza dla "ImportantHiringCommunication" i "ImportantHiringGettingThingsDone" — programiści sami uważają, że komunikacja i skuteczność są najważniejsze przy zatrudnianiu.

---

## Slajd 18 — Satisfaction i Influence

**Co jest na slajdzie:** Dwa zbiorcze obrazy. Po lewej Satisfaction (sprzęt), po prawej Influence (wpływ na zakupy).

**Co mówić (ok. 30s):**

> Trzecia grupa — Satisfaction — to zadowolenie ze sprzętu: monitor, CPU, RAM, dysk. Tu również dominują oceny 4 i 5. Programiści są generalnie zadowoleni z tego, na czym pracują. Czwarta grupa — Influence — to wpływ na decyzje zakupowe w firmie. Tu jest dokładnie odwrotnie. Dla większości kategorii — chmura, serwery, bazy, konsultanci, rekrutacja — dominuje odpowiedź "1: brak wpływu". To pokazuje, że programiści **rzadko** mają realny wpływ na decyzje zakupowe na poziomie firmy. Wyjątkiem jest "InfluenceWorkstation" — tutaj znacząca część osób ma jakikolwiek głos.

---

## Slajd 19 — Tytuł sekcji "Atrybuty kategoryczne i wielokrotnego wyboru"

**Co mówić (ok. 5s):**

> Czas na atrybuty kategoryczne — kto jest w tej ankiecie i jak pracuje.

---

## Slajd 20 — Pytania kategoryczne, część 1

**Co jest na slajdzie:** Duża siatka 5×4 z barplotami: Professional, Country, Education, EmploymentStatus, CompanySize, YearsProgram itd.

**Co mówić (ok. 35s):**

> Z tej części czerpiemy demograficzny obraz respondentów. Najczęstsza profesja to "Professional developer" — ponad 70 procent. Najwięcej osób z USA, potem Indii, Wielkiej Brytanii i Niemiec. Polska jest na siódmym miejscu. Bachelor's degree to dominujący poziom edukacji — około 45 procent. Większość pracuje na pełnym etacie. Co do doświadczenia — najwięcej osób ma 1-4 lata doświadczenia w pracy, ale w programowaniu w ogóle — najczęściej 20 i więcej lat. To znaczy, że wiele osób programuje od dziecka, ale zawodowo niedługo.

---

## Slajd 21 — Pytania kategoryczne, części 2 i 3

**Co jest na slajdzie:** Po lewej środowisko pracy (Currency, godzina rozpoczęcia, Git ~70%, commity, tabs vs spaces, Overpaid). Po prawej Influence i aktywność na Stack Overflow.

**Co mówić (ok. 35s):**

> Druga część kategoryczna — środowisko pracy. Git króluje — używa go około 70 procent respondentów. Commity najczęściej "kilka razy dziennie". Pracę zaczynają zwykle o 9 rano. W pytaniu Overpaid dominuje "somewhat underpaid" — większość czuje, że dostaje za mało. Trzecia część dotyczy zachowań na Stack Overflow. Tu widać wyraźny wzorzec: prawie wszyscy **znajdują** odpowiedzi i **kopiują** kod, ale niewielu **pisze** odpowiedzi, zadaje pytania albo szuka pracy przez SO. Z perspektywy biznesowej Stack Overflow — to interesująca asymetria: konsumpcja jest masowa, produkcja niszowa.

---

## Slajd 22 — Multi-select: typy developerów, benefity, technologie

**Co jest na slajdzie:** Trzy rzędy wykresów: typy developerów, mobilna platforma, NonDeveloper, ImportantBenefits, JobProfile, EducationTypes, SelfTaughtTypes, CousinEducation, HaveWorkedLanguage.

**Co mówić (ok. 30s):**

> W pytaniach wielokrotnego wyboru dominuje Web developer — około 50 procent respondentów wybiera tę kategorię. Wśród mobilnych platform Android i iOS są praktycznie na równi, Windows Phone marginalny. Najważniejszy benefit to dni urlopowe, potem praca zdalna. Bardzo mocny sygnał: ponad 50 procent respondentów to **samoucy** w jakimś zakresie. Klasyczna ścieżka edukacji formalnej nie jest jedyną — wielu programistów zdobywało wiedzę przez online courses, on-the-job training i open source.

---

## Slajd 23 — Multi-select: języki, frameworki, bazy, narzędzia

**Co jest na slajdzie:** Wykresy WantWorkLanguage, HaveWorkedFramework, HaveWorkedDatabase, HaveWorkedPlatform, IDE, Methodology.

**Co mówić (ok. 30s):**

> Tu widzimy, czego ludzie używają. JavaScript, SQL, Java, C# i Python — pierwsza piątka języków. Po stronie frameworków: Node.js, AngularJS, .NET Core, React. Bazy: zdecydowanie MySQL, potem SQL Server. Z platform: Windows Desktop i AWS na czele. IDE: Visual Studio, ale Notepad++, Sublime Text i Vim też w czołówce. Metodyki: Agile i Scrum dominują. Ten slajd to praktycznie zdjęcie rynku z 2017 roku.

---

## Slajd 24 — Demografia respondentów

**Co jest na slajdzie:** Tekst o reprezentacji — Gender, Race, StackOverflowDevices, MetricAssess (bez obrazu, sam wypunktowany kontekst).

**Co mówić (ok. 30s):**

> Tu dochodzimy do najtrudniejszej obserwacji. Mężczyźni stanowią około 62 procent respondentów, kobiety zaledwie 6. W kategorii Race około 48 procent to biali, długi ogon mniejszości. Dominuje desktop — około 70 procent używa go do dostępu do SO. To oznacza, że zbiór jest **silnie skoszony** demograficznie. Wnioski uogólniające na całą populację programistów na świecie wymagają ostrożności — to raczej obraz osób, które chcą i mogą wypełnić anglojęzyczną ankietę. Co ciekawe, w pytaniu o metryki oceny pracownika dominuje "satysfakcja klienta" i "on time/in budget" — czyli efektywność biznesowa, nie liczba linii kodu.

---

## Slajd 25 — Tytuł sekcji "Korelacje między atrybutami"

**Co mówić (ok. 5s):**

> Ostatnia, kluczowa część — korelacje. Czy te wszystkie pytania układają się w spójne grupy?

---

## Slajd 26 — Pełna macierz korelacji — 109 zakodowanych kolumn

**Co jest na slajdzie:** Po lewej duża pełna macierz korelacji (109×109). Po prawej tekst o trzech klastrach: Influence, EquipmentSatisfied, StackOverflow.

**Co mówić (ok. 50s):**

> Po policzeniu korelacji Pearsona dla 109 zakodowanych liczbowo kolumn, mamy taki obraz. Większość macierzy jest blada — czyli korelacje są słabe, co jest typowe dla danych ankietowych. Ale są **trzy oczywiste klastry**, czyli kwadraty głębszej czerwieni. Pierwszy, w prawym dolnym rogu, to grupa Influence. Wszystkie pytania o wpływ na decyzje zakupowe są ze sobą silnie skorelowane — kto ma wpływ na chmurę, ten ma wpływ też na bazy danych i serwery. Drugi klaster to EquipmentSatisfied — kto jest zadowolony z CPU, ten zwykle też z RAM-u i dysku. Trzeci klaster to grupa zachowań na Stack Overflow związanych z poszukiwaniem pracy. Ta obserwacja będzie bardzo użyteczna w kolejnych etapach — to są naturalne kandydaci do PCA albo redukcji wymiarowości.

---

## Slajd 27 — Korelacje wewnątrz grup Likerta

**Co jest na slajdzie:** Dwie macierze korelacji obok siebie — Agreement (44 pytania) i Importance (26 pytań). Pod każdą lista trzech najsilniejszych par.

**Co mówić (ok. 35s):**

> Patrząc do wnętrza grup Likerta. Wśród 44 pytań Agreement najsilniejsza korelacja to StackOverflowHelpful z StackOverflowBetter — r około 0,45. Czyli kto uważa SO za pomocne, ten też uważa, że czyni internet lepszym. Druga to ProblemSolving z ChallengeMyself, 0,42 — osoby, które lubią rozwiązywać problemy, lubią też wyzwania. W grupie Importance najsilniejsze powiązanie to ImportantHiringEducation z EducationImportant — 0,47. Ludzie spójni — kto sam ceni edukację, ten też wymaga jej w rekrutacji. Wszystkie trzy wnioski potwierdzają wewnętrzną spójność odpowiedzi.

---

## Slajd 28 — Korelacje między grupami

**Co jest na slajdzie:** Szeroka macierz korelacji typu cross-group — kolumny demograficzne i numeryczne vs. kolumny Likerta. Pod nią najsilniejsze korelacje.

**Co mówić (ok. 30s):**

> Korelacje między różnymi grupami pytań są zwykle słabsze, ale są ciekawe sygnały. Najsilniejsza to YearsCodedJob z YearsProgram — około 0,80. Trywialne, ale potwierdzające — im więcej lat programowania, tym więcej w pracy. JobSatisfaction i CareerSatisfaction — 0,65 — oczywista zależność. StackOverflowSatisfaction silnie powiązane z opinią, że SO czyni internet lepszym miejscem (0,44) i jest pomocne (0,41) — kto chwali SO ogólnie, chwali też w szczegółach.

---

## Slajd 29 — Top 20 najmocniejszych korelacji dodatnich

**Co jest na slajdzie:** Po lewej ranking 20 najsilniejszych par. Po prawej interpretacja w dwóch kategoriach.

**Co mówić (ok. 45s):**

> Tu jest top 20 najsilniejszych korelacji dodatnich w całym zbiorze. Można je podzielić na dwie kategorie. Trywialne — czyli takie, które są spodziewane: lata programowania z latami pracy obecnej (0,80) i przeszłej (0,74), oraz wzajemne Influence dla Cloud, Servers, Database — wszystkie około 0,7. Sprzętowe i postaw — wszystkie EquipmentSatisfied silnie skorelowane wzajemnie: kto ma dobry sprzęt, ma cały dobry sprzęt. Plus klasyczne JobSatisfaction z CareerSatisfaction. Co istotne — wszystkie 20 par mieści się w przedziale 0,6 do 0,8. To oznacza, że zbiór nie ma drastycznych liniowych zależności poza oczywistymi — będzie wymagał metod nieliniowych w klasyfikacji.

---

## Slajd 30 — Top 20 najmocniejszych korelacji ujemnych

**Co jest na slajdzie:** Po lewej ranking 20 najsilniejszych par ujemnych. Po prawej interpretacja.

**Co mówić (ok. 40s):**

> Korelacje ujemne są ogólnie słabsze — najsilniejsza to InfluenceTechStack z CompanySize, r równe minus 0,34. Czyli — i to ma sens — w większych firmach pojedynczy programista ma **mniejszy** wpływ na stack technologiczny. Druga najsilniejsza to StackOverflowSatisfaction z opinią o moderacji — kto krytykuje moderację SO, ten ogólnie mniej go lubi. Trzecia: HomeRemote z CollaborateRemote — to interesujące, bo wskazuje na to, że osoby pracujące zdalnie częściej **uważają**, że współpraca zdalna jest **trudniejsza** od stacjonarnej. Wzorzec: CompanySize jest ujemnie skorelowany z prawie wszystkimi Influence — czyli im większa firma, tym mniejszy indywidualny wpływ. Wszystkie 20 par mieści się poniżej |r|=0,35 — typowe dla ankietowych danych.

---

## Slajd 31 — Wstępne ustalenia o zbiorze

**Co jest na slajdzie:** Dwie kolumny — kim są respondenci i co cenią.

**Co mówić (ok. 30s):**

> Podsumowując, kim są ci ludzie. To w większości web developerzy — około 50 procent — pracujący na pełnym etacie. Mężczyźni z Bachelor's degree, w połowie samoucy. Co cenią? Mają wysoką satysfakcję zawodową — mediana 7-8 na 10. Bardzo wysoką satysfakcję ze Stack Overflow — 9 na 10. W rekrutacji najwyżej cenią komunikację, skuteczność i znajomość algorytmów. **Najmniej** ważne dla nich są: reputacja na Stack Overflow oraz wkład w open source. To ciekawy paradoks — ludzie kochają SO, ale uważają, że punkty na SO **nie powinny** decydować o zatrudnieniu.

---

## Slajd 32 — Jakość danych — ocena ogólna

**Co jest na slajdzie:** Dwie kolumny — mocne strony i wyzwania jakości danych.

**Co mówić (ok. 35s):**

> Ocena jakości danych jest pozytywna. Mocne strony: spójne kodowanie braków, brak konieczności ujednolicania formatów, swobodne odpowiedzi zostały zunifikowane przez organizatorów, bardzo niewiele ewidentnych outlierów. Plus wstępna filtracja przez organizatorów — przypomnijmy, 80 procent oryginalnych odpowiedzi. Wyzwania: 45 procent komórek to NA, ale jak wspominaliśmy — to systematyczne efektywne pytań warunkowych, nie błąd. Salary i ExpectedSalary wymagały ujednolicenia walutowego. Skala demograficzna jest skoszona — to ograniczenie reprezentatywności. I w niektórych podgrupach mamy bardzo mało prób, na przykład ExpectedSalary dla AUD ma tylko 31 obserwacji.

---

## Slajd 33 — Podsumowanie i repozytorium

**Co jest na slajdzie:** Po lewej co osiągnęliśmy plus odpowiedź na pytanie "czy dane są wystarczające". Po prawej struktura repozytorium GitHub.

**Co mówić (ok. 35s):**

> Co osiągnęliśmy. Pełna inwentaryzacja zbioru, identyfikacja kluczowych grup atrybutów — Influence, Equipment, StackOverflow — które są naturalnymi kandydatami do redukcji wymiarów. Ujednolicenie atrybutów numerycznych. Ocena jakości — dane są wystarczające do planowanej eksploracji w kolejnych etapach: klasyfikacji roli developera, prognozy zarobków i analizy skupień postaw. Cały kod jest na GitHubie pod adresem github.com/JanBancerewicz/data-mining-project, projekt zarządzany przez uv, z notebookami w Jupyterze i skryptami pomocniczymi w Pythonie.

---

## Slajd 34 — Dziękujemy

**Co mówić (ok. 5s):**

> Dziękujemy za uwagę. Czas na pytania.

---

## Wskazówki prezentacyjne

- **Tempo**: ~25-30 sekund na slajd przy 33 slajdach daje 14-16 minut. Slajdy przerywnikowe (6, 16, 19, 25) są szybkie — można na nich skompensować dłuższe slajdy z dużymi obrazami.
- **Najtrudniejsze slajdy** (wymagają solidnego przygotowania): slajdy 26-30 z korelacjami. Na slajdzie z pełną macierzą można wskazać palcem trzy klastry.
- **Slajdy z dużymi siatkami wykresów** (17, 18, 20, 22, 23): nie próbować omawiać każdego pojedynczego wykresu — wskazać 2-3 najbardziej zaskakujące i zostawić resztę jako "można sobie obejrzeć w raporcie".
- **Salary w USD** (slajd 13) to **kluczowy moment** — jeśli słuchacze mają coś zapamiętać, to fakt, że bez ujednolicenia walut analiza pensji jest bezwartościowa.
- **Demografia** (slajd 24) to potencjalnie wrażliwy temat — warto powiedzieć krótko, neutralnie, podkreślając ograniczenie reprezentatywności.
- **Pytania od publiczności** są prawdopodobnie o: wybór 8 walut, dlaczego Pearson a nie Spearman, jak radzić sobie z 45% NA, dlaczego nie usunęliście wartości oddalonych. Warto przygotować jednozdaniowe odpowiedzi.
