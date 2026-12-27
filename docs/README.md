# docs/: ulaz u dokumentaciju i alate

Ovaj folder je sve što treba da se prenese na drugi računar da bi se rad nastavio: pravila, postupak, log, prompt šabloni, skillovi i kopije skripti. Kopiraj ceo `docs/` i pročitaj ovaj fajl.

## Redosled čitanja

| # | Fajl | Šta je | Kada |
|---|---|---|---|
| 1 | [README.md](README.md) | ovaj fajl | prvo |
| 2 | [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md) | pravila za svaki klip: kategorije, priča, slika, pokret, glas, muzika, naslovna, objava, lista pre objave, tabela grešaka | **pre svakog novog klipa** |
| 3 | [PRODUKCIJA.md](PRODUKCIJA.md) | postupak rada, kontrolne liste i pravila MUST/SHOULD za kolaž videe; poglavlje 20 je o filmovima od AI klipova | pri radu na kolažu |
| 4 | [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md) | filmovi od AI video klipova: Higgsfield, Kling, slike, glas, miks, montaža | samo kad Goran traži AI video |
| 5 | [PROMPTOVI-ZA-AI.md](PROMPTOVI-ZA-AI.md) | šabloni za druge AI servise: slika, video, glas, muzika | kad se piše prompt |
| 6 | [SKILOVI-I-TRIKOVI.md](SKILOVI-I-TRIKOVI.md) | svi skillovi, gde su, za šta, i trikovi po oblastima | kad treba znati šta postoji |
| 7 | [PODESAVANJE.md](PODESAVANJE.md) | novi računar: programi, verzije, `.env`, Higgsfield, skillovi, provere | jednom po računaru |
| 8 | [DNEVNIK.md](DNEVNIK.md) | log svih projekata, hronologija, verzije, greške, stanje | kad treba znati šta je urađeno |
| 9 | [skripte/](skripte/) | kopije skripti, naloga, tekstova i opisa iz projekata; [skripte/README.md](skripte/README.md) | kad se pravi novi projekat |
| 10 | [skillovi/](skillovi/) | naša tri skilla kao tekst (`kolaz-collage-video`, `Goran1`, `Tamara1`) | pri instalaciji |
| 11 | [DOSTUPNO.md](DOSTUPNO.md) | opis stila animacije „Dostupno“ (kod nas tamnozelena mreža i ljubičasta pozadina teksta): crno-beli isečci, brojač, crvena traka i pločice, prelazi, sa izmerenim trajanjima i krivama | kad se traži klip u stilu „Dostupno“ |
| 12 | [price/](price/README.md) | baza od 197 priča iz srpske istorije, uži izbor i koliko se čemu može verovati | kad se traži tema za novi klip |

## Šta `docs/` sadrži, a šta ne

**Sadrži:** pravila, postupke, dnevnik, šablone za prompte, spisak skillova i trikova, podešavanje, kopije skripti (bez slika, zvuka i video fajlova), nalozi za klipove i slike, tekstovi naracije i opisa objava, font Roboto Black (OFL licenca).

**Ne sadrži:**

- **Slike, zvuk i video** iz projekata (`img/`, `audio/`, `klipovi/`, `out/`, `build/`). Ostaju u `projekti/`.
- **Kod alata kolaz** (`kolaz/`, `tests/`). Kod je u korenu ovog repozitorijuma. Bez njega `docs/` ne može da render-uje kolaž.
- **`.env` i ključeve.** Ključevi se upisuju ručno; `docs/` sadrži samo `env.example` sa praznim vrednostima.
- **Instalirane skillove** (Higgsfield skillove instalira komanda iz [PODESAVANJE.md](PODESAVANJE.md)). Naši skillovi su u [skillovi/](skillovi/).
- **Memoriju asistenta** (`C:\Users\Goran\.claude\projects\...\memory\`). Pravila iz nje su prepisana niže.

## Pravila koja važe uvek

Prepisano iz memorije asistenta. Ako se nešto promeni, promeniti ovde i u [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md).

1. **Instagram:** pri novom klipu za Instagram podsetiti jednom, kratko, na 1080x1920 i pitati za naslovnu sliku. Ako Goran ostane kod drugog formata (Dolina jorgovana je rađena u 720x1280), to se poštuje.
2. **Naslovna i tekst za Instagram:** bez teksta u gornjem desnom uglu (x > 840, y 270–490, ikonica videa) i donjem levom (x < 560, y > 1520, broj pregleda). Naslov počinje ispod y 490 ili je poravnat ulevo i završava se pre ikonice.
3. **Providni PNG** (likovi, predmeti) nikad sa belim obodom ili senkom. Pozadine su neprovidne.
4. **Tekst u kolažu:** velika slova, debeo font (Roboto Black), oštro, bez sitnih oznaka i bez zamućenja. Dubinska oštrina (DoF) je isključena (`aperture 0`).
5. **Animacija u svakoj sceni:** nijedna scena ne sme da stoji nepomično duže od oko 2 sekunde, pa i tipografske scene imaju pokret u pozadini.
6. **Stil koji je Goran odobrio:** reči ulaze jedna po jedna uz glas, ključne reči su na obojenim podlogama, pokret kamere, prstenovi i sjajevi. Odobrenje: „Ovo je odlično.“ (Lažni glas, V2).
7. **Slike:** prvo OpenAI (ChatGPT model), pa APIMaster kad OpenAI ne može. Glas: Gemini. Ključevi se nikad ne ispisuju, ne šalju u chat i ne idu u git.
8. **Dva primerka alata kolaz:** `kolaz.exe` iz `.venv` može da učita staru kopiju iz `Documents\PythonVideo`. Pokretati kao `python -m kolaz` iz korena repozitorijuma ili sa `PYTHONPATH` na koren.
9. **Tri kategorije klipova:** ljubavne priče; edukativni explaineri; istorijske ličnosti. Četvrta („Istina ili legenda?“) je predlog koji nije potvrđen.
10. **Istorijske ličnosti:** stvarne ljude prikazuju samo njihove prave fotografije (isecanje, kontrast, crno-belo). Bez AI portreta i izmišljenih scena sa njima.
11. **Priče moraju biti emotivne:** jedna emotivna nit i jedan vrhunac, pa tišina 2 do 3 sekunde.
12. **Muzika 16 do 18 dB ispod glasa**, izmereno na stvarnom miksu, ne na glasu bez muzike.
13. **Ptice i sve što leti:** jedre konstantnom brzinom po blagoj krivoj, kao paraglajder. Veličina se ne pulsira.
14. **Glas se odobrava pre slike.** Goran sluša ceo snimak; uz snimak dobija spisak mesta za proveru.
15. **Filmovi se prave od mnogo slika u kolažu.** AI video klipovi (Higgsfield, Kling) samo kad Goran to izričito traži, za zaseban film. Goran je 25. 12. rekao: „Radimo video kao i ranije od mnoštva slika koje je napravio Chatgpt.“
16. **Projekti žive u `projekti/<ime>/`.** Ništa novo u koren repozitorijuma.
17. **Izveštaj posle rendera** ima tri dela: šta je izmereno, šta je pregledano (kadrovi iz gotovog fajla), šta nije moguće proceniti (pokret, zvuk na uvo).
18. **Originali se ne diraju.** Zip se raspakuje u nov prazan folder; kopije idu u folder projekta.
19. **Commit i push samo kad Goran traži.** Git sync je u VS Code-u isključen (`.vscode/settings.json`).

## Održavanje

- Kad se nauči nešto novo, dopisati u [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md) (pravilo) ili [PRODUKCIJA.md](PRODUKCIJA.md) (postupak), a zapis u [DNEVNIK.md](DNEVNIK.md).
- Kopije skripti osvežiti: `.venv\Scripts\python.exe -X utf8 docs/skripte/osvezi.py` iz korena repozitorijuma. Skripta kopira samo male tekstualne fajlove i prepisuje postojeće kopije.
- Posle osvežavanja proveriti da nema ključeva: `grep -rE "sk-|AIza|Bearer |eyJ" docs/` treba da bude prazno.
