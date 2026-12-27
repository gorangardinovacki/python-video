# Promptovi za druge AI alate

Kako se piše nalog za sliku, video, glas i muziku, koliko detaljno, i šta raditi kad ima više likova.
Ceo fajl može da se priloži i drugom AI-ju (ChatGPT, Gemini...), uz poruku iz odeljka 11.

Slike, glas, muzika i video sa jednim likom (Omni Flash 1.2) isprobani su na našim klipovima. Video sa dva lika i saveti za troje i više likova su
preporuke koje još nismo proverili. Poslednja izmena: 26. 12. 2026.

---

## 1. Osnovna pravila

1. **Jedan prompt, jedna slika, jedan trenutak.** „Uzima pismo, otvara ga i plače“ su tri slike.
2. **Opisuj ono što se vidi.** Ne „tužna je zbog rata“, nego „looking down, a single tear on her cheek“.
3. **AI ne pamti.** U svakom promptu ponovi stil, odeću i ko je ko, i ponovo priloži referentne slike.
4. **Prvo referentni list lika, pa tek onda scene.** Bez njega se lice menja od slike do slike.
5. **Stil napiši jednom i lepi ga na početak svakog prompta, od reči do reči.** Menja se samo opis scene.
6. **Tekst se ne traži u slici.** Natpisi se dodaju u montaži. U promptu piše „no readable text“.
7. **Prompt za sliku i muziku piši na engleskom.** Naracija ostaje na srpskom.

## 2. Koliko detaljno

Opiši ono što bi primetio da je pogrešno. Ostalo prepusti alatu.

| Šta praviš | Dužina (bez stila) | Šta mora da piše |
|---|---|---|
| Predmet | 1 do 2 rečenice | materijal, starost, ugao, ceo predmet u kadru |
| Pozadina | 2 do 3 rečenice | mesto, godina, svetlo, boje, gde je prazno za tekst |
| Jedan lik | 2 do 3 rečenice | ko, odeća, kadar, poza, pogled, izraz, šta drži |
| Dva lika | 4 do 6 rečenica | sve to za svakog, plus raspored i dodir |
| Referentni list | 5 do 8 rečenica | lice, kosa, građa, odeća po periodima, uglovi, izrazi |
| Muzika | uvod i jedan red po sceni | instrumenti, tempo, vremena, šta se menja |

**Premalo:** `Sad woman with a letter, 1946.`
Lice, odeća, kadar i pozadina biće svaki put drugačiji.

**Previše:** pola strane o njenoj prošlosti, osećanjima i svakom dugmetu.
Alat ne može da nacrta prošlost, a važne stvari se izgube među nevažnim.

**Taman:**

```
The woman from the first attached sheet, in her grey suit and cream blouse, waist up,
three-quarter view, holding the envelope in both hands and staring at it in shock,
lips slightly parted. The envelope is exactly the one from the second attached image.
```

Ako slika nije dobra, **ne dodaj još deset rečenica**. Promeni jednu stvar i probaj ponovo.

## 3. Redosled u promptu za sliku

1. **Stil i vrsta slike:** fotorealistično, epoha, zrno, boje
2. **Ko ili šta:** pozovi se na priloženi list
3. **Odeća i godina**
4. **Kadar:** ceo lik, do pojasa, glava i ramena
5. **Poza, pogled, izraz, ruke**
6. **Svetlo**
7. **Slobodan prostor:** iznad glave, sa strane, gornja trećina za tekst
8. **Pozadina:** providna ili puna
9. **Zabrane:** kratko, samo ono što stvarno smeta

Podešavanja koja se biraju u alatu, a ne samo u tekstu: veličina, format PNG, providna pozadina.

## 4. Šabloni za slike

Delove u `[zagradama]` zameni svojim.

**Referentni list lika**

```
Photorealistic character reference sheet on a plain light grey studio background,
[late-1940s Technicolor film still] quality. Fictional person, not resembling any real actor.

One [nationality] [man/woman], about [age], [face shape], [hair colour, length, style],
[eye colour], [nose], [one distinctive feature], [character in two words].
Left half: full-body views, front, three-quarter, side and back, wearing [exact clothes].
Right half: large head portraits of the same person, front, three-quarter and profile,
then small expression portraits: smiling, sad, worried, hopeful.
The same person in every view. No text, no labels.
```

**Lik za montažu (isečak)**

```
Single isolated photorealistic cut-out with a fully transparent background, clean hair and
cloth edges, no shadow, no ground, no frame, no text. [Period] film-still quality, soft
overcast light, muted colours, natural skin. The whole head with hair is inside the picture
with free space above. The attached character sheet is an identity reference: keep exactly
the same face, hair and build.

The [woman/man] from the sheet, in [clothes], [full body from head to shoes / waist up /
head and shoulders], [angle], [pose], looking [where], [expression], [what the hands do].
```

**Pozadina**

```
Photorealistic vertical background plate for a period film set in [place, year], no people,
no readable text or signs, no modern objects. Full bleed, no frame. Cinematic depth,
fine film grain.

[Place and what is in it, two or three concrete objects]. [Light and direction].
[Colour palette]. Upper third dark, calm and empty for titles.
```

**Predmet**

```
Single isolated photorealistic object, cut-out with a fully transparent background, clean
edges, no shadow, no surface, no text, whole object visible and centred.

One [object], [material, age, wear], seen [from the front / slightly from above].
```

**Ptica ili nešto što leti**

```
Single isolated photorealistic cut-out with a fully transparent background, clean edges.
One [white dove] in mid-flight, seen from the side, gliding to the right, wings fully
spread and still, whole bird visible with free space around the wings. No motion blur.
```

Jedna slika po ptici. U montaži jedri po blagoj krivoj i ne menja se veličina da bi „mahala“.

## 5. Isti lik kroz ceo video

- **List se pravi jednom i bira pažljivo.** Sve greške sa lista prelaze u svaku sliku.
- List prilaži **uz svaki** prompt. Ne koristi prethodnu scenu kao referencu, jer se lice postepeno udaljava od originala.
- Odeću opiši uvek istim rečima: „grey suit and cream blouse“, ne jednom „suit“, a drugi put „jacket“.
- **Različiti periodi:** stavi obe odeće na isti list ili napravi dva lista. U sceni uvek napiši koju nosi.
- Važan predmet (pismo, orden, prsten) ima **svoj referentni list**, sa prednjom i zadnjom stranom.
- Za jednu scenu traži 2 do 3 različite poze. Isti kadar uvećan nije nova slika.
- Ruke bez lica su odličan dodatni kadar: „Only two female hands..., no face“.

## 6. Kada ima više likova

### Najpre odluči: zajedno ili odvojeno

| Situacija | Kako |
|---|---|
| Dodiruju se: zagrljaj, držanje za ruke, zajedno drže pismo | **Jedna zajednička slika** |
| Stoje jedan pored drugog, gledaju se, razgovaraju | **Odvojeni isečci**, spajaju se u montaži |
| Jedan je daleko, u sećanju ili u drugom vremenu | **Odvojeni isečci** |
| Troje ili više | Odvojeno ili u parovima, pa spajanje |
| Gomila u pozadini | Deo pozadine: mala, daleka, okrenuta leđima, bez jasnih lica |

Odvojeni isečci su sigurniji: lica se ne mešaju, svako može da se pomera posebno, a kad jedan ne valja, ponavljaš samo njega.

### Pravila za zajedničku sliku

1. **Svaki lik ima svoj list, a prompt kaže koji je čiji.** Redosled slika mora da se slaže sa tekstom: „the woman from the first sheet“, „the man from the second sheet“.
2. **Ne koristi „he“, „she“ i „they“ kad može da se pomeša.** Kod dva muškarca piši „the older man in the black coat“ i „the young man in the white shirt“.
3. **Napiši tačan broj ljudi:** „Exactly two people“.
4. **Odredi mesto:** ko je levo, ko desno, ko je bliže. Levo i desno je iz ugla gledaoca: „on the left side of the picture“.
5. **Odredi odnos visina:** „he is half a head taller“.
6. **Svakom posebno daj pogled, izraz i ruke.** Inače svi dobiju isti izraz.
7. **Opiši dodir tačno:** čija ruka i gde. „Her left hand rests on his forearm.“
8. **Oba lica vidljiva:** „Both heads fully visible and not covering each other.“
9. **Prostor sa obe strane:** „free space on the left and right“, da rame ili leđa ne ostanu odsečeni.
10. **Likovi neka se jasno razlikuju** po kosi, boji odeće i silueti. Slični se lako pomešaju.

**Šablon za dva lika**

```
[STIL ZA ISEČAK, isti kao za jednog lika]

Exactly two people. The first attached sheet is the woman, the second attached sheet is
the man. Keep each face, hair and build exactly as on its own sheet, do not mix them.

On the left side of the picture: the woman, in [clothes], [pose], looking [where],
[expression], [what her hands do].
On the right side of the picture: the man, in [clothes], half a head taller, [pose],
looking [where], [expression], [what his hands do].
They touch only here: [exact contact].

[Waist up / full body from head to shoes]. Both heads fully visible and not covering each
other. Free space above the heads and on both sides. Two arms and two hands per person.
```

**Primer koji nam je uspeo** (video `pismo`, tri priložene slike: ona, on, koverat):

```
The woman from the first sheet in her grey suit and the man from the second sheet in his
olive-grey greatcoat, 1946. Both heads fully visible and not covering each other. Waist up,
standing face to face in profile, the envelope from the third image held between them by
both, looking into each other's eyes, smiling through tears.
```

Jedina mana: njegova leđa su na ivici slike odsečena. Zato je u šablonu slobodan prostor sa obe strane.

### Kad likove spajaš u montaži

- Svima isto svetlo, ista strana svetla i ista visina kamere: „soft light from the left, camera at eye level“.
- Isti kadar za oboje: do pojasa i do pojasa, ne jedno celo telo i jedan portret.
- Jedan gleda desno, drugi levo. Ne okreći sliku kao u ogledalu ako lik ima ožiljak, razdeljak ili orden.
- Visinu uskladi prema očima, ne prema visini slike.

### Troje i više (preporuka, nije provereno)

- Najviše 3 glavna lica u jednoj slici. Ostali su u pozadini, okrenuti ili mali.
- Za porodicu ili grupu napravi najpre pojedinačne listove, pa parove, pa tek onda grupu.
- Dodeli mesta redom: „from left to right: ...“
- Ako se lica mešaju posle dva pokušaja, pređi na odvojene isečke.

## 7. Stvarne osobe

- **Stvarna osoba se ne generiše.** Koristi se njena prava fotografija. Dozvoljeni su isecanje, kontrast i crno-belo.
- Lice se ne menja, ne „oživljava“ se i osoba se ne stavlja u scenu koja se nije dogodila pred fotoaparatom.
- Za takve priče AI pravi samo **prazna mesta i predmete**: sobu, stanicu, stolicu sa ćebetom, sveću. Prazno mesto je često i jače.
- Izmišljeni likovi: „Fictional person, not resembling any real actor“. Ne navodi ime glumca kao uzor.
- U opisu objave napiši šta je AI ilustracija.

## 8. Video iz slike

Slika već kaže kako sve izgleda. **Prompt opisuje samo pokret.**
Za Google Flow (komande, redosled, primer sa vremenima) vidi [PROMPT-FLOW.md](skripte/strela-flow/PROMPT-FLOW.md) (kopija iz projekta `strela-flow`).
Za Kling (klip iz početne slike) vidi [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 4 (pravila) i odeljak 7 (prompt za klip).

- Najsigurniji je jedan pokret po klipu. Omni može i više radnji u 15 sekundi ako svaka ima vreme: `[3-5s] ...`.
- **Ruke opisuj po strani slike i daj im stalan zadatak:** „The hand on the left side of the picture always holds the mug.“
  „Left hand“ i „right hand“ model pomeša, pa predmeti zamene ruke.
- Kad nešto ulazi u drugi predmet, napiši šta nestaje iz vida: „the tip disappears inside the mug, below the rim“.
- Prvo probaj na 360p, pa tek onda 1080p. Svaki pokušaj je drugačiji, zato uvećaj i proveri ključni trenutak.
- Napiši i šta miruje: „the face stays the same, the background is still“.
- Izbegavaj okretanje cele glave, hodanje ka kameri i komplikovane prste.
- Kod dva lika pomera se jedan, drugi skoro miruje. Nema ukrštanja ni zagrljaja usred klipa.
- Odeljak 7 važi i ovde: fotografije stvarnih osoba se ne oživljavaju.
- **Broj ruka, šapa i rukava proveri pre generisanja**, i u prompt-u i na slici. Snežna kraljica: dve desne ruke na slici i tri šape mede u klipu,
  pa su slika i klip morali ponovo da se rade.
- **Izmena postojeće slike** umesto nove: „Keep the first image exactly as it is: same composition, pose, face, costume…. Change only two things“.
  Par za početak i kraj klipa je ista slika sa jednom izmenom („Change only the queen's facial expression“). Vidi AI-VIDEO-KLING, odeljak 5.

```
Animate the attached image. Camera: very slow push in, no shake.
The woman slowly lowers her eyes to the envelope; only her eyes and fingers move.
The man stays still. Soft dust drifts in the light. Same faces, same clothes, same
background from the first to the last frame. No new people, no text, no cuts.
```

## 9. Glas

- U tekst ide **samo ono što se izgovara**. Uputstvo za ton ide u posebno polje za stil. Ako ga alat nema, prvo probaj na jednoj rečenici da proveriš da li uputstvo čita naglas.
- Brojeve i skraćenice piši rečima: „hiljadu devetsto petnaesta“.
- Prazan red je pauza. Kratke rečenice zvuče bolje.
- Snimi 3 verzije istog teksta i izaberi po izgovoru imena i padeža.
- Stil koji nam odgovara:

```
warm, intimate and moving storyteller, restrained emotion, unhurried pace, clear Serbian
pronunciation, meaningful pauses between paragraphs, tender and hushed in the last lines
```

**Više glasova:** svaki lik ima svoj glas i svoj fajl. Naraciju i replike snimaj odvojeno, pa spoji u montaži.
Za naše klipove je obično dovoljan jedan pripovedač.

## 10. Muzika

- Uvek: „Instrumental only, no vocals“ i „leaves space for a narrator“.
- Navedi trajanje, 2 do 3 instrumenta, tempo, tonalitet i **jedan motiv koji se vraća**.
- Zatim vremena po scenama. Najvažnije je napisati gde muzika **utihne**.
- Ne navodi ime izvođača ni postojeću pesmu.

```
Instrumental only, no vocals, no choir. A deeply emotional cinematic underscore for a spoken
story, [1 minute 50 seconds] long. [Solo viola and felt piano, later warm strings]. Slow,
about [63] BPM, [G minor, ending in G major]. One simple five-note motif returns throughout.
Sparse, leaves space for a narrator. Music starts immediately at 0:00, no silent lead-in.
[0:00 - 0:08] Intro: [lonely viola plays the motif; loss].
[0:08 - 0:40] [Quiet determined pulse].
[0:40 - 1:20] [Noble lift, then it falls away].
[1:20 - 1:26] Near silence: one last note rings out.
[1:26 - 1:50] [Strings return, warm and grateful, final chord rings and fades].
```

U montaži je muzika 16 do 18 dB ispod glasa.

## 11. Poruka kad drugi AI piše promptove umesto tebe

Priloži ovaj fajl i tekst naracije, pa pošalji:

```
Pročitaj priloženi vodič i naraciju. Napravi promptove za generisanje slika za vertikalni
video 9:16.

Priča je: [izmišljena / istinita]. Epoha i mesto: [...]. Stil i boje: [...].
Likovi: [ime, godine, izgled, odeća, za svakog posebno].

Uradi ovim redom:
1. Napiši jedan zajednički blok stila za isečke i jedan za pozadine.
2. Napiši prompt za referentni list svakog izmišljenog lika i važnog predmeta.
3. Napravi tabelu scena: broj, rečenica iz naracije, šta se vidi, ko je u kadru,
   zajednička slika ili odvojeni isečci, koje reference prilažem i kojim redom.
4. Za svaku scenu napiši gotov prompt na engleskom, u posebnom bloku za kopiranje.
   Svaki mora da bude potpun sam za sebe, sa ubačenim stilom.

Ne izmišljaj činjenice, citate ni dokumente. Stvarne osobe ne generiši, za njih predloži
prazna mesta i predmete. Ne traži tekst u slikama. Ako ti nešto važno nedostaje, pitaj
pre nego što počneš.
```

Zatim **prvo napravi listove likova i odobri ih**, pa tek onda scene.

## 12. Provera pre nego što prihvatiš sliku

- [ ] Isto lice kao na listu, uporedi ih jedno pored drugog
- [ ] Tačan broj ljudi, ruku i prstiju
- [ ] Kod više likova: lice, kosa i odeća nisu zamenjeni među njima
- [ ] Cela glava sa kosom u kadru, ništa odsečeno sa strane
- [ ] Odeća i predmeti odgovaraju godini, nema modernih stvari
- [ ] Nema izmišljenih slova, oznaka i grbova
- [ ] Providnost je stvarna, a ne nacrtana šahovnica. Pogledaj na svetloj i tamnoj podlozi
- [ ] Nema belog ruba oko kose
- [ ] Ima mirnog mesta za tekst
- [ ] Sačuvani su prompt i reference uz sliku

## 13. Kad ne ispadne dobro

| Problem | Šta promeniti |
|---|---|
| Lice nije isto | Priloži list ponovo, dodaj „keep exactly the same face“, traži krupniji kadar |
| Likovi su zamenili lice ili odeću | Levo i desno, opis svakog u posebnoj rečenici, ili odvojeni isečci |
| Pojavila se treća osoba | „Exactly two people“, izbaci pominjanje drugih iz prompta |
| Oboje imaju isti izraz | Posebno napiši izraz i pogled za svakog |
| Čudne ruke | Jednostavnija poza, ruke van kadra ili nešto konkretno u njima |
| Dve desne ruke ili višak šapa | Prebroj ruke i šape pre generisanja, ne posle. Snežna kraljica: sliku i klip su morali ponovo da se urade |
| Odsečena glava ili rame | „free space above and on both sides“, širi kadar |
| Slika izgleda kao plastika | „natural skin, fine film grain, soft overcast light“, izbaci „perfect“ i „beautiful“ |
| Previše stvari u pozadini | Nabroj najviše tri predmeta, dodaj „upper third calm and empty“ |
| Popravljaš jedno, kvari se drugo | Vrati se na najbolju verziju i traži samo jednu izmenu: „change only..., keep everything else“ |
| Alat odbije zahtev | Ne zaobilazi zabranu. Ispričaj scenu drugačije: predmet, senka, prazno mesto |
