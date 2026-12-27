# Skillovi i trikovi

Dva dela: (1) koji skillovi postoje, gde su, za šta su i da li su korišćeni u ovim filmovima; (2) trikovi koje smo naučili, po oblastima, sa mestom gde su detaljno opisani. Stanje na dan 26. 12. 2026.

Skill je paket uputstava koji Claude Code učita kad zadatak odgovara njegovom opisu. Ovde se navodi ono što je u radu korišćeno ili je vezano za naše filmove.

## 1. Skillovi

### 1.1 Naši skillovi

| Skill | Gde je | Za šta | Stanje |
|---|---|---|---|
| `kolaz-collage-video` | `.claude/skills/kolaz-collage-video/` u repozitorijumu (kopija: [skillovi/kolaz-collage-video/SKILL.md](skillovi/kolaz-collage-video/SKILL.md)) | Pravi ili menja kolaž video prema `scenario.json`, po postupku iz [PRODUKCIJA.md](PRODUKCIJA.md). Brif, izvori, audio prvo, plan sredstava, scenario, validacija, pregled kadrova, draft pa final, izveštaj | **Korišćen za kolaž filmove.** Spisak projekata je u [DNEVNIK.md](DNEVNIK.md), odeljak 1. Skill upućuje na odeljak 14 u PRODUKCIJA, zato se poglavlja ne smeju prenumerisati |
| `Goran1` | `~\.claude\skills\Goran1\SKILL.md` (kopija: [skillovi/Goran1/SKILL.md](skillovi/Goran1/SKILL.md)) | Kućni stil „Goran1“ za vertikalne (1080x1920) tekst-reveal videe: tamnoplava pozadina, šampanjac Roboto Black, jedna reč po redu, slova lete iz kamere | **Nije korišćen u kolažu.** Okidač iz opisa je „isti stil kao pobeda“. Referenca je u HyperFrames projektu `my-video` |
| `Tamara1` | `~\.claude\skills\Tamara1\SKILL.md` (kopija: [skillovi/Tamara1/SKILL.md](skillovi/Tamara1/SKILL.md)) | Kućni stil „Tamara1“: bordo i šampanjac, Cinzel Decorative, redovi koji lete iz kamere | **Nije korišćen u kolažu.** Ista napomena kao za Goran1 |

Napomena za `Goran1` i `Tamara1`: opisi u njima pominju `Documents\Video Editing\my-video` i HyperFrames alate. Taj folder nije deo ovog repozitorijuma.

### 1.2 Higgsfield skillovi

Instalirani 26. 12. 2026. komandom:

```
npx --yes skills add higgsfield-ai/skills -p -a claude-code -s '*' -y
```

Lock fajl: `skills-lock.json` u korenu repozitorijuma (kopija: [skripte/skills-lock.json](skripte/skills-lock.json)). Devet skillova je u `.claude/skills/higgsfield-*`.

| Skill | Za šta je | Korišćen u Snežnoj kraljici |
|---|---|---|
| `higgsfield-generate` | Generisanje slika, videa, 3D i zvuka preko Higgsfield-a. Podrazumevano GPT Image 2.6 za slike i Seedance 2.5 za video | **Da, ali samo kao CLI** (`higgsfield generate create`, `generate cost`). Klipove pušta `klip.py`. Podrazumevani model skilla (Seedance 2.5) je skup: 720p 35, 1080p 80 kredita za 5 s (vidi [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 3) |
| `higgsfield-faceless-video` | Video bez lica: objašnjavajući, dokumentarni ili pesme za decu | Ne. Radi na celom filmu, a mi koristimo kolaž |
| `higgsfield-video-explainer` | Zastareli ulaz za stari explainer tok | Ne |
| `higgsfield-brandkit` | Vizuelni identitet: paleta, logo, brošura | Ne |
| `higgsfield-product-photoshoot` | Foto proizvoda (studio, lifestyle, oglasi) | Ne |
| `higgsfield-marketplace-cards` | Kartice za marketplace | Ne |
| `higgsfield-soul-id` | Trening „Soul“ modela na licu osobe | **Ne, i ne treba** za stvarne ljude (pravilo 10 u [README.md](README.md)) |
| `higgsfield-youtube-thumbnail` | Naslovne za YouTube | Ne. Naslovne za Instagram pravimo u `naslovna.py` |
| `higgsfield-websites` | Sajtovi i aplikacije | Ne. Instalater ga je označio kao kritičan (zapis u [DNEVNIK.md](DNEVNIK.md), 26. 12.). Preporuka: ukloniti |

**Preporuka:** ostaviti `higgsfield-generate` i `kolaz-collage-video`, a ostale ukloniti iz `.claude/skills/`. Goran na to još nije odgovorio.

### 1.3 Ostali skillovi

U sesiji su dostupni i drugi skillovi, koje Claude Code prikazuje po grupama. Nisu korišćeni u ovim filmovima, pa su ovde samo nabrojani, da se zna da postoje.

- **HyperFrames:** `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `reverse-any-video`, `vox-explainer`, `style-sampling`. Alat za video iz HTML-a. Dolina jorgovana: Goran je poslao HyperFrames projekat v3 (zip). Iz njega su uzete sedam pozadina i muzika, a u zapisu nema poziva tog skilla (vidi [DNEVNIK.md](DNEVNIK.md), odeljak 3.1).
- **Motion grafika:** `motion-effects`, `motion-graphics-director`, `motion-prompt-writer`, `motion-brief-writer`, `motionmaxxing`, `launch-video`, `milestone-reveal`, `title-sequence-3d`, `camera-3d-captions`, `loop-cover`, `reel-export`, `newsletter-promo`, `model-showdown`, `reference-to-motion`, `animated-chart`, `apple-launch-film`, `apple-design`, `p5-paint-animation`.
- **Podrška:** `media-use`, `brand-intake`, `dataviz`, `image-link-resizer`, `github-image-sizing`, `last30days`.
- **Dizajn (`design:*`):** pristupačnost, kritika dizajna, predaja, sistem dizajna, istraživanje korisnika, UX tekst.
- **Dokumenti:** `docs`, `docx`, `pdf`, `pptx`, `xlsx`, `skill-creator`, `deep-research`.
- **Sistem:** `loop`, `schedule`, `simplify`, `code-review`, `security-review`, `ship`, `steward`, `update-config`, `keybindings-help`, `workflow-authoring`, `run`, `init`, `plugin-authoring`, `fewer-permission-prompts`, `claude-approvals`, `eval-builder`, `claude-api`.

Za pravljenje klipova i filmova iz ovog projekta koriste se `kolaz-collage-video` i `higgsfield-generate`. Stilovi `Goran1` i `Tamara1` su reference.

## 2. Trikovi

Svaki trik ima mesto gde je detaljno opisan. Ovde je sažetak.

### 2.1 Priča i naracija

- **Dužina teksta:** Snežna kraljica: naracija je 97 reči za film od 69,5 s. Svaka rečenica je kratka scena. Tajming ide prema snimku glasa, ne obrnuto.
- **Dugačak film, više slika:** kad naracija traje dva minuta, deset pozadina je malo (oko 11 s po kadru). Najduži pasusi dobijaju dodatne slike (Lazar i Milica).
- **Pauze u tekstu** (Lažni glas): 0,4 do 0,6 s između rečenica, 1,0 do 1,5 s između pasusa, 2 do 3 s posle „Prekini.“, 1 do 1,5 s na kraju.
- **Legenda pa ispravka:** kad nema potvrde za tvrdnju, ispričati je kao predanje, pa dodati ispravku.
- **Stvarni citat jače nosi priču** od izmišljenog. U „Miluni“ su citati iz reportaže Ljiljane Banićanin, iz 1971.
- **Izostavljaj nepotvrđeno:** kad nešto nema izvor, ne ide u tekst. Nadežda: poštanska marka i Medicinska škola u Zemunu.
- **Izmišljena priča na istinitoj pozadini** (Pismo): Vera i Pavle su izmišljeni, bombardovanje 6. aprila 1941. je istina. Opis to kaže otvoreno.
- **Opis objave nije dramatizovan.** Goran je tražio informativnu poruku o tome šta je video i šta treba uraditi. Prva rečenica kaže o čemu je reč, jer se vidi samo početak.

Vidi: [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md), odeljke 2 i 3; [DNEVNIK.md](DNEVNIK.md) po projektima.

### 2.2 Istraživanje

- **Tri paralelna istraživača** (istorijski izvori; predanje i epika; sporna pitanja), pa pisac izveštaja. Lazar i Milica: nijedan srednjovekovni izvor ne opisuje kako su se upoznali. U korenu repozitorijuma postoje folderi `reports/` i `research_notes/` za izveštaje i beleške.
- **Traži izvor pre naracije.** Kod Nadežde je tako otkrivena greška iz probe: slika „Valjevske bolnice“ je verovatno naslikana u Prizrenu 1913, a ne u Valjevu 1915.
- **Datumi se proveravaju kalendarom.** 6. april 1941. je bila nedelja; to je dalo naslov i obrt u „Pismu“.
- **Fotografija sa Wikimedia Commons:** proveriti licencu za svaku sliku. CC BY-SA traži navođenje autora i deljenje pod istim uslovima. Lazar i Milica: fotografija Ljubostinja nije korišćena, napravljena je ilustracija.

### 2.3 Slike (ChatGPT model preko servisa)

- **Model:** `gpt-image-2.6-sunburst`, veličina 1152x2048, `quality: high`.
- **Redosled servisa:** OpenAI prvo, APIMaster kad OpenAI ne može. Na dan 26. 12. OpenAI nije imao kredita, pa je sve išlo preko APIMaster-a.
- **Providnost:** likovi i predmeti su PNG sa providnom pozadinom, pozadine su neprovidne. Providnost se proverava na svetloj i tamnoj podlozi, jer model ume da nacrta šahovnicu umesto providnosti.
- **Referentni list pre svega:** prvo lice lika (dva prikaza cele figure, tri izraza), pa se svaka sledeća slika pravi uz priloženi list. Lice se tako ponavlja kroz više slika.
- **Redosled priloga je bitan:** prvo ono što je najvažnije (Pismo: prvo Vera, pa koverat).
- **Izmena postojeće slike:** kad je slika dobra a jedna stvar nije, šalje se kao prva referenca i traži se samo izmena: „Keep the first image exactly as it is: same composition, pose, face, costume. Change only …“. Tako su nastali parovi za početak i kraj klipa.
- **Jedna poza, više varijanti:** za svaki prizor po dve varijante (`-b`), bira se bolja (Jefimija). Isti lik okrenut u ogledalu daje još jednu pozu bez troška.
- **Predmeti sa više stavki:** latice, pisma, golubovi; u kodu se seku na pojedinačne isečke.
- **Izričito zabraniti tekst:** za predmete „no text, no symbols, no writing“. Pismo: na džakovima se pojavio natpis „MAIL“, pa su napravljeni novi, sa promptom koji traži platno bez teksta i simbola.
- **Mala proba pre velike serije:** jedan lik, jedna pozadina, jedan list. Pa tek onda serija (Pismo: 103 stavke, 8 odjednom).
- **Generator nikad ne prepisuje postojeću sliku** (`slike.py` pravi samo ono što fali ili ono što se traži po ID-ju). Loša se obriše, pa se pokrene samo njen ID.
- **Odbijanje sadržaja:** ako servis odbije nalog (greška 451), ne šalje se drugom servisu i ne preformuliše se da prođe. Menja se scena.
- **Ruke, šape, noge i rukavi se broje pre trošenja kredita.** Dve desne ruke i treća šapa u Snežnoj kraljici su promakli, a našao ih je Goran.
- **Mesto za naslov:** kompozicija se planira tako da naslov ne pređe preko važnog dela. Vidi [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md), odeljak 9.

Vidi: [PROMPTOVI-ZA-AI.md](PROMPTOVI-ZA-AI.md), odeljak 8, i [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 5.

### 2.4 Video iz Kling-a i Omni-ja

- **Jedan probni klip pre ostalih**, na najjednostavnijem kadru (10 kredita). Kod ponavljanja menja se jedna stvar.
- **Jedna radnja i jedan pokret kamere po klipu.**
- **Prompt opisuje šta se dešava posle početne slike.** Izgled se ne opisuje ponovo.
- **Kratka zabrana, ne dugačka lista.** Jedna rečenica o tome šta ostaje isto: „Her hands hold the bear still. The bear is a lifeless plush toy.“
- **Početna i krajnja slika za transformacije** (Kling 4.0): lice koje iz besa prelazi u suze. Tako kraj nije prepušten slučaju.
- **Pokret je na početku.** Bez uputstva sav pokret se desi u prvih sekundi. Pomaže „through the whole shot“ i „starting at once“.
- **Klip po klip, jedan po jedan.** Starter plan dozvoljava dva posla istovremeno. Snežna kraljica: devet klipova je pušteno po tri, pa su k08 i k09 odbijeni (`rate_limit_reached`) i nisu naplaćeni. `klip.py` radi sa jednim poslom.
- **Preskače klip koji već ima `.json` ili `.mp4`.** Za novi pokušaj pravi se novi unos sa novim imenom (`k02-b`), a stari klip ostaje za poređenje.
- **Omni (Google Flow) za kratke scene:** jedna slika, jedan prompt. Prvo probe u 360p, pa 1080p. Ruke se opisuju po strani slike i dobijaju stalne uloge („MUG HAND“, „ARROW HAND“), a ne „left/right hand“ (Strela i čaj).
- **Omni i AI video za Jefimiju nisu korišćeni:** Goran je tražio mnogo slika u kolažu, ne AI video.

Vidi: [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 4 i 7; [skripte/strela-flow/PROMPT-FLOW.md](skripte/strela-flow/PROMPT-FLOW.md) za Omni.

### 2.5 Glas

- **Odobrenje glasa pre slike.** Goran sluša ceo snimak. Uz snimak ide spisak mesta za proveru (vremena i reči).
- **Tri provere svakog snimka:** `lektor.py` (Gemini sluša uz tekst), `naslepo.py` (Gemini zapisuje bez teksta, pa se poredi reč po reč), `reci.py` (faster-whisper, vremena reči).
- **Provere ne hvataju akcenat.** Snežna kraljica: v1 je prošao lektor (10/10) i naslepo prepoznavanje (97/97), a Goranu se nije dopao izgovor „svetla u prozorima“. Njegovo slušanje je presudno.
- **Stil ide u `annotations`, ne u tekst.** Kad je uputstvo u tekstu, Gemini ga pročita naglas (Pismo: 10 s isečeno).
- **Snimci se razlikuju u interpunkciji.** Snežna kraljica: v1 sa tačkama, v6 i v7 sa zarezima. Ista naracija, drugačiji izgovor.
- **`isecak.py`:** iz svakog snimka iseče samo spornu rečenicu, da se uporede za nekoliko sekundi.
- **Reč koju glas loše izgovara** može da se zameni drugom ako nije presudna: „ljubičice“ → „cveće“ (Pismo).
- **Snimi više verzija, Goran bira.** Verzije se razlikuju po tempu i razgovetnosti.
- **Drugi glas za jednu ulogu:** u „Piše ti sin“ narator govori skoro sve, a Ružine kratke rečenice idu drugim, ženskim glasom (vidi [DNEVNIK.md](DNEVNIK.md), odeljak 3.12).
- **Greška u izgovoru koja je ostala:** „poši“ umesto „pošti“ u „Pismu“. Ispravka nije urađena. Pravilo: glas se odobrava pre slike.

Vidi: [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md), odeljak 6; [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 8.

### 2.6 Muzika

- **Gemini Lyria (`lyria-4`)** prima nalog sa uvodom (instrumenti, trajanje, „no vocals“) i redom po scenama sa vremenima.
- **Dve verzije, bira se po merenju.** Tihi početak se odseca.
- **Muzika 16 do 18 dB ispod glasa**, izmereno na stvarnom miksu. Merenje na glasu bez muzike daje pogrešnu cifru.
- **Ducking:** muzika se pod glasom spusti oko 9 dB sa mekim prelazom (`duck: {under: "vo", amount_db: -9, release: 0.8}`).
- **Tišina na vrhuncu:** Snežna kraljica: muzika skoro sasvim utihne na „Niko joj nikada ništa nije poklonio“ i vrati se na „Zagrlila ga je“.
- **Bez prava nema muzike.** Pismo: muzike nema, jer nije bilo numere sa sigurnim pravima.
- **Efekti su sintetisani u kodu:** tup udarac papira za traku, kucanje za natpise, blag zvon za orden, šum kad nešto nestane. U tihim scenama ih nema.

Vidi: [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 8 i 9; [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md), odeljak 7.

### 2.7 Miks i merenje zvuka

- **Cilj:** oko −15 LUFS, vrh ispod −1 dB. Glas se dovodi na oko −19 dB (RMS, mereno samo dok govori). Snežna kraljica: `volume=3.5dB,alimiter=limit=0.8` posle miksa.
- **Obrada gotovog fajla bez novog renderovanja slike:** `-c:v copy`, pa `alimiter` na zvuku (komanda je u [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 9).
- **Merenje:** `ebur128=peak=true` preko ffmpeg-a (komanda je u [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 10).
- **Pauza se ubacuje u glas, ne u muziku:** Snežna kraljica: 1,4 s tišine na 36,6 s, posle „plišani meda“.
- **Stišavanje na kraju** u poslednjih 1,3 s.

### 2.8 Montaža (kolaž)

- **Kad izgleda loše, prvo se pogleda tabla kadrova** (`tabla.py`, `pregled.py`), pa tek onda render.
- **Draft pa final:** `kolaz render --draft` (pola veličine, brzo), zatim `kolaz render`.
- **Scenario se generiše skriptom iz jedne tabele.** Svaka izmena je jedna promena u tabeli.
- **Pozadina koja se pomera u vertikalnom kadru:** `fit: cover`. Pomeraj najviše 0,5 jedinica po sceni, različite brzine (Dolina jorgovana, v3).
- **Lik isečen na struku:** donja ivica PNG-a van kadra. Dolina jorgovana: visina 3,4, centar −0,15.
- **Za isečene PNG likove `edge: false`** (bez papirne ivice).
- **Promena scene** kad se menja rečenica ili posle 5 do 6 s, sa mekim prelazom (Dolina jorgovana: „Da ne bude brzo i odsečno.“).
- **Natpis ne sme preko krune:** Dolina jorgovana: naslov na vrhu kadra prekrivao je krunu, pa je spušten na dno.
- **Reč po reč:** reč ulazi kad se izgovori (`drop_in` oko 0,26 s), a stara fraza nestaje za 0,14 s (Lažni glas).
- **Ključne reči na obojenim podlogama:** crvena traka za udarac, plava za sneg i led (Snežna kraljica), oker za svetle momente.
- **Brojač (cifre):** sloj vidljiv jedan kadar mora da se meri u svakom kadru, inače cifra bude mutna. Popravljeno u `core/evaluate.py` (`step = 1`).
- **Tekst bez zamućenja:** `dof.aperture: 0`. Podrazumevana dubinska oštrina je mutila tekst.
- **Trzaj kamere** na udarnu reč: zum 1,04 do 1,08 i mali nagib (Pismo).
- **Kamera ide kroz slojeve** (`z`), pa jedna slika daje prostor. Paralaksa je stvarna.
- **Natpisi preko lica:** pomeri kameru, smanji zum ili stavi tekst na traku.

Vidi: [PRODUKCIJA.md](PRODUKCIJA.md) poglavlja 4 do 11 i 13; [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 10.

### 2.9 Provere

- **Provera na svakih 0,2 s** (`provera.py`, Pismo): lice van kadra, lice pokriveno tekstom, tekst preblizu ivici, tekst iznad y = 190 px. Lažna uzbuna: „DONJA IVICA“ kod figure cele visine su stopala.
- **Pregled u tri koraka:** tabla iz scenarija, automatska provera, tabla iz gotovog MP4.
- **Gotov fajl** (`gotovo.py`, Pismo): crni i zamrznuti kadrovi (`blackdetect` i `freezedetect`), glasnoća, tišina.
- **Prepoznavanje naslepo na zvuku gotovog videa**, ne na snimku glasa. Snežna kraljica: 97 od 97 reči.
- **Tabla iz gotovog MP4** je hvatala zalutalo „I“ u Snežnoj kraljici. Treću šapu je našao Goran.
- **Izveštaj razdvaja:** šta je izmereno, šta je pregledano, šta nije moguće proveriti. Pravilo je u [PRODUKCIJA.md](PRODUKCIJA.md), odeljak 14.
- **Provera koja javlja ponavljanje** (`VARIETY_ADJACENT`) je namerna kad ukras i lik nisu isti. Proveri da nije stvarna greška.

### 2.10 Naslovna, stori i opis

- **Naslovna je nova slika, nije kadar iz videa.** Goran je tražio „drugačiji od scena iz klipa“.
- **Dve zamisli, pa se porede kao sličica na profilu** (`build/naslovne-uporedo.jpg`). Odluka je Goranova.
- **Naslov u dva reda**, beli i zlatni preliv (Snežna kraljica, naslovna A).
- **Pregled sa ucrtanim poljima Instagrama** (`build/naslovna.jpg`).
- **Stori od druge slike:** isti stil kao naslovna (`stori.py`). Ispod teksta ostaje prazno mesto za nalepnicu.
- **Opis objave:** prva rečenica kaže o čemu je video, priča u kratkim pasusima, poziv na komentar, napomena da je priča izmišljena (ako jeste) i da su AI alati korišćeni, do 7 heštegova.
- **Heštezi:** „knez“ i „kneginja“ su stvarne titule i koriste se za Lazara i Milicu.

Vidi: [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md), odeljak 9.

### 2.11 Podešavanje i servisi

- **Ključevi u `.env`** u korenu repozitorijuma. Nikad ne ispisivati, ne slati u chat, ne komitovati. Vidi [PODESAVANJE.md](PODESAVANJE.md), odeljak 4.
- **Krediti:** `higgsfield generate cost` računa cenu i ne troši kredite. Proveri je pre svakog novog modela.
- **Cena po modelu** (5 s, 9:16): [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 3.
- **Starter plan:** najviše dva posla odjednom.
- **Stanje kredita:** 20,75 od 157 posle Snežne kraljice. Proverava se komandom `higgsfield account`.
- **Dve kopije kolaza:** `python -m kolaz` iz korena repozitorijuma, ili `PYTHONPATH`. Vidi [PODESAVANJE.md](PODESAVANJE.md), odeljak 3.
- **Git:** samo na zahtev; VS Code git sync je isključen.

### 2.12 Rad sa fajlovima i izveštavanje

- **Originali se ne diraju.** Zip se raspakuje u nov prazan folder; kopije i izmene idu u folder projekta. Fotografije u `izvor/` ostaju kakve su stigle.
- **Pre brisanja pogledati šta se briše.** Stare verzije se čuvaju, npr. `snezna-kraljica-v1.mp4` u `build/`.
- **Folder `build/`** je radni: kontrolne slike, table, stare verzije.
- **Pitanje „koja verzija je bolja?“** dobija preporuku sa razlozima. Odluka je Goranova.
- **Projekti žive u `projekti/<ime>/`.** Ništa novo u koren repozitorijuma.

## 3. Brzi izbor alata po zadatku

| Zadatak | Alat |
|---|---|
| Kolaž video od slika i zvuka | `kolaz` (CLI, `validate`, `still`, `sheet`, `render`) + skripta projekta |
| AI video klipovi | `higgsfield` CLI + `klip.py` |
| Slike sa providnošću | `slike.py` (OpenAI pa APIMaster) |
| Glas | `glas.py` (Gemini TTS) + `lektor.py`, `naslepo.py`, `reci.py` |
| Muzika | `muzika.py` (Gemini Lyria) + `sredi.py` |
| Miks zvuka | `audio/miks.py` |
| Montaža za Snežnu kraljicu i slične | `montaza.py` (OpenCV, optički tok) |
| Naslovna i stori | `naslovna.py`, `stori.py` |
| Nalog za drugi AI servis | [PROMPTOVI-ZA-AI.md](PROMPTOVI-ZA-AI.md) |
| Provera gotovog fajla | `ffprobe`, `ebur128`, `blackdetect`, `freezedetect`, `gotovo.py` |
