# Sredstva za „Lažni glas” (reel, 1080×1920)

Written for: ChatGPT (ili drugi generator slika), uz ljudski pregled. Svaki fajl dobija ID iz tabele i ime koje počinje tim ID-jem.

## Opšta pravila za sve slike

- Stil: ravan papirni kolaž, mutne tačne ivice, blaga tekstura papira, meka senka, bez konturnih linija. Ista paleta kroz sve: tamnoplava, ljubičasta, senf, topla bež, prigušena crvena.
- Bez teksta, slova, brojeva, logotipa i čitljivih natpisa na bilo kom predmetu.
- Bez modernih brendova i bez stvarnih, prepoznatljivih ljudi. Lica su izmišljena.
- Likovi: **PNG sa stvarnom providnošću** (alfa kanal, pravi providni pikseli, ne šahovnica). Glava i ramena ili cela figura, ceo kadar, dovoljno prostora iznad glave (bar 10% visine). Lice se ne seče.
- Pozadine: **neprovidne**, bez ljudi, 2160×3840 px (9:16). Ostavi mirniji deo gore (prve trećine) i dole za tekst.
- Svaki lik je različit od ostalih likova u susednim scenama. Nijedan fajl se ne ponavlja između susednih scena, čak ni sa drugom pozadinom.

## Likovi (PNG, providno)

| ID | Scena | Opis | Dimenzija | Prompt (engleski, kopirati) |
|---|---|---|---|---|
| L01 | plač (4–18 s) | Žena srednjih godina, zabrinuto sluša telefon uz uvo, pogled spušten, osećaj straha. Ramena i glava, gleda pravo u kameru. | 1600×2000 | "Cut-paper collage illustration, flat shapes, soft paper texture, soft drop shadow, no outlines. A woman in her 40s, head and shoulders, holding a phone to her ear, worried expression, eyes lowered, muted navy and plum palette. Transparent background, full head with space above. No text." |
| M01 | porodični snimak (18–36 s) | **JPG**, pravougaona „fotografija” sa dvoje odraslih i jednim detetom u prirodnoj kući, topla nostalgija. Ovo je jedina fotografija u kadru, bez providnosti. | 1600×1900 | "Vintage family snapshot style, cut-paper collage, warm faded colours, two adults and a child smiling in a living room, slightly tilted instant-photo feel, no text on the photo." |
| L02 | prava mama (50–68 s) | Mama, topao osmeh, pogled u kameru, bez tragova straha. Različita od L01 i od L03/L04. | 1600×2000 | "Cut-paper collage illustration, flat shapes, soft paper texture, soft drop shadow. A warm, calm mother in her 60s, head and shoulders, gentle smile, warm sunset palette (peach, ochre). Transparent background, full head with space above. No text." |
| L03 | šifra (68–86 s) | Prva osoba za stolom, u profilu ili tri četvrtine, zamišljena, pokret šapata. Različita od L02. | 1400×1800 | "Cut-paper collage illustration, a young man in profile, head and shoulders, leaning slightly forward as if whispering, calm daytime palette. Transparent background. No text." |
| L04 | šifra (68–86 s) | Druga osoba za stolom, žena, sluša i nagnuta ka L03. Ista scena, drugi lik. | 1400×1800 | "Cut-paper collage illustration, a young woman in three-quarter view, head and shoulders, listening attentively, calm daytime palette. Transparent background. No text." |

Napomena: L03 i L04 su u istoj sceni, ali nisu dva ista lika. Ako ih želiš kao jednu grupu, pošalji ih kao dva odvojena PNG-a.

## Pozadine (neprovidne, 2160×3840)

| ID | Scena | Opis | Prompt (engleski, kopirati) |
|---|---|---|---|
| B01 | hook (0–4 s) | Mračna spavaća soba noću, mesec kroz prozor, tiho. Mesto za telefon u sredini. | "Cut-paper collage, a dark bedroom at night, moonlit window, deep navy and violet, quiet and tense. No people, no text. Full 9:16 frame." |
| B02 | plač (4–18 s) | Tamna kuhinja ili hodnik noću, nazirući se gradske zgrade kroz prozor. | "Cut-paper collage, a dim kitchen at night, a window showing a small city skyline with lit windows, plum and navy palette. No people, no text. Full 9:16 frame." |
| B03 | porodični snimak (18–36 s) | Noćno nebo sa mesecom iznad malog grada, talasna linija za talas zvuka. Hladna tamna paleta. | "Cut-paper collage, a night sky over a quiet town, large soft moon, faint wave-like cloud shapes, navy and indigo. No people, no text. Full 9:16 frame." |
| B04 | prava mama (50–68 s) | Topao zalazak sunca, tople boje, mirno, prostor gore za tekst. | "Cut-paper collage, a warm sunset sky with soft peach and ochre clouds, calm and reassuring, no people, no text. Full 9:16 frame." |
| B05 | šifra (68–86 s) | Dnevna soba ili terasa, dan, sto u prvom planu, prozor sa svetlom. | "Cut-paper collage, a bright daytime living room or terrace, wooden table in the foreground, sunlit window, soft blue and cream palette. No people, no text. Full 9:16 frame." |
| B06 | kraj (104–120 s) | Pastelno nebo sa brdima i suncem, topla završnica. | "Cut-paper collage, a pastel sky with a soft sun and rolling hills, warm and hopeful, no people, no text. Full 9:16 frame." |

## Šta ostaje ugrađeno (ne treba generisati)

- Telefon, mesec, sunce, drvo, brda, kuća, ikone (katanac, novčić), govorni oblačići, traka, talas (bars), pozadine u tamnoj mreži i tamnocrvena pozadina sa prstenom. Njih kolaz već crta.
- Ako želiš da zamenim i ta, javi.

## Šta vraćaš u zip

```
lazni-glas-sredstva.zip
  img/
    L01-zena-slusa.png
    M01-porodicni-snimak.jpg
    L02-mama.png
    L03-muskarac-saputa.png
    L04-zena-slusa.png
    B01-spavaca-soba.png (ili .jpg)
    B02-kuhinja-noc.png
    B03-nebo-noc.png
    B04-zalazak.png
    B05-dnevna-soba.png
    B06-pastelno-nebo.png
  manifest.json
  napomene.txt
```

- **manifest.json:** za svaki fajl: ID, putanja, generator, prompt koji si stvarno koristio, sha256 heš, i da li je providnost proverena (PNG sa alfa kanalom: da/ne).
- **napomene.txt:** šta si izmenio u odnosu na prompt, i šta je neuspelo (na primer, ruke ili kosa).
- Provera pre slanja: otvori svaki PNG na svetloj i tamnoj podlozi i proveri da ima providnih piksela. Proveri da je lice celo.
