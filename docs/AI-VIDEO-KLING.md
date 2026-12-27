# Film od AI video klipova (Higgsfield i Kling)

Kako se pravi klip u kome se likovi stvarno kreću: slike iz ChatGPT modela, video iz Klinga preko Higgsfield-a, glas i
muzika iz Gemini servisa, montaža sopstvenom Python skriptom. Nastalo na bajci „Snežna kraljica“, 26. 12. 2026.

- Sve skripte iz ovog uputstva su u [skripte/snezna-kraljica/](skripte/snezna-kraljica/). Za novi film kopiraj taj folder u `projekti/<ime>/`.
- Šta se tačno dešavalo, kojim redom i koliko je koštalo: [DNEVNIK.md](DNEVNIK.md), odeljak „Snežna kraljica“.
- Instalacija na novom računaru: [PODESAVANJE.md](PODESAVANJE.md).
- Opšta pravila za priču, glas, muziku, naslovnu i opis: [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md).

---

## 1. Kada ovaj tok, a kada kolaž

| | Kolaž od slika (alat kolaz) | AI video klipovi (ovaj tok) |
|---|---|---|
| Za šta | Istinite priče, ličnosti, explaineri, ljubavne priče | Bajke i izmišljene priče sa izmišljenim likovima |
| Pokret | Kamera i slojevi nad nepomičnim slikama | Likovi se stvarno kreću |
| Šta se plaća | Slike | Slike i Higgsfield krediti, 10 do 19 po klipu od 5 s |
| Rizik | Mali, sve se vidi pre rendera | Greške u anatomiji i nepredvidiv pokret, pa ponavljanja |
| Slika u sekundi | 30 | 24, jer Kling tako pravi klipove |
| Stvarne osobe | Samo prave fotografije | Ne oživljavaju se (predlog pravila, u skladu sa pravilom za prave fotografije u kolažu). |

**Podrazumevani način je i dalje kolaž od mnogo slika.** Goran je 25. 12. prekinuo pokušaj sa AI videom na filmu o
Jefimiji („Radimo video kao i ranije od mnoštva slika koje je napravio Chatgpt“). Ovaj tok se koristi kad ga on izričito
traži, kao 26. 12. za zaseban klip na novu temu, da se potroše Higgsfield krediti.

## 2. Tok rada i mesta gde se čeka odobrenje

1. **Priča i spisak kadrova.** Tekst naracije i tabela kadrova (šta se vidi, koji model). Ostavi kredite za ponavljanja:
   Goran je tražio najviše 10 klipova, „jer ćemo sigurno imati neke koje ćemo morati da ponovimo“.
2. **Referentni listovi likova i predmeta** (ChatGPT model za slike).
3. **Nekoliko probnih početnih slika.** → *Goran gleda izgled i odobrava.*
4. **Jedan probni klip** na najjednostavnijem kadru (10 kredita). → *Goran ga pusti i odobrava.*
5. **Ostale slike**, pa **uvećana provera ruku, šapa i nogu** na svakoj (odeljak 6).
6. **Ostali klipovi**, jedan po jedan. Svaki se pregleda na tabli kadrova.
7. **Ponavljanja** samo za ono što stvarno ne valja, sa promenom jedne stvari.
8. **Tekst naracije.** → *Odobrenje teksta.* Zatim **glas u 3 verzije.** → *Goran presluša i bira.*
9. **Muzika u 2 verzije** i probni miks sa glasom. → *Goran presluša.*
10. **Montaža:** raspored kadrova prema glasu, natpisi, miks. **Tabla sa natpisima** se pokaže pre rendera.
11. **Render i provera gotovog fajla.** → *Goran gleda ceo video sa zvukom.*
12. **Naslovna, stori i tekst objave.**

Slike i glas ne troše Higgsfield kredite, pa idu pre klipova. Kredit se troši tek kad je početna slika odobrena i pregledana.

## 3. Higgsfield

### Podešavanje

```
npm i -g @higgsfield/cli            # paket objavljuje Higgsfield tim; daje komande higgsfield, higgs, hf
higgsfield auth login               # otvara browser, prijava se radi tamo
higgsfield workspace list           # prepiši ID radnog prostora
higgsfield workspace set <ID>       # bez ovoga svaka komanda javlja "No workspace selected"
higgsfield account status           # plan i broj kredita
npx --yes skills add higgsfield-ai/skills -p -a claude-code -s '*' -y    # 9 skillova u .claude/skills/ projekta
```

Token od prijave se nikad ne ispisuje. Skillove instalater označava kao rizične, a `higgsfield-websites` kao kritičan, jer
rade sa punim pristupom računaru. Za klipove je dovoljan `higgsfield-generate`, ostali mogu da se uklone.

### Modeli i cene (izmereno 26. 12. 2026, starter plan, 9:16)

`higgsfield generate cost <model> ...` računa cenu i **ne troši kredite**. Proveri je pre svakog novog modela.

| Model | 5 s | 8 s | 10 s | Napomena |
|---|---|---|---|---|
| Seedance 2.0 Mini | 5 | | | nije probano u ovom filmu |
| Kling 4.0 Flash | 7,5 | | | nije probano u ovom filmu |
| **Kling 3.0 Turbo, 1080p (`kling3_0_turbo`)** | **10** | 16 | 20 | prima samo jednu početnu sliku |
| **Kling 4.0, 1080p (`kling4_0`)** | **18,75** | 30 | 37,5 | početna i krajnja slika, do 10 slika ukupno |
| Seedance 2.5, 720p | 35 | | | podrazumevani model u Higgsfield skillu, skup |
| Seedance 2.5, 1080p | 80 | | | |
| Veo 3.1 Lite | | 12 | | nije probano u ovom filmu |

Slika u modelu GPT Image 2.6 na Higgsfield-u košta 0,75 kredita. Mi slike pravimo preko svog ključa (odeljak 5), pa ne troše kredite.

Spisak modela: `higgsfield model list --video` (navedeno u pomoći CLI-ja). Imena `kling3_0_turbo` i `kling4_0` potvrđena su u skripti `klip.py`; ostala imena proveriti u spisku pre upotrebe.

### Ograničenja koja smo sreli

- **Starter plan pušta najviše 2 posla istovremeno.** Treći se odbija greškom `rate_limit_reached`, `concurrent_jobs_limit: 2`
  i ne naplaćuje se. Zato skripta pušta klipove jedan po jedan.
- Kling 3.0 Turbo prima samo početnu sliku. Referentni list lika mu se ne šalje.
- Kling 4.0 za sliku u video traži `--mode image-to-video`.
- Klip stiže kao 1080x1920, 24 slike u sekundi, 5,04 s, sa zvučnom trakom koju je Kling sam napravio.
- Pravljenje jednog klipa traje oko 3 do 5 minuta.

### Komanda za jedan klip

```
higgsfield generate create kling3_0_turbo --start-image img/k06.png --aspect_ratio 9:16 --resolution 1080p \
  --duration 5 --prompt "..." --wait --wait-timeout 25m --json > klipovi/k06.json

higgsfield generate create kling4_0 --mode image-to-video --start-image img/k08-a.png --end-image img/k08-b.png \
  --aspect_ratio 9:16 --resolution 1080p --duration 5 --prompt "..." --wait --wait-timeout 25m --json
```

Putanja do lokalne slike se sama otprema. U JSON odgovoru je adresa gotovog `.mp4` fajla, koji se odmah preuzima, jer adrese mogu da isteknu.

### Skripta `klip.py`

`python klip.py k01 k02 ...` čita `klipovi.json` i za svaki klip šalje posao, čuva odgovor u `klipovi/<id>.json` i preuzima `klipovi/<id>.mp4`.

- **Nikad sama ne ponavlja neuspeo posao,** da se krediti ne troše bez znanja.
- **Preskače klip koji već ima `.json` ili `.mp4`.** Za novi pokušaj se pravi novi unos sa novim imenom (`k02-b`), a stari klip ostaje za poređenje.
  Ako je posao odbijen pre naplate (ograničenje broja poslova), obriši prazan `.json`, pa pokreni ponovo.
- Radi sa jednim poslom odjednom (`ThreadPoolExecutor(1)`).
- Zajednički kraj svakog prompta je u polju `zajedno` (odeljak 7).

```json
"k08": {"slika": "k08-a", "kraj": "k08-b", "model": "kling4_0", "prompt": "..."}
```

`slika` je početna slika iz `img/`, `kraj` je krajnja (samo Kling 4.0), a `model` se izostavlja za Kling 3.0 Turbo.

## 4. Pravila za Kling

Nijedan izvor koji smo našli ne meri koji način pravi najmanje grešaka. Ovo je spoj zvaničnih uputstava i onoga što se
nama potvrdilo na 11 klipova.

1. **Prvo slika, pa video.** Izgled se određuje u slici, gde je ispravka jeftina. Referentni listovi služe da ChatGPT
   napravi tačan početni kadar.
2. **Jedna radnja i jedan pokret kamere po klipu.** Tako savetuje
   [Higgsfield za Kling 3.0](https://higgsfield.ai/blog/Kling-3.0-is-on-Higgsfield-User-Guide-AI-Video-Generation).
3. **Prompt opisuje šta se dešava posle početne slike,** jer je slika
   [sidro za izgled](https://blog.fal.ai/kling-3-0-prompting-guide). Izgled se ne opisuje ponovo.
4. **Bez dugih spiskova zabrana.** prema sažetku uputstva za Kling 4.0 ([izvor](https://kling.ai/quickstart/kling-4-model-user-guide); doslovne formulacije nisu sačuvane) dugi spiskovi zabrana
   mogu da povećaju broj grešaka. Jedna kratka rečenica o tome šta ostaje isto je dovoljna.
5. **Promena se radi sa početnom i krajnjom slikom** (Kling 4.0). Lice koje iz besa prelazi u suze i ograda koja se
   pretvara u led uspeli su kao klipovi iz prvog pokušaja, jer kraj nije prepušten sreći.
6. **Klip po klip.** Prvo jedan probni, pa ostali. Kod ponavljanja se menja samo jedna stvar.

Šta smo još naučili:

- **Bez posebnog uputstva, sav pokret se desi u prve 1 do 2 sekunde,** a ostatak klipa skoro miruje. Pomaže da u promptu
  piše „through the whole shot“ i „starting at once“.
- **Približavanje kamere odseče vrh visoke krune.** Kod likova sa visokim oglavljem kamera je „static“ ili se jedva pomera.
- **Ono što treba da miruje mora da piše:** „Her hands hold the bear still“, „The box stays closed“, „The bear is a lifeless plush toy“.
  Bez poslednje rečenice igračka može da oživi.
- **Lik često uradi suprotno od tražene sitne geste.** Kraljica je spustila glavu umesto da podigne bradu. Važnu emociju
  zato nosi poseban kadar, a ne sitan pokret u širem kadru.
- **Mnogo lica u kadru je rizik.** Gomila je zamenjena sa četvoro jasno razdvojenih ljudi.
- **Životinje u trku su uspele** kad je u slici pisalo „clearly separated bodies, correct anatomy, each with four legs“.
- **Kling sam pravi zvuk.** Gemini je opisao zvuk klipova: bez govora i muzike. U promptu stoji „No subtitles, no music“.
  Zvuci su upotrebljivi kao tihi efekti (odeljak 9).
- **Najmirniji klipovi** (dečak koji prilazi, ljuljanje kolevke) imaju vrlo malo pokreta i pored uputstva. U montaži
  se spasavaju sečenjem na više kadrova i blagim zumom.

## 5. Slike za početne kadrove

Skripta `slike.py` i spisak `slike.json` su isti kao u projektima u kolažu, sa dve dopune: svaka slika ima svoje polje
`quality`, a referenca može da bude i ranije napravljena slika iz `img/`, ne samo list iz `ref/`.

- Model `gpt-image-2.6-sunburst`, veličina **1152x2048**, `quality: "high"`. Vreme po slici nije zabeleženo za ovaj film; u drugim projektima bilo je 14 do 32 s, a jednom 93 s.
- Redosled servisa: prvo OpenAI, a APIMaster kad OpenAI ne može. Na dan 26. 12. OpenAI nalog nije imao kredita
  (greška 429 `credit_balance_exhausted`), pa je sve išlo preko APIMaster-a.
- `python slike.py --provera` proverava ključeve i ne troši ništa. `python slike.py k01 k03` pravi samo navedene slike.
  Postojeća slika se nikad ne prepisuje, pa nova varijanta dobija novo ime (`k01-b`).

### Stil, napisan jednom

Blok stila se lepi ispred svakog prompta. Za ovaj film:

```
Vertical 9:16 film still, photorealistic, live-action Slavic winter fairy tale shot on vintage 35mm stock: real practical
costumes and sets, soft film grain, gentle halation on highlights, deep night blacks, blue moonlight on snow. Cold blue and
silver palette; the only warm colours are the ones named below. Keep every character exactly as in the reference sheets:
same face, same costume, same headdress. Anatomically correct hands. No text, no watermark, no borders.
```

**Boja nosi priču:** sve je plavo i srebrno, a tople su samo stvari koje nešto znače (dečakov crveni kaput, poklon, meda,
na kraju svetlo oko kolevke).

### Referentni listovi

Tri lista: kraljica, dečak, meda sa poklonom. U promptu lista piše i raspored („on the left two full-body views, front
and back; on the right three head close-ups: neutral and haughty, furious, astonished with tearful eyes“). Izrazi lica na
listu su baš oni koji će trebati u filmu.

Uzor za stil je bio tuđi Instagram video. Iz njega se uzima samo utisak (stara filmska bajka, kokošnici sa biserima,
brokat i krzno), a likovi i boje su naši.

### Izmena postojeće slike

Kad slika valja, a jedna stvar ne, šalje se ta slika kao prva referenca i traži se samo izmena:

```
Keep the first image exactly as it is: same composition, pose, face, costume, village, light. Change only two things:
the queen's hair, visible beside her face and neck, is long straight silver-white hair, and all house windows are dark
and frosted over, with no warm light.
```

Ovako su nastali i **parovi za početak i kraj klipa**: krajnja slika je početna sa jednom izmenom („Change only the
queen's facial expression“, „Change only this: everything she commands is now frozen“). Kadar je tada skoro isti, pa Kling
između dve slike pravi samo traženu promenu.

### Kad servis odbije sliku

Kraljica koja zamahom ruke ledi kuću odbijena je greškom 451. Odbijen prompt se ne šalje drugom servisu i ne
preformuliše se da prođe. Promenjena je scena: led se širi od njenog dodira po ogradi. Ispalo je bolje od prve zamisli.

## 6. Provera slika i klipova pre trošenja kredita

Dve greške u ovom filmu našao je Goran, a ne provera: **dve desne ruke** na slici 2 i **treća šapa** mede u klipu 9.
Od tada važi:

- **Na svakoj slici se uvećano gledaju ruke, šape, noge i rukavi i broje se.** Koliko šaka, iz kog rukava koja izlazi,
  koliko udova ima igračka ili životinja. Mala sličica to sakrije.
- Ako u kadru ne treba druga ruka, to se piše izričito: „exactly ONE hand is visible in the whole picture... no second
  hand, no second sleeve opening, nothing hanging below the sleeve“.
- **Isto se gleda i u klipu,** jer Kling može da doda ud koji na slici nije postojao ili da pokretom otkrije grešku.
- Asistent vidi samo izvučene kadrove, ne i pokret. To se kaže uz svaki klip, a Goran pusti svaki klip pre montaže.

Komande koje koristimo (Git Bash, iz foldera projekta):

```
# tabla od 8 kadrova iz klipa
ffmpeg -v error -y -i klipovi/k06.mp4 -vf "fps=8/5,scale=480:-2,tile=4x2" -frames:v 1 -q:v 3 build/k06-tabla.jpg
# samo gornji deo kadra (lica), po jedna slika u sekundi
ffmpeg -v error -y -i klipovi/k06.mp4 -vf "fps=1,crop=iw:ih*0.55:0:0,scale=640:-2,tile=3x2" -frames:v 1 build/k06-lica.jpg
# uvećan isečak oko ruke kroz ceo klip
ffmpeg -v error -y -i klipovi/k02-b.mp4 -vf "fps=8/5,crop=700:560:380:860,scale=600:-2,tile=4x2" -frames:v 1 build/k02-b-ruka.jpg
# uvećane ruke sa više slika odjednom
ffmpeg -v error -y -i img/k10.png -i img/k09.png -filter_complex \
  "[0]crop=900:700:0:850[a];[1]crop=900:700:252:1150[b];[a][b]hstack" build/ruke.jpg
```

## 7. Prompt za klip

Redosled: **radnja → šta miruje → kamera**, pa zajednički završetak.

```
The Snow Queen glares at the teddy bear in her hands with cold anger. She freezes. Slowly the anger melts from her face:
her brows relax and lift, her lips part in astonishment, her eyes fill with tears and one tear appears. Subtle,
restrained, realistic acting. Her hands hold the bear still. Light snow falls. Camera: static.
```

Zajednički završetak (polje `zajedno` u `klipovi.json`), isti za sve klipove:

```
One continuous shot, no cuts. Faces, costumes, the pearl headdress and the background stay as in the first frame.
Vintage 35mm fairy-tale film look. No subtitles, no music.
```

Još dva primera koja su uspela iz prve:

```
The horse, the stag and the fox gallop toward the camera through deep snow through the whole shot, natural running
gaits, snow spraying, mane flying. The fox runs past the camera at the lower left. Behind them the wall of ice and
frost mist rolls forward and covers the trees. Camera: moves backward in front of the animals.
```

```
Ice spreads from the Snow Queen's hand through the whole shot, starting at once: first the fence post turns to clear ice
from the top down, then the ice runs along the fence board by board into the distance, then climbs over the walls of
the house, and the three warm windows go dark one after another. The fir tree turns white with frost. The queen stands
still with her hand on the post, cold and satisfied, her pearls swaying slightly. Only one of her hands is visible.
Camera: static.
```

Deset promptova je u [klipovi.json](skripte/snezna-kraljica/klipovi.json), a jedanaesti, za probni klip k06, u `klipovi/k06.json` u projektu (i u [DNEVNIK.md](DNEVNIK.md)).

## 8. Glas i muzika

Opšta pravila su u [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md), odeljci 6 i 7. Ovde je ono što je novo.

**Glas** (`audio/glas.py`, Gemini `gemini-3.8-flash-tts`, glas Charon):

- Stil za bajku, u polju `annotations`:
  `warm winter fairy-tale storyteller, restrained emotion, slow unhurried pace, very clear and careful Serbian articulation, every word and every word ending fully pronounced, no swallowed consonants, meaningful pauses between paragraphs; dark and mysterious at the beginning, cold and haughty on the single word Meni, hushed surprise at the teddy bear, then very tender and quiet until the end`
- `python glas.py v1.wav` snima `naracija.txt`, a `python glas.py v6.wav naracija-zarezi.txt` drugi tekst. Postojeći snimak se ne prepisuje.
- Tri provere svakog snimka: `lektor.py` (Gemini sluša uz tekst), `naslepo.py` (Gemini zapisuje bez teksta, pa se poredi
  reč po reč) i `reci.py` (vremena reči, faster-whisper).
- **Provere hvataju pogrešne i progutane reči, ali ne i neprirodan akcenat.** Sva tri prva snimka su dobila ocenu 10/10,
  a Goranu se nije dopalo kako glas izgovara „svetla u prozorima“. Njegovo slušanje je presudno.
- Kad jedna fraza ne valja: snimi 4 nova cela snimka. U dva ostavi tačke („Ograde. Kuće. Svetla u prozorima.“), u dva
  stavi zareze, jer glas tada frazu često izgovori prirodnije. U stil dodaj rečenicu baš o toj frazi.
- `isecak.py` iz svakog snimka iseče samo spornu rečenicu, da se uporede za nekoliko sekundi umesto slušanja celog minuta.
- Snimak sa zamenjenim redom reči („čak i je vetar“) otpada odmah.

**Muzika** (`audio/muzika.py`, Gemini `lyria-4`):

- Nalog ima uvod (instrumenti, motiv, tonalitet, trajanje) i jedan red po delu priče sa vremenima. Vremena se uzimaju
  iz snimka v1 posle ubacivanja tišine (v4 ima skoro iste razmake). Ceo nalog je u dnevniku.
- Model vrati i opis onoga što je napravio, sa delovima po vremenu. Sačuvaj ga (`m1.log`).
- Dve verzije. Prva je imala 0,59 s tišine i pretih početak, druga 5,17 s tišine na početku i gasila se pod
  poslednjom rečenicom. Izabrana je prva: tišina je odsečena, a prvih 5 sekundi pojačano za 9 do 12 dB.
- `audio/sredi.py` pravi probni miks sa glasom i ispisuje koliko je glas iznad muzike po delovima.

## 9. Miks (`audio/miks.py`)

Pravi `audio/miks.wav`, koji montaža ugrađuje u video. Redom:

1. **Glas:** u odobreni snimak se posle vrhunca („plišani meda“) ubacuje tišina. Ovde 1,4 s na 36,6 s, pa je pauza
   ukupno oko 2,2 s. Glas se dovodi na oko −19 dB (RMS, mereno samo dok govori).
2. **Muzika:** odseče se tišina sa početka, tih početak se pojača, pa se muzika spušta za 8 dB dok glas govori, sa
   mekim prelazom. Zatim se ceo nivo podešava tako da je muzika **17 dB ispod glasa**.
3. **Merenje po delovima od 6 sekundi.** Gde je razlika ispod 16 dB, muzika se na tom mestu dodatno spušta (ovde za 2
   do 4,5 dB na tri mesta). Posle popravke: 15,9 do 29,5 dB.
4. **Zvuci iz Kling klipova kao efekti:** svaki klip na −32 do −40 dB, sa ulazom i izlazom od 0,05 s i odsečenim
   vrhovima. Samo do pojave mede. Od vrhunca do kraja efekata nema.
5. **Kraj:** stišavanje u poslednjih 1,3 s. Zatim `volume=3.5dB,alimiter=limit=0.8`.

Rezultat: **−14,7 LUFS, vrh −0,9 dBFS**. Prvi pokušaj je bio −13,9 LUFS pa je stišan.

## 10. Montaža (`montaza.py`)

Kolaž ne ume da prikaže video kao sloj, pa je montaža posebna skripta (OpenCV, Pillow, ffmpeg). Iz foldera projekta:

```
P="../../.venv/Scripts/python.exe -X utf8 montaza.py"
$P kadrovi                       # iseče i obradi svaki kadar u build/kadrovi/ (pamti gotove po hešu)
$P pregled 2.4 6 9.8 21 36.8     # tabla sa natpisima u zadatim sekundama -> build/pregled.jpg
../../.venv/Scripts/python.exe -X utf8 audio/miks.py      # zvuk; pokreće se iz foldera projekta
$P video                         # gotov film -> out/<ime>.mp4
```

### Spisak kadrova `S`

Svaki red: **početak u videu, klip, od koje sekunde klipa, brzina, isečak na početku, isečak na kraju, pretapanje**.
Isečak je `(x centra, y centra, zum)` u pikselima izvornog klipa, a `Z = (540, 960, 1.0)` je ceo kadar.

```python
(34.0, "k08", 0,    .75, Z, Z, 0),                                  # ceo kadar, usporeno na 75 %
(38.42,"k08", 2.75, .55, (528,805,1.4), (528,760,1.55), 0),         # isti klip od 2,75 s, krupno lice, sporo približavanje
(42.4, "k09", 0,    .8,  (447,880,1.22), (503,880,1.28), .5),       # pretapanje od 0,5 s pre početka
```

Kako se od 10 klipova (50 s) dobije 69,5 s filma, bez novih kredita:

- **Svaki klip se seče na 2 do 5 kadrova:** ceo kadar, pa krupni plan iz kasnijeg dela istog klipa (lice, ruke, poklon).
  Tako se dobija i brz ritam, sa rezom na 1 do 3 sekunde u prvoj polovini.
- **Usporavanje nežnih kadrova** na 0,44 do 0,95. Međuslike se računaju optičkim tokom (OpenCV DIS), pa pokret ostaje gladak.
- **Spor zum unutar kadra** (isečak na kraju je malo bliži nego na početku).
- **Povratak ranijih kadrova na kraju:** uz „da im neko priđe“ vraća se dečak sa poklonom, pa kolevka.
- Isečak sa zumom većim od 1,25 se blago izoštrava.
- **Šest pretapanja od 0,4 do 0,6 s,** sva posle pojave mede. Do nje su svi rezovi tvrdi.
- Slika se zatamni u poslednjih 0,9 s.

Ako usporen kadar traži više slika nego što klip ima, skripta ispiše „PREKO KRAJA KLIPA n“. Tada bi se slika na kraju
kadra zamrzla, pa se brzina smanji ili se kadar počne ranije.

### Natpisi `N`

Svaki red: **kraj fraze, redovi**. U redu je svaka reč sa vremenom iz snimka glasa: `REČ@vreme`, a posle `|` ide stil.

```python
(21.3, ["SAMO@18.1 JEDAN@18.48 DEČAK@18.98", "NIJE@19.56 POBEGAO|r@20.18"]),
```

- Vremena su iz `v4.words.json`. Skripta sama dodaje ubačenu tišinu svemu posle reza (`REZ`, `TIS`).
- Roboto Black, velika slova. Veličina se sama smanjuje dok najduži red ne stane u 940 px, a najviše je 118 px.
- Stilovi: bez oznake belo, `z` zlatno (meda, nežnost), `l` ledeno plavo (kraljica, led), `r` crvena iskošena traka
  (POBEGAO, POKLON, POCEPALA, PRIĐE), `p` plava traka (LED, „MENI?“).
- Reč uđe za 0,14 s uz mali pad od 22 px. Fraza nestane u zadatom trenutku, pre sledeće.
- **Od pojave mede nema traka** do poslednje reči PRIĐE, koja je na crvenoj traci.
- **Tekst je u donjem delu kadra** (donja linija na 1590 px), sa blagim zatamnjenjem ispod. U ovom filmu su lica i krune
  u gornjem delu, pa bi tekst gore išao preko njih. Ostaje iznad mesta gde Instagram stavlja ime i opis.
- Posle table uvek proveri: zalutalu reč iz prethodne fraze, presitan tekst u dugim redovima i natpis preko lica.

### Provera gotovog fajla

```
ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,duration:format=duration,size out/film.mp4
ffmpeg -hide_banner -nostats -i out/film.mp4 -vn -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E '^ +(I|Peak):'
ffmpeg -hide_banner -nostats -i out/film.mp4 -an -vf "scale=540:-2,blackdetect=d=0.1,freezedetect=n=-55dB:d=0.3" -f null - 2>&1 | grep -oE '(freeze_[a-z]+|black_[a-z]+): ?[0-9.]+'
ffmpeg -v error -y -i out/film.mp4 -vn -ac 1 -ar 24000 audio/provera.wav && python audio/naslepo.py audio/provera.wav
```

- Slika i zvuk moraju da budu iste dužine. Format: h264, yuv420p, 1080x1920, 24 fps, AAC.
- Prepoznavanje naslepo se pušta i na zvuku **gotovog videa**: sve reči moraju da se čuju i kroz muziku.
- Pregledaju se kadrovi oko svakog pretapanja i poslednja sekunda.
- U izveštaju se odvojeno kaže šta je izmereno, šta je pogledano na kadrovima i šta asistent ne može da proceni (pokret, zvuk na uvo).

## 11. Popravka greške bez novih kredita

Treća šapa mede u klipu 9 rešena je **isečkom**, bez novog klipa i bez prekrivanja:

1. Iz klipa se izvuče desetak kadrova i na uvećanom delu se nacrta mreža sa koordinatama, da se vidi gde je greška kroz ceo klip.
2. Isečak se pomeri i zumira tako da greška ostane van kadra. Ovde: prvi kadar sa celog kadra na zum 1,22 do 1,28,
   drugi sa 1,2 na 1,6, kao krupni plan dva lica.
3. Menjaju se samo ta dva reda u `S`. Skripta ponovo obradi samo njih.
4. Na gotovom videu se taj deo gleda kao tabla, 3 kadra u sekundi, isečeno na stranu gde je bila greška.
5. Zvuk se ne dira. Poređenje heša zvučne trake pre i posle potvrđuje da je isti.
6. Stara verzija videa se pre toga sačuva pod drugim imenom.

Cena: gubi se deo kadra (ovde vrh krune). Ako bi isečak pokvario kadar, tek tada se razmišlja o novom klipu ili prekrivanju.

## 12. Naslovna, stori i opis

- **Naslovna je nova slika, ne kadar iz videa.** Goran je tražio da bude „drugačiji od scena iz klipa“ i napravljen u ChatGPT modelu.
- Naprave se **dve zamisli**, pa se porede i kao sličica na profilu. Goran nije izabrao jednu. Asistent je za naslovnu preporučio onu sa krupnim licem, toplom bojom i
  pitanjem (šta je u kutiji), a ona koja bolje priča priču, ali je tamna i sa sitnim likom, iskorišćena je za **stori**, po Goranovom zahtevu.
- U promptu se zadaje i kompozicija u procentima visine: gde je lice, gde je vrh kutije, koliko je donji deo miran i taman
  za naslov. Ako prvi pokušaj nema mesta za naslov, ista slika se traži „from further back“, sa novim procentima.
- `naslovna.py` slaže naslov u dva reda (beli i zlatni), sa mekom senkom, i pravi pregled sa ucrtanim Instagramovim poljima.
  Pravila o poljima su u [VODIC-KLIPOVI.md](VODIC-KLIPOVI.md), odeljak 9.
- `stori.py` je ista skripta sa drugim tekstom. Važno je između 250 i 1580 px po visini, a ispod teksta ostaje prazno
  mesto za nalepnicu (odbrojavanje ili link).
- Opis objave za bajku: udica, kratka priča bez otkrivanja kraja, poruka, pitanje za komentare, poziv na deljenje,
  čestitka, rečenica da je priča izmišljena i da su slike, video, glas i muzika napravljeni pomoću veštačke
  inteligencije, do 7 heštegova. Primer: [skripte/snezna-kraljica/out/post.txt](skripte/snezna-kraljica/out/post.txt).

## 13. Koliko košta i koliko traje

„Snežna kraljica“, 69,5 s, 11 klipova (10 u filmu):

| Stavka | Količina | Higgsfield krediti |
|---|---|---|
| Kling 3.0 Turbo, 5 s, 1080p | 8 klipova (jedan, k02, nije u filmu) | 80 |
| Kling 4.0, 5 s, 1080p, sa krajnjom slikom ili bez nje | 3 klipa | 56,25 |
| **Ukupno** | 11 klipova | **136,25 od 157** |

- Klip k02 je zamenjen klipom k02-b (dve desne ruke na slici). Dva posla su odbijena zbog ograničenja i nisu naplaćena.
- Slike: 23 uspele (3 lista, 17 za kadrove, 3 za naslovnu), sve preko APIMaster-a. Cena po slici nije zabeležena.
- Glas: 7 snimaka. Muzika: 2 snimka. Sve preko Gemini ključa.
- Od prve poruke do gotovog videa prošlo je oko sat i po. Naslovna i stori su oko 10 minuta, popravka klipa 9 oko 4 minuta.

## 14. Kontrolna lista

- [ ] Goran je izričito tražio AI video, a ne kolaž
- [ ] Spisak kadrova ostavlja bar četvrtinu kredita za ponavljanja
- [ ] Listovi likova i probne slike su odobreni
- [ ] Na svakoj slici su uvećano prebrojane ruke, šape, noge i rukavi
- [ ] Cena je proverena komandom `generate cost` pre prvog klipa svakog modela
- [ ] Jedan probni klip je odobren pre ostalih
- [ ] Klipovi idu jedan po jedan, neuspeli se ne ponavljaju sami
- [ ] Svaki klip je pregledan na tabli, a Goran ga je pustio
- [ ] Glas je preslušan i odobren, sa spiskom mesta na koja treba obratiti pažnju
- [ ] Muzika je bar 16 dB ispod glasa u svakom delu
- [ ] Tabla sa natpisima je pokazana pre rendera
- [ ] Nijedan usporen kadar se ne zamrzava na kraju
- [ ] Gotov fajl: ista dužina slike i zvuka, oko −15 LUFS, bez crnih i zamrznutih kadrova, sve reči se čuju
- [ ] Naslovna je nova slika, proverena kao sličica i sa ucrtanim Instagramovim poljima
- [ ] U opisu piše da je priča izmišljena i šta je napravljeno pomoću veštačke inteligencije
