# Dostupno: opis stila kolažne animacije

Ovaj dokument opisuje jedan stil kolažne animacije tako da se može ponoviti na bilo kojoj temi: sa drugim osobama, predmetima ili ilustracijama, ali na isti način. Stil smo nazvali **Dostupno**.

Opis je nastao merenjem jednog uzorka: vertikalni video 720x1280, 30 frejmova u sekundi, 72,07 s (`C:\0\Kolazno.mp4`, pregledan 26. 12. 2026). To je osam delova jednog objašnjavajućeg videa o novcu u izbornoj kampanji. Položaji, trajanja i krive kretanja izmereni su frejm po frejm.

## Kako čitati brojeve

- `W` je širina kadra, `H` je visina kadra. Veličine i položaji su dati u procentima od `W` ili `H`, pa važe za svaku rezoluciju. Položaj po visini meri se od gornje ivice: 0% H je vrh, 100% H je dno.
- Vreme je u sekundama. „Frejm“ znači 1/30 s.
- **Isečak** je izrezana fotografija ili ilustracija bez pozadine: osoba, grupa, ruka, zgrada, predmet.
- Osobe sa fotografija ovde nisu imenovane. Piše „glavna figura“, „prateća figura“, „silueta“, jer se pravilo odnosi na ulogu u kadru, a ne na osobu.
- Gde piše „oko“ ili „procena“, vrednost je očitana sa slike, a nije izračunata iz niza frejmova.

## Naša verzija: zelena mreža, ljubičasta pozadina teksta, Roboto Condensed Bold

### Pozadina: tamnozelena mreža umesto plave

U uzorku je mreža plava. **Kod nas je tamnozelena** (odluka od 26. 12. 2026). Gde u ostatku dokumenta piše plava pozadina, za naš klip važi zelena.

| | Varijanta 1: jače linije | Varijanta 2: blaže linije |
|---|---|---|
| Slika, 1080x1920 | [mreza-zelena-1-jace-linije.jpg](slike-dostupno/mreza-zelena-1-jace-linije.jpg) | [mreza-zelena-2-blaze-linije.jpg](slike-dostupno/mreza-zelena-2-blaze-linije.jpg) |
| Osnova | `#213E30` | `#213E30` |
| Jake linije, na 180 px (16,7% W), debele oko 3 px | `#628172` | `#405F50` |
| Srednje linije, na polovini polja, 1 px | `#708E80` | `#486657` |
| Tanke linije | `#335042` | `#294638` |

- Koristi se slika, mreža se ne crta ponovo. Raspored linija je njen, a ne onaj iz odeljka 2.
- **Glavna je varijanta 2**, jer blaže linije manje smetaju sitnom tekstu. Na njoj je bila proba koju je korisnik odobrio 27. 12. 2026. Varijanta 1 je rezerva.
- Slika nema vinjetu. Uzorak je ima, pa se po potrebi dodaje u videu.
- Zbog plutanja (odeljak 2) slika mora da bude uvećana na oko 104%, da se ne vidi njena ivica.
- Kontrast prema zelenoj: beli tekst 11,6 : 1, natpis `#C7D8E5` 8,0 : 1, crvena oznaka 1,9 : 1, odelo siluete 1,2 : 1. Silueta se zato slabo odvaja od pozadine: treba joj svetlija ivica odela ili svetliji krug iza nje.

### Pozadina teksta: ljubičasta umesto crvene

U uzorku je pozadina teksta crvena. **Kod nas je ljubičasta `#5B1A78`** (odobreno 27. 12. 2026; prva verzija `#260D2E` bila je pretamna). Ostatak dokumenta opisuje uzorak, pa u njemu i dalje piše „crvena traka“ i „crvena pločica“. Kad se pravi naš klip, važi ova tabela:

| Element | U uzorku | Kod nas |
|---|---|---|
| Traka preko cele širine (5.6) | `#B1181A` | `#5B1A78` |
| Pločica (5.7) | `#C61816` | `#5B1A78` |
| Disk sa belim tekstom (5.9) | crven | `#5B1A78` |
| Tekst na toj pozadini | beo | beo, bez promene |
| Rukom crtani krug i strelice (5.10), tekst na belim diskovima (5.9) | crveni | crveni, jer to nije pozadina teksta |

Oblik, veličina, ulazak i trajanje ostaju isti. Menja se samo boja.

Šta se time menja u slici (izračunat odnos kontrasta):

- Beli tekst je čitljiviji: 11,1 : 1, a na crvenoj je bio 6,9 : 1.
- Ivica trake i pločice se slabije vidi na tamnom. Prema odelu siluete je kontrast 1,2 : 1. Prema zelenoj pozadini je 1,04 : 1: traka se od nje odvaja bojom, a ne svetlinom, pa bi se u crno-beloj slici stopila.
- Zato traku i pločicu treba postaviti preko svetlog dela slike (lice, papir, novac) ili preko čiste pozadine, a ne preko tamnog odela.

### Font: Roboto Condensed Bold

**Podrazumevani font za sav tekst je Roboto Condensed Bold** (odluka od 26. 12. 2026): natpis, tvrdnja, broj, traka, pločica i disk. Fajl je [skripte/fontovi/RobotoCondensed-Bold.ttf](skripte/fontovi/RobotoCondensed-Bold.ttf). Ima sva naša slova i znak €. Sve cifre su iste širine, pa broj ne poskakuje dok odbrojava.

Font je širi od onog u uzorku. Sa visinama iz odeljka 5 duži redovi izlaze iz kadra, zato važe ove najveće visine slova (red je tada širok 86% W):

| Tekst | Visina u uzorku | Najviše kod nas |
|---|---|---|
| broj od osam cifara, `12.500.000 €` | 7,5% H | 6,4% H |
| broj od sedam cifara, `9.000.000 €` | 7,5% H | 7,1% H |
| kratka tvrdnja, 11 znakova | 8,4% H | 6,0% H |
| red tvrdnje, 19 znakova | 4% H | 3,3% H |
| natpis, 26 znakova | 2% H | 2,0% H staje (70% W) |

Duži tekst se prelama u još jedan red ili se smanjuje. Natpis se od tvrdnje više ne razlikuje debljinom, nego samo veličinom i bojom `#C7D8E5`.

### Muzika

**Stalni zvuk za ovaj stil** (Goran, 27. 12. 2026: „tako neki fazon uvek za ove Dostupno klipove ako može“): prigušen klavir, topao analogni sintisajzer koji pulsira, marimba, mek kontrabas, lagane četkice, a viola za tužan deo. Moderan dokumentarac, oko 92 BPM, c-mol. Uzor je `projekti/paradoks-lazljivca/audio/m2.wav`, nalog je u `audio/muzika.py` istog projekta. Za nov klip menjaju se samo vremena po delovima.

### Gotov mehanizam u kolazu

Prvi klip u ovom stilu je `projekti/paradoks-lazljivca/` (27. 12. 2026). Za nov klip kopiraj `dostupno.py` (mehanizam), a `film.py` je uzor za scenario.

- `Ob` je isečak sa ulaskom i izlaskom (dole, desno, gore, levo, fade), `kaz` je natpis koji prati glas (`#` pločica, `=` traka, `^` krupno), a postoje i `brojac`, `disk`, `krug`, `iks`, `plocica`, `traka`, `kucaj`.
- Vremena su globalna. Pokret se računa za svaki kadar, pa se film deli na delove od 3 s bez vidljivog reza, a mreža pluta neprekidno.
- `USPORI` produži trenutak vrhunca i pomeri sve posle njega. Muzika se tada pomera za isto toliko.
- Tekst zalepljen za predmet (`dete`) mora biti na istom nivou kao predmet, da ga sledeći isečak pokrije.
- Posle rendera pusti `build/skok.py`: nalazi nagle skokove koje oko lako propusti.

## 1. Zajednička poveznica

1. **Sve je nepokretna slika.** Nijedan isečak se ne menja iznutra: nema pokreta usana, ruku ni lica. Kretanje prave samo pet stvari: pomeranje, promena veličine, providnost, otkrivanje brisanjem (ivica koja putuje preko elementa) i broj koji se menja. Jedini izuzetak su novčanice koje padaju i prevrću se. Za ponavljanje stila AI video nije potreban: sve ostalo se dobija običnom animacijom slojeva.
2. **Jedna pozadina za ceo video:** tamnoplavi (kod nas tamnozeleni) „tehnički crtež“ sa kvadratnom mrežom, koji stalno lagano pluta.
3. **Tri boje:** plava pozadina (kod nas zelena), crno-beli isečci sa belim tekstom, i crvena kao jedini akcenat (traka, pločica, rukom crtane oznake).
4. **Svaka vrsta elementa ima svoj ulazak i uvek isti:**
   - isečak izlazi odozdo i ostaje odsečen donjom ivicom kadra;
   - sve crveno ulazi brisanjem sleva nadesno;
   - tekst se kuca slovo po slovo, ili ulazi reč po reč;
   - broj uvek odbrojava do svoje vrednosti.
5. **Nema odskakanja, tresenja ni rotacije.** Svako kretanje se završava mekim usporavanjem i posle toga element miruje.
6. **Jedna nova stvar u jednom trenutku.** Nešto novo počinje na svakih 0,5 do 1,5 s. Posle važne tvrdnje sledi 1 do 3,5 s mirovanja, da se pročita.

## 2. Platno: pozadina, mreža, boje

Boje i mere mreže u ovom odeljku su iz uzorka. Naša zelena mreža je opisana u odeljku „Naša verzija“. Plutanje važi i za nju.

| Uloga | Boja | Napomena |
|---|---|---|
| Pozadina, sredina kadra | `#064070` | |
| Pozadina, uglovi | `#01274F` | vinjeta: uglovi su oko 35% tamniji od sredine |
| Tanke linije mreže | `#0E4472` | jedva vidljive |
| Srednje linije (svaka peta) | `#1F527D` | |
| Jake linije (svaka deseta) | `#3C678D` | |
| Crvena: traka i pločica | `#B1181A` do `#C61816` | **kod nas `#5B1A78`**; u uzorku je traka na levom kraju malo tamnija (`#AA1616`) i ima blag sjaj |
| Crvena: rukom crtani krug i strelica | `#C1181A` | |
| Broj | `#FFFDFF` | |
| Veliki tekst | `#F1EFF4` | |
| Natpis (mali naslov) | `#C7D8E5` | svetla plavosiva |
| Silueta: odelo / govornica | `#2C2C2C` / `#181818` | lice je potpuno crno |
| Isečak: najtamnije / najsvetlije | `#020203` / `#F9F0F6` | pun kontrast, bez ijedne boje |

**Mreža.** Kvadrati stranice 2,7% W (19,4 px na širini 720, 29 px na širini 1080). Svaka peta linija je jača, svaka deseta najjača; razmak najjačih linija je 27% W. Linije su tanke, oko 1 px na širini 720 (procena). Preko svega je fina papirna tekstura.

**Plutanje.** Cela pozadina se stalno pomera kao jedna slika, bez rotacije i bez promene veličine:
- pomeraj 4 do 9 px na širini 720, to jest 0,6 do 1,2% W;
- jedan zamah (tamo i nazad) traje 2 do 3 s, nepravilno; vodoravni i uspravni pomeraj nisu usklađeni;
- najveća brzina oko 1,8% W u sekundi.

Pozadina ne učestvuje u prelazima: kad sadržaj klizi ulevo ili nadole, mreža ostaje na mestu i samo pluta.

## 3. Slojevi

Od najdaljeg ka najbližem:

1. Pozadina sa mrežom.
2. Novčanice koje padaju (većina njih).
3. Kružna ploča sa diskovima, kad postoji.
4. Crvena traka.
5. Tekst i broj.
6. Crvena pločica, kad stoji iza siluete.
7. Isečci.
8. Crvena pločica, kad stoji preko lica na fotografiji. Rukom crtani krug i strelica.
9. Poneka velika, mutna novčanica u prvom planu.

Šta to znači u kadru:
- broj je uvek ispred trake i ostaje beo;
- isečak prelazi preko broja i trake kad se preklope (podignuta pesnica pokriva prvu cifru, vrh zgrade ulazi u traku);
- novčanice prolaze iza isečaka, iza trake i iza ploče, pa se u njima „gube“.

## 4. Raspored kadra

| Zona | Položaj | Sadržaj |
|---|---|---|
| Natpis | 12 do 16,5% H, širok najviše 62% W | jedan red na oko 14% H, ili dva reda na 12% i 16,5% H |
| Traka sa brojem, gornji položaj | 18,8 do 32,8% H | sredina broja na 25 do 26% H |
| Traka sa brojem, središnji položaj | 42,6 do 56,6% H | kad u kadru još nema isečka |
| Veliki tekst | 23 do 32% H | jedan ili dva reda |
| Isečci | vrh najviše figure na 33 do 40% H | donji deo uvek izlazi ispod kadra |
| Traka sa potpisom preko isečaka | 70 do 77,5% H | |

Bočne margine teksta su 7 do 9% W: najširi broj zauzima 86% W.

## 5. Elementi i njihova animacija

### 5.1 Isečak (osoba, grupa, ruka, zgrada, predmet)

**Izgled.** Crno-bela fotografija punog kontrasta, izrezana tačno po obrisu, bez bele ivice. Iza nje je meka tamna senka pomerena udesno i nadole (oko 2% W, procena). Isečak je uvek odsečen donjom ivicom kadra: bista, ruka do podlaktice, zgrada bez prizemlja. Nikad ne lebdi.

**Raspored grupe.** Glavna figura je najviša (vrh glave na 33 do 37% H), prateće su niže (vrh glave na 55 do 57% H) i preklapaju se ramenima. Ruka sa predmetom ima vrh na 44,5% H, zgrada na 43% H, silueta za govornicom na 40% H, a dve siluete jedna pored druge na 53% H.

**Ulazak: izlazak odozdo.** Samo pomeranje naviše, bez promene veličine i providnosti.
- Na početku je vrh isečka na donjoj ivici kadra ili ispod nje. Put je 55 do 63% H.
- Kriva je kubno usporavanje: `položaj = kraj + put · (1 − t)³`. U prvom frejmu isečak prelazi oko 3% H, u poslednjim frejmovima manje od 0,1% H.
- Trajanje: fotografije osoba 1,25 do 1,9 s (jednom oko 2,4 s), ruka 1,9 s, siluete 1,0 s.

**Više figura.** Postoje dva načina:
- cela grupa izlazi kao jedna slika (svi slojevi prelaze isti put u istom frejmu);
- svaka figura igra isti pokret sa zakašnjenjem od 0,1 do 0,2 s (3 do 6 frejmova). Redosled se menja: jednom leva, desna, pa glavna; drugi put glavna, desna, pa leva. Dve siluete izlaze sa razmakom od 0,47 s.

**Posle ulaska.**
- Isečak koji je ušao izlaskom odozdo posle toga miruje (razmera tačno 1,000).
- Isečak koji je u kadru od prvog frejma, bez ulaska, sve vreme se ravnomerno uvećava: silueta 1,4% u sekundi, zgrada 0,6% u sekundi. Tekst i broj se pri tome ne menjaju.
- U jednom delu grupa se posle izlaska sporo smanjuje, 0,7% u sekundi (oko 3% za 4 s).

**Izlazak.** Isečak tone pravo nadole ispod kadra (oko 0,5 s), dok sledeći izlazi ispred njega. Drugi način je da ode sa prelazom (odeljak 6).

### 5.2 Silueta za govornicom

Uloga bez lica: neko uopšten, neimenovan. Tamnosiva figura u odelu, sa potpuno crnim licem, iza tamne govornice sa mikrofonom. Senka je ista kao kod isečaka. Druga silueta je ista slika okrenuta kao u ogledalu. Ulazi kao isečak, za 1,0 s.

### 5.3 Natpis (mali naslov na vrhu)

Tanka, uska velika slova (nalik na tanak rez fonta Bebas Neue; kod nas Roboto Condensed Bold), boja `#C7D8E5`, visina slova oko 2% H, centrirano. Najviše dva reda.

Ulazi na jedan od dva načina.

**Kucanje.** Slova se pojavljuju jedno po jedno, bez kursora i bez pretapanja. Svako slovo se pojavi na svom konačnom mestu: redovi su u konačnom rasporedu centrirani, pa svaki red raste od svoje konačne leve ivice. Drugi red počinje kad se prvi završi.

| Tekst | Broj znakova | Trajanje | Znakova u sekundi |
|---|---|---|---|
| kratak red | 9 | 0,85 s | 11 |
| kratak natpis | 12 | 1,0 s | 12 |
| natpis | 16 | 1,1 s | 14 |
| natpis | 26 | 1,9 s | 14 |
| tvrdnja u dva reda | 35 | 1,7 s | 20 |
| tekst u dva reda | 41 | 1,9 s | 21 |
| natpis u dva reda | 64 | 1,7 s | oko 35 |

Brzina se prilagođava dužini: ceo blok se ispiše za 0,85 do 1,9 s. Kratak tekst ide sporije (jedan znak na 2 do 3 frejma), dugačak brže.

**Reč po reč.** Svaka reč krene oko 2,5% H niže i sa oko 30% vidljivosti, podigne se u svoj red i postane puna za 6 do 8 frejmova. Sledeća reč kreće 4 frejma kasnije.

### 5.4 Veliki tekst (tvrdnja)

Debela, uska velika slova (nalik na Bebas Neue; kod nas Roboto Condensed Bold), boja `#F1EFF4`, centrirano, sa blagom tamnom senkom.

- Tvrdnja u dva reda: visina slova 3,3 do 4% H, redovi na oko 26% i 32% H.
- Kratka tvrdnja u jednom redu: visina slova 8,4% H, širina 82% W, sredina na oko 23,5% H.
- Naslov iznad kružne ploče: tanka slova, visina 4,5% H, dva reda na 13% i 20,5% H, širina 72% W.

Ulazi kucanjem, isto kao natpis. Izlazi pretapanjem za oko 0,5 s, ili izbledi dok ga prelaz odnosi.

### 5.5 Brojač

**Izgled.** Debele uske cifre, boja `#FFFDFF`, visina cifara 7,5 do 8,6% H, meka tamna senka. Hiljade su odvojene tačkom, jedinica stoji posle razmaka (`12.500.000 €`). Broj od sedam ili osam cifara sa jedinicom širok je 67 do 86% W. Broj je centriran u svakom frejmu.

**Odbrojavanje.** Cifre se menjaju u svakom frejmu. Broj ide od nule do konačne vrednosti, ili od prethodne vrednosti naniže do nove (12.500.000 na 5.000.000). Konačna vrednost je okrugla i pogađa se tačno.

Kriva je ista u svim delovima, naviše i naniže:

`udeo = 1,09·t + 0,82·t² − 0,91·t³` (t ide od 0 do 1)

Na četvrtini vremena prikazano je 31% vrednosti, na polovini 64%, na tri četvrtine 89,5%. Broj kreće odmah punom brzinom (oko 1,1 prosečne), najbrži je na trećini vremena (1,34 prosečne) i zaustavlja se meko. Ista kriva zapisana kao `cubic-bezier(0.333, 0.363, 0.667, 1.0)`.

| Konačna vrednost | Trajanje |
|---|---|
| 4.500.000 | 2,2 s |
| 7.500.000 | 2,2 s |
| 12.500.000 naniže na 5.000.000 | 2,2 s |
| 9.000.000 | 3,7 s |
| oko 9.200.000 | 4,5 s |
| 12.500.000, kad je broj jedini događaj u kadru | 5,2 s |
| 1.670.000 u maloj pločici | oko 1,2 s |

Trajanje ne zavisi od veličine broja. Osnovno je 2,2 s, a duže je kad je broj glavni događaj.

**Ulazak brojača.** Tri načina:
- broj je u prvom frejmu već potpuno vidljiv i odmah odbrojava;
- broj se pojavljuje pretapanjem za 0,3 do 0,4 s dok već odbrojava, a jedinica se pojavi malo posle cifara;
- broj izranja: krene 7,5% H niže i sa oko 30% vidljivosti, pa za 8 do 10 frejmova dođe na mesto.

**Dodatak ispod broja** (na primer `+ 1.670.000 €`). Visina cifara oko 4% H, sredina oko 10% H ispod sredine glavnog broja. Ne odbrojava. Ulazi u tri dela, svaki 4 frejma posle prethodnog: znak, pa cifre, pa jedinica. Svaki deo krene oko 6% H niže i izbledeo, pa se podigne na mesto.

**Zatamnjenje.** Kad novu tvrdnju donese traka, stari broj i natpis padnu na oko 30% vidljivosti za 0,4 s i ostanu u kadru.

### 5.6 Crvena traka

**Izgled.** Pravougaonik preko cele širine kadra, boja `#B1181A` (kod nas `#5B1A78`).

| Sadržaj trake | Visina |
|---|---|
| jedan red sa brojem | 14% H |
| mali red i broj ispod njega | 22,5% H |
| potpis sitnim slovima | 7,5% H |

**Ulazak: brisanje sleva nadesno.** Desna ivica trake je oštra, uspravna, i putuje od leve do desne ivice kadra za 0,73 do 0,8 s (22 do 24 frejma). Kretanje ima blago ubrzanje i usporenje: oko 3,3% W po frejmu na krajevima i oko 5,5% W po frejmu u sredini. Približna formula: `0,5·t + 0,5·(3t² − 2t³)`.

**Odnos sa brojem.** Traka dolazi iza broja koji još odbrojava. Počinje kad je broj na 80 do 97% konačne vrednosti. Završava se oko trenutka kad broj staje: najviše 0,85 s pre toga ili 0,4 s posle. Broj se ne pomera i ne menja boju.

**Traka sa svojim tekstom.** Tekst stoji na mestu, a otkriva ga ivica trake dok prolazi. U traci sa dva reda mali red je tankim slovima visine 2,3% H, a broj ispod njega ima visinu cifara 7,5% H. Potpis u niskoj traci ima visinu slova 2,8% H.

**Podizanje trake.** Traka sa brojem prelazi iz središnjeg u gornji položaj: 23,8% H za 2,0 s, sa ubrzanjem i usporenjem (kubna kriva, najveća brzina 1,1% H po frejmu). Redovi teksta iznad i ispod trake putuju zajedno sa njom i izblede u prvoj polovini puta. Za to vreme odozdo izlaze figure i staju u okviru 0,3 s od trenutka kad traka stigne gore.

### 5.7 Crvena pločica

**Izgled.** Mali crveni pravougaonik (kod nas `#5B1A78`) sa belim debelim tekstom. Visina 6 do 8,5% H, visina slova 3,2 do 4,5% H. Širina prati tekst: 40 do 42% W za iznos od sedam cifara, do 81% W za tri reči. Nagnuta je 5 do 12°, tako da je desni kraj viši. Pločica preko predmeta stoji ravno. Sme da izlazi preko ivice kadra.

**Ulazak.** Otvara se od svog levog kraja udesno, duž svog nagiba, za 0,7 do 0,9 s. Tekst u njoj stoji na mestu i otkriva se. Ako je u pločici broj, on odbrojava dok se pločica otvara: kad se prvi put vidi, već je na 30 do 70% vrednosti. Mali iznos staje oko 0,3 s pošto se pločica otvori, a veliki tek posle oko 1,7 s.

**Gde stoji.**
- Na fotografiji osobe: preko očiju, ispred lica, kao crna traka u novinama.
- Na silueti: u visini glave, ali **iza** glave i mikrofona.
- Na predmetu: preko sredine, ispred njega.

Kad ih je više, kreću jedna za drugom na 2 frejma.

### 5.8 Novčanice koje padaju

Sive, obezbojene novčanice koje padaju i prevrću se, savijene kao pravi papir. Veličine 6 do 45% W, 12 do 18 komada u kadru. Padaju oko 25 do 35% H u sekundi (procena). Velike, bliske novčanice su mutne.

Kada kreću:
- od prvog frejma, kad je broj jedini događaj u kadru;
- oko 0,3 s pre crvene trake;
- kao nalet u trenutku kad brojač staje: prve ulaze odozgo zdesna i tada prolaze i ispred broja.

To je jedini element u stilu koji nije nepokretna slika.

### 5.9 Kružna ploča sa diskovima

Veliki krug oivičen belom tačkastom linijom, sa mekom senkom dole desno. U njemu je ista mreža kao na pozadini, ali ploča je neprovidna: novčanice nestaju iza nje. Sredina ploče je na 50% W i 55% H.

- Ploča se sa diskovima ravnomerno uvećava: prečnik od 80% W na 91% W za 4,1 s (3,3% u sekundi). Naslov iznad nje se ne uvećava.
- Diskovi su krugovi prečnika oko 35% prečnika ploče, sa blagim prelivom i mekom senkom: beli sa crvenim tekstom, i jedan crveni (kod nas `#5B1A78`) sa belim tekstom, koji nosi poentu. Raspoređeni su u trougao.
- Diskovi se samo pretapaju, bez pomeranja i bez promene veličine, svaki 0,6 do 0,9 s. Drugi kreće 0,5 s posle prvog. Treći, crveni, kreće oko 2 s posle drugog.

### 5.10 Rukom crtane oznake

**Krug.** Crveni potez četkom oko predmeta, ispred njega. Debljina se menja od 0,5 do 1,4% W, a počinje i završava se tanko. Elipsa je 82% W sa 31% H. Crta se za 0,6 s: počinje gore levo (na „10 sati“), ide naniže levom stranom, zatim dnom i desnom stranom nagore, i završava se preko početka, oko 15 do 20% obima dalje, tako da je na tom delu linija dvostruka.

**Strelica koja vodi prelaz.** Isti potez. Počinje malom kukom unutar kruga, izlazi iz njega gore desno i produžava se udesno dok kadar klizi ulevo: crta se ispred kretanja. Završava se vrhom od dva kratka poteza koji pokazuje na prvi red novog teksta. Posle prelaza od nje ostaje samo vrh uz levu ivicu kadra (0 do 11% W). Izbledi zajedno sa tim tekstom.

**Tanke lučne strelice.** Tamnocrvene, debljine oko 0,4% W, sa malim vrhom i mekom senkom. Idu od donjih uglova predmeta do iznad glave svake figure, u luku ispupčenom upolje. Prva se crta 0,8 s, druga kreće 0,65 s posle nje i crta se 1,1 s.

## 6. Prelazi

Prelazi se dešavaju unutar jedne celine. Pozadina u njima ne učestvuje.

| Prelaz | Šta se kreće | Trajanje i kriva |
|---|---|---|
| **Guranje ulevo** | Isečci, natpis i broj klize ulevo kao jedna traka. Novi kadar je 130% W desno od starog, već složen. Crvena traka stoji: stari broj isklizne iz nje, novi uklizi. Novčanice nastavljaju da padaju. | 2,0 s, kubno ubrzanje pa usporenje, najviše 6,6% W po frejmu |
| **Guranje ulevo sa strelicom** | Isto, ali oštrije. Rukom crtana strelica se crta ispred kretanja i dovodi pogled do novog teksta. | vidljivo kretanje 1,1 s, kriva petog stepena (ukupno oko 1,7 s), najviše oko 12,5% W po frejmu |
| **Odlazak nadole, dolazak odozgo** | Stari sadržaj ubrzava nadole i izlazi ispod kadra. Novi predmet silazi odozgo i usporava. Ta dva kretanja kreću zajedno, ali nisu vezana. Veliki tekst i natpis za to vreme izblede za oko 0,4 s. | stari: kubno ubrzanje, napušta kadar za 0,9 s; novi: kubno usporenje, 1,75 s, put oko 40% H |
| **Zamena potapanjem** | Tekst izbledi. Stari isečak tone pravo dole, novi izlazi ispred njega. Novi natpis odmah počinje da se kuca. | bleđenje 0,5 s, tonjenje 0,5 s, izlazak 1,0 s |
| **Podizanje trake** | Vidi 5.6. | 2,0 s |
| **Traka preko starog broja** | Stari broj i natpis potamne, nova traka donosi zaključak. | 0,8 s |

Pravac prati priču: ulevo znači „sledeći korak“ ili poređenje, nadole znači novu celinu.

Tvrdi rezovi u uzorku (5,43 s, 8,67 s, 13,27 s, 25,0 s, 35,87 s, 55,23 s i 64,27 s) su mesta gde su delovi spojeni. Nisu deo stila.

## 7. Krive kretanja

`t` ide od 0 do 1 kroz trajanje kretanja, a rezultat je udeo pređenog puta.

| Kriva | Formula | Gde se koristi |
|---|---|---|
| kubno usporenje | `1 − (1 − t)³` | izlazak isečka odozdo, dolazak predmeta odozgo |
| kubno ubrzanje | `t³` | odlazak starog sadržaja nadole |
| kubno ubrzanje pa usporenje | `4t³` do polovine, zatim `1 − 4(1 − t)³` | guranje ulevo, podizanje trake |
| ubrzanje pa usporenje petog stepena | `16t⁵` do polovine, zatim `1 − 16(1 − t)⁵` | guranje ulevo sa strelicom |
| kriva brojača | `1,09t + 0,82t² − 0,91t³` | svako odbrojavanje |
| blago brisanje | `0,5t + 0,5(3t² − 2t³)` | crvena traka (približno) |
| ravnomerno | `t` | spor zum isečka i ploče |

Nijedno kretanje ne prebacuje preko cilja i ne vraća se.

## 8. Redosled događaja

Vremena su od početka celine.

### A. Figura, brojač, traka

| Vreme | Događaj |
|---|---|
| 0,00 | grupa figura izlazi odozdo (do oko 2,3 s) |
| 0,35 | natpis se kuca |
| 1,13 | brojač kreće od nule i pojavljuje se za 0,35 s |
| 3,8 | novčanice počinju da padaju |
| 4,00 | crvena traka iza broja (0,75 s) |
| oko 5,6 | brojač staje |

U kraćoj varijanti brojač traje 2,2 s, a traka kreće na 1,87 s.

### B. Broj sam u kadru, zatim figure

| Vreme | Događaj |
|---|---|
| 0,00 | brojač u sredini kadra kreće od nule; natpis je na vrhu; novčanice padaju od početka |
| 4,10 | crvena traka iza broja, kad je broj na 93% |
| 4,7 | traka sa brojem kreće naviše (2,0 s) |
| 5,20 | brojač staje |
| 5,8 | figure izlaze odozdo, jedna za drugom na 0,1 s, svaka 1,25 s |
| 6,7 do 7,0 | traka je gore, figure stoje |
| 8,0 | guranje ulevo na sledeći kadar iste građe (2,0 s) |
| 10,0 | novi kadar miruje |

### C. Broj se smanjuje, objašnjenje, figure, pločice

| Vreme | Događaj |
|---|---|
| 0,00 | traka u sredini; broj odbrojava naniže (2,2 s); natpis se kuca (1,9 s) |
| 0,5 | red iznad trake se kuca (0,85 s) |
| 1,4 | dva reda ispod trake se kucaju (1,9 s) |
| 3,3 | mirovanje 1,1 s |
| 4,4 | traka ide naviše (2,0 s); redovi oko nje blede; figure izlaze, svaka 1,8 s, na 0,17 s jedna za drugom |
| 6,5 | sve stoji; mirovanje 1,4 s |
| 7,9 | pločice preko očiju, na 0,07 s jedna za drugom |
| 9,1 | brojevi u pločicama stoje; mirovanje do kraja |

### D. Predmet, tvrdnja, oznaka, prelazi

| Vreme | Događaj |
|---|---|
| 0,07 | predmet (ruka) izlazi odozdo (1,9 s); natpis se kuca (1,1 s) |
| 1,4 | tvrdnja u dva reda se kuca (1,7 s) |
| 3,7 | rukom crtani krug oko predmeta (0,6 s) |
| 4,3 | guranje ulevo sa strelicom (1,1 s) |
| 5,4 | nova tvrdnja i zgrada miruju 0,5 s |
| 5,9 | tekst i strelica blede (0,5 s) |
| 6,4 | zgrada tone, silueta izlazi ispred nje (1,0 s); novi natpis se kuca (1,0 s) |
| 7,5 | veliki tekst se kuca (1,0 s) |
| 9,0 | kosa pločica se otvara (0,87 s) |
| 9,9 | mirovanje 3,5 s |
| 13,4 | staro odlazi nadole, hrpa sa pločicom silazi odozgo (1,75 s); njena pločica se otvara tokom silaska |
| 14,3 | prva silueta izlazi (1,0 s); druga na 14,8 |
| 15,3 | traka sa potpisom preko obe govornice (0,8 s) |
| 16,7 | prva lučna strelica (0,8 s); druga na 17,3 (1,1 s) |
| 18,5 | mirovanje |

### E. Zatečen isečak, brojač, dodatak, pločica

| Vreme | Događaj |
|---|---|
| 0,0 | silueta već stoji i uvećava se 1,4% u sekundi do kraja |
| 0,25 | brojač izranja i odbrojava 2,2 s; natpis ulazi reč po reč |
| 2,5 | mirovanje 3,4 s |
| 5,9 | dodatak ispod broja ulazi u tri dela (0,5 s) |
| 6,5 | kosa pločica iza glave siluete; broj u njoj dolazi do konačne vrednosti za oko 2,5 s |

### F. Zatečen isečak, brojač, zaključak

| Vreme | Događaj |
|---|---|
| 0,0 | zgrada stoji i uvećava se 0,6% u sekundi |
| 0,2 | natpis ulazi reč po reč (0,5 s) |
| 0,3 | brojač izranja i odbrojava 3,7 s |
| 3,5 | nalet novčanica odozgo zdesna |
| 4,0 | brojač staje |
| 4,6 | crvena traka sa dva reda (0,8 s); stari broj i natpis tamne na 30% |
| 5,4 | mirovanje 2,4 s |

## 9. Pojedinosti po delovima uzorka

| Deo | Vreme u uzorku | Šta je samo tu |
|---|---|---|
| 1 | 0 do 5,43 s | grupa izlazi kao jedna slika, pa se sporo smanjuje; brojač se pojavljuje pretapanjem; jedinica kasni za ciframa |
| 2 | 5,43 do 8,67 s | podignuta pesnica prelazi preko prve cifre i trake; natpis od 64 znaka kuca se oko 35 znakova u sekundi |
| 3 | 8,67 do 13,27 s | kružna ploča sa tri diska i spor zum; jedini deo bez isečka |
| 4 | 13,27 do 25,0 s | broj sam u sredini kadra 5,2 s; podizanje trake; guranje ulevo dok traka stoji |
| 5 | 25,0 do 35,87 s | odbrojavanje naniže; redovi iznad i ispod trake; pločice preko očiju sa brojevima |
| 6 | 35,87 do 55,23 s | ruka sa predmetom; rukom crtani krug i strelica; zamena potapanjem; pločica iza glave siluete; prelaz nadole; traka sa potpisom; lučne strelice |
| 7 | 55,23 do 64,27 s | silueta se sporo uvećava; natpis reč po reč; brojač izranja; dodatak ispod broja; pločica sa brojem iza glave |
| 8 | 64,27 do 72,07 s | zgrada se sporo uvećava; nalet novčanica ispred broja; stari broj tamni, traka sa dva reda donosi zaključak; vrh zgrade ulazi u traku |

## 10. Kako primeniti na drugu temu

**1. Zameni sadržaj, zadrži uloge.**

| U uzorku | Uloga | Primer zamene |
|---|---|---|
| osoba ili grupa osoba | nosilac teme | bilo koja osoba, grupa, životinja, proizvod |
| ruka koja drži novčanice | dokaz, predmet o kome se govori | ruka sa telefonom, ključem, receptom |
| zgrada | ustanova ili mesto | škola, bolnica, fabrika, stadion |
| silueta za govornicom | uopštena uloga bez imena | silueta lekara, vozača, kupca |
| hrpa novca | količina | hrpa bilo čega što se broji |
| iznos u evrima | ključni broj | bilo koji broj sa jedinicom: %, km, godina, ljudi |
| novčanice koje padaju | sitan predmet iz teme | papiri, lišće, karte, tablete |

Primeri zamene su predlog. U uzorku postoji samo leva kolona.

**2. Pripremi isečke.** Ukloni pozadinu. Pretvori u crno-belo i pojačaj kontrast. Ne dodaj belu ivicu. Dodaj meku tamnu senku dole desno. Kadriraj tako da donji deo izlazi ispod kadra. Ilustracija prolazi istu obradu, da ne odskače od fotografija. Kad osoba nije bitna ili ne sme da se prepozna, koristi siluetu.

**3. Napiši tekst u tri nivoa.**
- Natpis: o čemu je kadar, najviše dva reda.
- Broj sa jedinicom, ili tvrdnja od 2 do 5 reči.
- Traka ili pločica (`#5B1A78`): jedna stvar po kadru. To je zaključak ili iznos.

**4. Izaberi obrazac** iz odeljka 8 prema onome što kadar ima: broj i figuru (A), samo broj pa figure (B), broj sa objašnjenjem (C), predmet sa tvrdnjom (D), ili isečak koji je već u kadru (E, F).

**5. Postavi kretanje po pravilima.**
- Isečak: odozdo, kubno usporenje, 1,0 do 1,9 s. Više figura na 0,1 do 0,2 s jedna za drugom.
- Natpis i tvrdnja: kucanje, ceo blok za 0,85 do 1,9 s.
- Broj: kriva brojača, 2,2 s, ili 3,7 do 5,2 s kad je glavni događaj.
- Traka: brisanje sleva, 0,75 s, u poslednjoj četvrtini odbrojavanja.
- Pločica: brisanje duž nagiba, 0,7 do 0,9 s. Preko očiju na fotografiji, iza glave na silueti.
- Prelaz: guranje ulevo za sledeći korak, nadole za novu celinu.
- Pozadina: pluta stalno i ne prati prelaze.

**6. Proveri.**
- Da li se u svakom trenutku dešava samo jedna nova stvar?
- Da li posle svake tvrdnje ima bar 1 s mirovanja?
- Da li je font Roboto Condensed Bold i da li svaki red staje u 86% W?
- Da li je mreža tamnozelena, a ne plava?
- Da li je pozadina teksta `#5B1A78`, a ne crvena?
- Da li traka ili pločica ističe samo jednu stvar u kadru?
- Da li se ivica pločice vidi, to jest da li ne stoji preko tamnog odela?
- Da li je broj ispred trake, a isečak ispred broja?
- Da li svaki isečak izlazi ispod donje ivice?

## 11. Čega u ovom stilu nema

- Nema fotografija u boji, obojenih ilustracija ni druge akcentne boje osim crvene (kod nas uz nju ide i `#5B1A78` iza teksta).
- Nema bele ivice ni obrisa oko isečaka.
- Nema rotacije isečaka, njihanja, odskakanja ni prebacivanja preko cilja.
- Nema pokreta unutar isečka: usne, oči i ruke miruju.
- Nema pomeranja kamere u dubinu, zamućenja u prelazima ni tresenja.
- Nema kursora pri kucanju i nema animacije pojedinačnih slova osim pojavljivanja.
- Nema dva ulaska u istom trenutku, osim kad su vezana: traka i broj, podizanje trake i izlazak figura.
- Isečak koji je ušao odozdo posle toga se ne pomera.

## 12. Šta nije izmereno

- **Zvuk.** Glas, muzika i zvučni efekti nisu analizirani, pa se ne zna da li neki zvuk prati traku, kucanje ili brojač.
- **Fontovi.** Tačna imena nisu utvrđena. Opis je „nalik na Bebas Neue“, u tankom i debelom rezu.
- **Senke.** Pomeraj i mekoća su procenjeni sa slike.
- **Novčanice.** Brzina padanja je procena; putanje nisu praćene pojedinačno.
- **Pretapanja.** Trajanja su izmerena, oblik krive nije.
- **Prelazi između delova.** Uzorak je isečen na osam mesta, pa se ne vidi kako je original prelazio između tih celina, niti koliko je original duži.
- Sitni svetli kvadrati u nekim frejmovima su trag kompresije, a ne deo stila.
