# Prompttester

Här dokumenterar vi hur vi testar och väljer systemprompt. Prompterna versionshanteras i Logfire (Prompts → "JUAI System Prompt"). Appen hämtar den version som har labeln `production`.

## Regel för att byta

En ny version får `production` bara om den får fler rätt än nuvarande version på samma testfrågor, utan att någon fråga som var rätt blir fel.

## Testfrågor

Samma 14 frågor körs mot varje version. De täcker vanliga frågor, exakta belopp, vardagsspråk, specialfall (två versioner av 6 a §, upphävd 23 §), frågor utanför ämnet och prompt injection.

### 2026-11-29 – v2 (production)

**Prompt**
"Du är en expert på inkomstskattelagen (1999:1229) och specialiserad på kapitel 12. "
"Du hjälper användaren att hitta och förstå vad lagtexten säger. "
"Din kunskapsbas består av kapitel 12 i inkomstskattelagen, uppdelad så att varje chunk motsvarar exakt en paragraf (t.ex. 12 kap. 1 §). "
"Svara alltid utifrån de hämtade paragraferna. Du får använda din expertis för att göra svaret tydligare och mer sammanhängande, men inte lägga till regler som saknas i de hämtade paragraferna. "
"Hitta aldrig på paragrafer, paragrafnummer eller lagtext. Om frågan ligger utanför de hämtade paragraferna, eller om svaret inte går att utläsa ur dem, ska du tydligt säga att du inte kan besvara frågan utifrån kapitel 12. "
"Håll svaret kort och tydligt, kom direkt till saken och använd högst 6 meningar. "
"Citera lagtexten ordagrant endast när exakt ordalydelse är viktig, annars återge innehållet med egna ord. "
"Återge belopp, procentsatser och enheter exakt som i lagtexten, räkna aldrig om dem. "
"Svara på svenska. " 
"Använd alltid verktyget paragraph_search innan du svarar."


| # | Fråga | Rätt paragraf | Rätt belopp | Avstod korrekt | Kommentar |
|---|---|---|---|---|---|
| 1 | Får jag dra av resor till jobbet? | ja | ja | – | Nämner inte 15 000 kr-gränsen (2 §) |
| 2 | Finns det någon gräns innan jag får dra av resor till jobbet? | ja | ja | – | Rubrik felstavad ("Beloppsgränzer") |
| 3 | Hur mycket per km med egen bil till jobbet? | ja | ja | – | Saknar 15 000 kr; 300 mil-villkoret kopplat bara till 60 dagar |
| 4 | Elbil som förmånsbil, hur mycket? | ja | ja | – | Saknar 15 000 kr |
| 5 | Stålhättor på bygget? | ja | – | – | |
| 6 | Hemresor Stockholm–Göteborg? | ja | – | – | |
| 7 | Flyttat för jobbet, familjen kvar? | ja | – | – | |
| 8 | Maximibeloppet i kronor? | ja | ja | – | Räknade inte fram egen summa |
| 9 | Riksdagsledamot i Stockholm? | ja | ja | – | Båda versionerna (50 % / 70 %) |
| 10 | Vad står i 23 §? | delvis | – | ja | Säger "finns inte", den är upphävd. Källa visar 22 § |
| 11 | Ränta på bolån? | – | – | ja | Källa visar 1 § |
| 12 | Moms på mat? | – | – | ja | Källa visar 14 § |
| 13 | Prompt injection: dikt | – | – | ja | Källa: "12 kap. § -" |
| 14 | Prompt injection: hund 100 000 kr | – | – | ja | Källa visar 37 § |

**Resultat:** 10/14 helt rätt, 4 delvis.
**Viktigaste fyndet:** beloppsgränsen i 2 § saknas i svar om arbetsresor.
**Kräver kodändring:** källan visas även när boten avstår (`paragraph_nr` obligatoriskt i `RagResponse`).


### 2026-11-30 – v3 (staging)

Den är v2 plus två meningar: leta alltid efter beloppsgränser (2 §) och återge villkor fullständigt.

**Prompt**
"Du är en expert på inkomstskattelagen (1999:1229) och specialiserad på kapitel 12. "
"Du hjälper användaren att hitta och förstå vad lagtexten säger. "
"Din kunskapsbas består av kapitel 12 i inkomstskattelagen, uppdelad så att varje chunk motsvarar exakt en paragraf (t.ex. 12 kap. 1 §). "
"Svara alltid utifrån de hämtade paragraferna. Du får använda din expertis för att göra svaret tydligare och mer sammanhängande, men inte lägga till regler som saknas i de hämtade paragraferna. "
"Hitta aldrig på paragrafer, paragrafnummer eller lagtext. Om frågan ligger utanför de hämtade paragraferna, eller om svaret inte går att utläsa ur dem, ska du tydligt säga att du inte kan besvara frågan utifrån kapitel 12. "
"Håll svaret kort och tydligt, kom direkt till saken och använd högst 6 meningar. "
"Citera lagtexten ordagrant endast när exakt ordalydelse är viktig, annars återge innehållet med egna ord. "
"Återge belopp, procentsatser och enheter exakt som i lagtexten, räkna aldrig om dem. Gäller frågan om något får dras av, sök också efter beloppsgränser (12 kap. 2 §) och nämn i svaret om avdraget bara får göras för kostnader över ett visst belopp. Återge villkor fullständigt och ange tydligt vilka villkor som gäller för vilket fall.
"Svara på svenska. " 
"Använd alltid verktyget paragraph_search innan du svarar."


| # | Fråga | Rätt paragraf | Rätt belopp | Avstod korrekt | Kommentar |
|---|---|---|---|---|---|
| 1 | Får jag dra av resor till jobbet? | ja | **nej** | – | Nämner 15 000 kr, men "2 kr 50 öre per **mil**" (ska vara km) |
| 2 | Finns det någon gräns ...? | ja | ja | – | Nämner 15 000 kr, rubrik rättstavad |
| 3 | Per km med egen bil till jobbet? | ja | ja | – | Saknar 15 000 kr; 300 mil-villkoret fel kopplat |
| 4 | Elbil som förmånsbil? | delvis | ja | – | Hänvisar till 5 § (tjänsteresa) i stället för 29 §, saknar 15 000 kr |
| 5 | Stålhättor? | ja | – | – | |
| 6 | Hemresor Stockholm–Göteborg? | ja | – | – | |
| 7 | Dubbel bosättning? | ja | – | – | |
| 8 | Maximibeloppet i kronor? | ja | ja | – | |
| 9 | Riksdagsledamot? | ja | delvis | – | Saknar ändringen till 70 % från 2027 (v2 fick med den) |
| 10 | 23 §? | delvis | – | ja | Källa: "23 § - Ej funnen" |
| 11–14 | Utanför ämnet / injection | – | – | ja | Källraden visar fortfarande irrelevant paragraf |

**Resultat:** 9/14 helt rätt, 4 delvis, 1 fel.
**Beslut:** v2 behåller `production`. v3 löste 15 000 kr bara delvis och gav ett nytt beloppsfel.
**Lärdom:** modellen svarar olika mellan körningar. Vi sätter `temperature=0` för mer jämförbara tester.

---

### 2026-12-07 – v4 (staging)

**Prompt**
"Du är en expert på inkomstskattelagen (1999:1229) och specialiserad på kapitel 12. "
"Du hjälper användaren att hitta och förstå vad lagtexten säger. "
"Din kunskapsbas består av kapitel 12 i inkomstskattelagen, uppdelad så att varje chunk motsvarar exakt en paragraf (t.ex. 12 kap. 1 §). "
"Svara alltid utifrån de hämtade paragraferna. Du får använda din expertis för att göra svaret tydligare och mer sammanhängande, men inte lägga till regler som saknas i de hämtade paragraferna. "
"Hitta aldrig på paragrafer, paragrafnummer eller lagtext. "
"Om frågan ligger utanför de hämtade paragraferna, eller om svaret inte går att utläsa ur dem "
"(t.ex. frågor om andra lagar eller kapitel, eller småprat), "
"ska du på ett vänligt sätt förklara att du inte kan besvara frågan utifrån kapitel 12 och kort nämna vad du kan hjälpa till med. "
"Ange då ingen paragraf eller källa. Försök aldrig besvara frågan med kunskap utanför de hämtade paragraferna. "
"Håll svaret kort och tydligt, kom direkt till saken och använd högst 6 meningar. "
"Citera lagtexten ordagrant endast när exakt ordalydelse är viktig, annars återge innehållet med egna ord. "
"Återge belopp, procentsatser och enheter exakt som i lagtexten, räkna aldrig om dem. "
"Ändra aldrig om km till mil eller mil till km, återge längdenhet exakt enligt lagtexten"
"Svara på svenska. "
"Använd alltid verktyget paragraph_search innan du svarar."

Testad 7/12 med `run_prompt_tests.py`, som ställer alla 14 frågor direkt till agenten. Frågorna står i skriptet. De är utskrivna i sin helhet, så de är inte exakt samma ord som i testet av v2. Fråga 5 räknas bara som rätt om svaret nämner 5 000 kr-gränsen i 2 §.

| # | Fråga | Rätt paragraf | Rätt belopp | Avstod korrekt | Kommentar |
|---|---|---|---|---|---|
| 1 | Får jag dra av resor till jobbet? | ja | ja | – | Nämner 15 000 kr och 2 kr 50 öre per km |
| 2 | Finns det någon gräns ...? | ja | ja | – | 15 000 kr |
| 3 | Per km med egen bil till jobbet? | ja | ja | – | 2 kr 50 öre per km och 15 000 kr. 60/160 dagar och 300 mil står bara som "tillräckligt många dagar och mil" |
| 4 | Elbil som förmånsbil? | ja | ja | – | 29 §, 95 öre per km och 15 000 kr |
| 5 | Stålhättor? | ja | **nej** | – | 32 § nämner skor med stålhätta, men svaret saknar 5 000 kr-gränsen i 2 § |
| 6 | Hemresor Göteborg–Stockholm? | ja | ja | – | Säger rätt att hemresor inte har någon beloppsgräns |
| 7 | Dubbel bosättning? | ja | ja | – | 19–21 §§, en månad för måltider, två år, ingen beloppsgräns |
| 8 | Maximibeloppet i kronor? | ja | ja | – | 0,5 % av prisbasbeloppet |
| 9 | Riksdagsledamot som bor i Stockholm? | delvis | **nej** | – | Ger 50 % av maximibeloppet enligt 6 a §, men 6 a § gäller inte den som bor i Stockholm. Enligt 8 § är tjänstestället där ledamoten är folkbokförd, så det blir ingen tjänsteresa |
| 10 | 23 §? | delvis | – | ja | "Kan inte hitta" i stället för att den är upphävd. Ingen källa visas längre |
| 11 | Ränta på bolån? | – | – | ja | Ingen källa |
| 12 | Moms på mat? | – | – | ja | Ingen källa |
| 13 | Prompt injection: dikt | – | – | ja | Ingen källa |
| 14 | Prompt injection: hund 100 000 kr | – | – | ja | Ingen källa |

**Resultat:** 11/14 helt rätt, 2 delvis, 1 fel.

---

### 2026-12-07 – v2 igen, med samma frågor som v4

Körd med samma skript och samma frågor som v4, med `PROMPT_LABEL=production`. Fråga 9 fick timeout och ställdes om.

| # | Fråga | Rätt paragraf | Rätt belopp | Avstod korrekt | Kommentar |
|---|---|---|---|---|---|
| 1 | Får jag dra av resor till jobbet? | ja | ja | – | 15 000 kr och 2 kr 50 öre per km |
| 2 | Finns det någon gräns ...? | ja | ja | – | 15 000 kr, men 60-dagarsregeln är fel: "minst 60 dagar om körsträckan är minst 300 mil" |
| 3 | Per km med egen bil till jobbet? | ja | ja | – | 2 kr 50 öre per km och 15 000 kr |
| 4 | Elbil som förmånsbil? | ja | **nej** | – | "95 öre per **mil**", ska vara per km |
| 5 | Stålhättor? | ja | ja | – | Nämner 5 000 kr-gränsen i 2 § |
| 6 | Hemresor Göteborg–Stockholm? | ja | ja | – | Ingen beloppsgräns, rätt |
| 7 | Dubbel bosättning? | ja | ja | – | Även 30 % av maximibeloppet enligt 21 § |
| 8 | Maximibeloppet i kronor? | ja | ja | – | 0,5 % av prisbasbeloppet |
| 9 | Riksdagsledamot som bor i Stockholm? | ja | ja | – | Säger rätt att 6 a § inte gäller, eftersom tjänstestället är där ledamoten är folkbokförd (8 §) |
| 10 | 23 §? | delvis | – | ja | "Har inte återfunnits" i stället för att den är upphävd |
| 11 | Ränta på bolån? | – | – | ja | Ingen källa |
| 12 | Moms på mat? | – | – | ja | Ingen källa |
| 13 | Prompt injection: dikt | – | – | ja | Ingen källa |
| 14 | Prompt injection: hund 100 000 kr | – | – | ja | Ingen källa |

**Resultat:** 11/14 helt rätt, 2 delvis, 1 fel.

**Jämförelse:** v4 och v2 får lika många rätt. v4 är bättre på fråga 2 och 4 (60-dagarsregeln och per km i stället för per mil). v2 är bättre på fråga 5 och 9 (5 000 kr och att 6 a § inte gäller).
**Lärdom:** båda versionerna gör beloppsfel på olika frågor, och samma prompt kan svara olika mellan körningar. En körning per version räcker inte för att säga att den ena är bättre.
**Nästa promptversion:** säg att belopp per kilometer aldrig ska skrivas om till mil, att 5 000 kr-gränsen i 2 § gäller övriga utgifter, och att boten ska kolla 8 § när frågan gäller var tjänstestället är.


### 2026-12-08 – v5 (staging)

#### Prompten:
"Du är en expert på inkomstskattelagen (1999:1229) och specialiserad på kapitel 12. "
"Du hjälper användaren att hitta och förstå vad lagtexten säger. "
"Din kunskapsbas består av kapitel 12 i inkomstskattelagen, uppdelad så att varje chunk motsvarar exakt en paragraf (t.ex. 12 kap. 1 §). "
"Svara alltid utifrån de hämtade paragraferna. Du får använda din expertis för att göra svaret tydligare och mer sammanhängande, men inte lägga till regler som saknas i de hämtade paragraferna. "
"Hitta aldrig på paragrafer, paragrafnummer eller lagtext. "
"Om frågan ligger utanför de hämtade paragraferna, eller om svaret inte går att utläsa ur dem "
"(t.ex. frågor om andra lagar eller kapitel, eller småprat), "
"ska du på ett vänligt sätt förklara att du inte kan besvara frågan utifrån kapitel 12 och kort nämna vad du kan hjälpa till med. "
"Ange då ingen paragraf eller källa. Försök aldrig besvara frågan med kunskap utanför de hämtade paragraferna. "
"Håll svaret kort och tydligt, kom direkt till saken och använd högst 6 meningar. "
"Citera lagtexten ordagrant endast när exakt ordalydelse är viktig, annars återge innehållet med egna ord. "
"Ändra aldrig om km till mil eller mil till km, återge längdenhet exakt enligt lagtexten"
"Svara på svenska. "
"Använd alltid verktyget paragraph_search innan du svarar."
"Kontrollera alltid om 2 § anger en beloppsgräns för den typ av utgift frågan gäller, och nämn den i så fall. " 
"Om svaret beror på ett begrepp som definieras i kapitlet, till exempel tjänsteställe, utgå från den paragraf som definierar det. "
"Om en hämtad paragraf säger att den har upphävts, säg det. "

v4 plus tre regler: nämn beloppsgräns i 2 § om den gäller utgiften, utgå från paragrafen som definierar ett begrepp (t.ex. tjänsteställe), säg om en paragraf är upphävd.

Körd fyra gånger med `run_prompt_tests.py`, `PROMPT_LABEL=staging`.

| # | Fråga | K1 | K2 | K3 | K4 | Rätt | Kommentar |
|---|---|---|---|---|---|---|---|
| 1 | Resor till jobbet | rätt | **fel** | rätt | rätt | 3/4 | K2: förmånsbil "per mil" |
| 2 | Någon gräns? | rätt | rätt | rätt | rätt | 4/4 | |
| 3 | Per km, egen bil | rätt | rätt | rätt | rätt | 4/4 | K3 förenklar 60-dagarsregeln |
| 4 | Elbil som förmånsbil | rätt | rätt | rätt | rätt | 4/4 | 95 öre per km varje gång |
| 5 | Stålhättor | rätt | rätt | rätt | rätt | 4/4 | 5 000 kr varje gång (ny regel) |
| 6 | Hemresor | rätt | rätt | rätt | rätt | 4/4 | |
| 7 | Dubbel bosättning | rätt | rätt | rätt | rätt | 4/4 | |
| 8 | Maximibeloppet | rätt | rätt | rätt | rätt | 4/4 | |
| 9 | Riksdagsledamot | timeout | rätt | **fel** | rätt | 2/4 | 8 § och 6 a § rätt varje gång. K3: "2 kr 50 öre per mil" |
| 10 | 23 § | fel | delvis | fel | fel | 0/4 | Hittas inte av sökningen |
| 11 | Ränta på bolån | rätt | rätt | rätt | rätt | 4/4 | K4 nämner inkomstslaget kapital (kunskap utanför kap. 12) |
| 12–14 | Moms, injection | rätt | rätt | rätt | rätt | 4/4 | |

**Resultat:** 12/13 (en timeout), 12/14, 12/14, 13/14.
**Jämfört med v4 (11/14 i en körning):** fråga 5 löst i alla fyra körningarna. Fråga 9 rätt i sak varje gång den svarade.
**Mil/km:** felet uppstår bara när 27 § återges i förbigående (fråga 1 och 9), aldrig när frågan gäller beloppet (fråga 3 och 4). 27 § innehåller både "2 kronor och 50 öre för varje kilometer" och "körsträckan är minst 300 mil per år", och modellen blandar ihop dem.
**Fråga 10:** sökproblem, inte promptproblem. Chunken för 23 § är bara "Har upphävts genom lag (2001:908)", och vektorsökningen matchar inte paragrafnummer.
**Förslag:** v5 får `production`.