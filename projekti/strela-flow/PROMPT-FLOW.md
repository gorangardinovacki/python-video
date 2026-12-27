# Žena, čaj i strela: prompt za Google Flow

Uzor: Instagram video naloga AYTÉNIA, 15 sekundi. Ključni kadrovi su u `uzor-kljucni-kadrovi.jpg`.
Podaci o Flow-u provereni 25. 12. 2026. 

**Provereno:** promptovi iz odeljaka 3 i 4 su pušteni preko API-ja (početni kadar gpt-image, video Omni Flash 1.2) i daju
`out/strela-i-caj.mp4`. U samom Flow-u nisu probani, ali je model isti. Odeljci 5 i 6 nisu probani.

---

## 1. Šta se dešava u uzoru

Jedan neprekidan kadar, kamera potpuno miruje. Humor je u tome što ona **ne reaguje**.

| Vreme | Radnja |
|---|---|
| 0,0 do 0,8 | Sedi prekrštenih nogu, šolja se puši, pogled uvis i u stranu |
| 0,8 do 1,1 | Strela uleti i zabode se u rame |
| 1,1 do 2,2 | Ništa. Ni trzaj |
| 2,2 do 3,2 | Polako spusti pogled na strelu |
| 3,2 do 5,2 | Slobodnom rukom uhvati strelu, blag osmeh |
| 5,2 do 6,0 | Izvuče je |
| 6,0 do 7,0 | Okrene vrh ka šolji |
| 7,0 do 10,2 | Meša čaj strelom |
| 10,2 do 11,7 | Izvadi strelu, zadovoljan osmeh |
| 11,7 do 12,5 | Odbaci je u stranu, van kadra |
| 12,5 do 13,2 | Ruka se vraća na naslon, šolja ide ka usnama |
| 13,2 do 15,0 | Otpije gutljaj |

**Zvuk:** pesma traje do 12,9 s i tu se naglo prekine. Gutljaj je skoro u tišini. To je pola šale, zadrži ga.
Po prepoznatim stihovima pesma je „The Hanging Tree“ iz filma Igre gladi.

**Dve greške u uzoru koje naš prompt ispravlja:**
- Strela uleti sa leve strane, a zabodena je kao da je došla sa desne.
- Strela ima metalni vrh na oba kraja.

## 2. Šta Flow očekuje

**Model:** Omni Flash 1.2. Pravi klip do 15 s uz pretplatu, do 10 s bez nje. Drugi model, Veo 3.1 Lite, ide samo do 8 s.
Vodiči na internetu za Veo 3 i 3.1 su uglavnom zastareli za Flow.

**Redosled detalja** koji Google navodi za Omni:

1. Kadar i pokret kamere
2. Stil
3. Svetlo
4. Mesto
5. Radnja

Redosled nije obavezan, ali ga naš prompt prati. Radnja je najduža, a zvuk i ograničenja su na kraju.

**Jezik i komande**

| Šta hoćeš | Kako se piše |
|---|---|
| Jezik prompta | Engleski, to Google preporučuje |
| Mirna kamera | `static`, `locked off`, `fixed` |
| Bez rezova | `one continuous shot, no jump cuts` |
| Vreme radnje | `[0-1s] ...` ili `After 3 seconds, ...` |
| Lik ili slika iz projekta | `@` i ime |
| Zvučni efekat | `SFX: ...` |
| Zvuk prostora | `Ambient noise: ...` |
| Bez muzike | `No music, just realistic real world sound.` |
| Zabrane | Običnom rečenicom na kraju. Posebno polje za negativni prompt ne postoji |

Oznake `SFX:` i `Ambient noise:` potiču iz Google vodiča za Veo. Za Omni nisu posebno navedene, ali su običan tekst i ne smetaju.
Tačna granica dužine prompta nije objavljena.

**Slika već opisuje izgled.** Kad daš početni kadar, tekst treba da opiše pokret i ne sme da protivreči slici.

## 3. Korak 1: početni kadar

Najvažniji korak. Lice, odeća i kompozicija u videu biće onakvi kakvi su ovde.

1. U Flow-u izaberi **Image**, model Nano Banana (najnoviji ponuđen), format **9:16**.
2. Dodaj character sheet i nazovi ga `Lik`.
3. Nalepi prompt:

```
Hand-drawn editorial illustration in exactly the same drawing style as the attached character sheet: confident dark ink outlines, fine cross-hatching, warm muted flat colours with soft shading, slight paper grain. Not a photograph, not 3D. One single full-bleed vertical picture, not a character sheet, no border, no text.

The attached sheet is the identity reference. Keep exactly the same woman: same face, warm dark brown eyes, dark blonde hair pinned up in a loose messy bun with small loose strands, thick small gold hoop earrings, same sturdy build. Keep exactly her outfit: long tattered dark navy coat with wide lapels and brass buttons, cream mud-splattered blouse, brown leather belt with a square brass buckle, wide cream mud-splattered trousers, dark navy low block-heel shoes with small bows, long thick rust-red knitted scarf wrapped around her neck with one fringed end hanging down over her left shoulder (right side of the picture).

Full-body shot, straight on, camera at chest height. She sits in the centre on a massive weathered wooden armchair with a high back, like a rough throne. Her whole body is visible from the top of her hair to her shoes, with free space above her head, below her shoes and on both sides.

She leans back, relaxed and regal, legs crossed, left leg over right. Her right hand, on the left side of the picture, rests on the armrest and holds a dented metal mug of steaming tea by its handle, upright, the opening clearly visible. Her left hand, on the right side of the picture, hangs loosely over the end of the other armrest, empty. Her left upper arm and shoulder on the right side of the picture are clearly visible beside the scarf. Chin slightly raised, she looks up and past the viewer to the right, calm, bored and unimpressed, mouth closed.

Behind her, drawn in the same ink style but softer and paler: a muddy medieval battlefield after the battle, puddles reflecting the sky, a torn dark red banner on a pole on the left, small fires, columns of dark smoke, ruined castle towers on the horizon. Dusk, purple and golden sky, warm orange rim light from the fires on her hair and coat, soft clear light on her face.

Exactly one person, two arms, two hands with five fingers each, two legs. No arrow, no weapons, no writing.
```

Prompt je pisan za naš sheet (`ref/lik.png`) i u njegovom crtanom stilu. U Flow-u umesto „the attached sheet“ napiši `@Lik`.
Za drugi lik promeni pasus koji počinje sa „The attached sheet...“.

**Napravi 4 verzije i izaberi po ovome:**
- [ ] Lice isto kao na listu
- [ ] Vidi se cela, od kose do cipela
- [ ] Šolja u ruci na **levoj** strani slike, druga ruka prazna
- [ ] Levo rame (desno na slici) je vidljivo, tu ide strela
- [ ] Pet prstiju na obe ruke
- [ ] Nema strele

## 4. Korak 2: glavni prompt, 15 sekundi

Podešavanja: **Video → Frames → Omni Flash 1.2 → 9:16 → 15 s**. Slika iz koraka 1 ide u **Add start frame**.
End frame ostavi prazan, jer prelaz između dva kadra radi samo do 10 s.

```
One continuous shot, no jump cuts. Static, locked-off camera, fixed full-body framing. The framing never changes from the first frame to the last: no zoom, no pan.

Animate the attached illustration. Keep its hand-drawn look for the whole video: dark ink outlines, fine cross-hatching, warm muted colours, paper grain. It must never turn into a photograph or 3D. Same face, same blonde bun, same clothes, same chair and same background throughout. Dusk light with warm orange rim light from the fires. Natural, fluid, realistic human movement.

The two hands have fixed jobs and never swap. The MUG HAND is the hand on the left side of the picture: it holds the mug by the handle from the first frame to the last and always stays on the left half of the picture. The ARROW HAND is the hand on the right side of the picture: it is empty at the start, and it is the only hand that ever touches the arrow. The mug is never passed to the other hand and never floats.

Deadpan dark comedy. The woman stays regal, unhurried and completely unbothered. Only the arrow is fast; everything she does is slow and precise.

[0-1s] She sits still and looks past the camera. Steam rises from the mug.
[1-2s] One arrow flies in very fast from the upper right edge of the picture and thuds into the padded shoulder of her coat on the right side of the picture, just outside the red scarf. It stays stuck there, its feathers pointing to the upper right. She does not flinch, does not blink, her expression does not change.
[2-3s] She slowly turns her head and lowers her eyes to look at the arrow, mildly annoyed.
[3-5s] The arrow hand rises from the right armrest and calmly closes its fingers around the wooden shaft. A faint amused smile.
[5-6s] The arrow hand pulls the arrow out of the coat in one smooth, effortless move towards the right. No blood. The mug hand stays still on the left with the mug.
[6-7s] Still holding the arrow, the arrow hand moves across in front of her chest to the left, feathers up, metal tip down, and lowers the metal tip straight down through the open top of the mug into the tea. The tip disappears inside the mug, below the rim; only the wooden shaft and the feathers stay visible. The mug hand brings the mug slightly towards her belt to meet it.
[7-10s] The arrow hand stirs the tea with the arrow as if it were a spoon, slow small circles, while she looks down into the mug. During all the stirring the metal tip stays hidden inside the mug and the shaft leans against the inside of the rim; the arrow is never beside or in front of the mug. The mug stays steady and upright in the mug hand.
[10-12s] The arrow hand lifts the arrow out of the tea, swings back to the right and, with her satisfied little smile, casually tosses it out of the picture past the right edge. The arrow is gone. The mug hand keeps holding the mug on the left.
[12-13s] The empty arrow hand comes back to rest on the right armrest while the mug hand raises the mug from the left to her lips.
[13-15s] The rim of the mug touches her lips. She closes her eyes, tilts the mug up and takes a long, peaceful sip. She holds this pose until the end.

In the background the smoke drifts slowly, the torn banner and the fringe of the scarf move gently in the wind, the small fires flicker, a few loose strands of her hair stir.

SFX: a short whoosh and a dull thud when the arrow hits, a soft tug of cloth when she pulls it out, light metallic clinking while she stirs, one quiet sip at the end.
Ambient noise: low wind and distant crackling fire.
No music, just realistic real world sound. No speech.

There is exactly one arrow in the whole video. It has one metal tip at the front and brown feathers at the back. Exactly one person, two arms, two hands. The mug never leaves the hand on the left side of the picture. No text.
```

**Šta je popravilo rezultat**
- **Ruke opisuj po strani slike, ne kao „left hand“ i „right hand“.** U prvoj probi su šolja i strela zamenile ruke. Kad smo im
  dali imena (`MUG HAND`, `ARROW HAND`) i stalni zadatak, greška se nije ponovila ni u jednom od četiri pokušaja.
- **Napiši šta se više ne vidi.** U jednom pokušaju je vrh strele bio pored šolje. Pomoglo je „the tip disappears inside the
  mug, below the rim“.
- **Isti prompt ne daje uvek isti rezultat.** Uvek uvećaj ključni trenutak pre nego što prihvatiš klip.

**Kako da potrošiš manje kredita:** prvo probaj na 360p dok radnja ne bude dobra, pa istu verziju pusti na 720p i uradi
upscale na 1080p. Google cene: do 10 s 1 kredit po sekundi na 360p, a 3 na 720p. Sekunde od 11. do 15. su skuplje.
Tačnu cenu proveri u Flow-u pre pokretanja.

## 5. Rezervna varijanta: dva klipa

Za nalog bez pretplate, ili ako model preskače radnje u 15 sekundi. Manje radnji po klipu znači i manje grešaka.

**Klip A, 7 s.** Isti početni kadar i isti prompt, ali vremenski deo zadrži samo do `[6-7s]`, i dodaj:

```
In the last frame the tip of the arrow is inside the mug, the hand on the right side of the picture holds the shaft, and
she looks down into the mug.
```

Iz reda `SFX:` izbaci zveckanje i gutljaj, jer se dešavaju tek u drugom klipu.

**Klip B, 8 s.** Kao **start frame** stavi poslednji kadar klipa A, u punoj rezoluciji. Prompt:

```
One continuous shot, no jump cuts. Static, locked-off camera, fixed full-body framing.
Keep the look of the start frame: same face, hair, clothes, chair, light and background.

Deadpan dark comedy. The woman is elegant, unhurried and completely unbothered.

The hand on the left side of the picture always holds the mug. The hand on the right side of the picture always
holds the arrow. They never swap.

[0-3s] She stirs the tea with the arrow like with a spoon, slow small circles, looking down
into the mug. The metal tip stays hidden inside the mug.
[3-5s] She lifts the arrow out of the tea and, with a satisfied little smile, casually tosses
it out of the picture to the right.
[5-6s] The empty hand returns to rest on the right armrest while the other hand raises the mug
to her lips.
[6-8s] She closes her eyes and takes a long, peaceful sip. She holds this pose until the end.

The smoke drifts slowly, the banner and the fringe of her scarf move gently in the wind, the
fires flicker.

SFX: light metallic clinking while she stirs, one quiet sip at the end.
Ambient noise: low wind and distant crackling fire.
No music, just realistic real world sound. No speech.

There is exactly one arrow, with one metal tip and brown feathers at the back. After it leaves
the picture it does not return. Exactly one person, two arms, two hands. No text.
```

## 6. Kad ne ispadne dobro

Ako je klip skoro dobar, ne kreći ispočetka. Omni može da ispravi gotov klip kratkim nalogom. Menjaj jednu stvar i uvek
dodaj `Keep everything else the same.`

| Problem | Nalog ili izmena |
|---|---|
| Trgne se kad je pogodi strela | `She does not react to the arrow at all. Keep everything else the same.` |
| Kamera se približava | `The camera is completely fixed. Keep everything else the same.` |
| Ostane druga strela u ramenu | `Remove the arrow from her shoulder after she pulls it out. Keep everything else the same.` |
| Vrh na oba kraja strele | `The arrow has only feathers at the back end. Keep everything else the same.` |
| Preskače radnje ili žuri | Rezervna varijanta sa dva klipa |
| Šolja promeni ruku | Novi pokušaj, sa rukama opisanim po strani slike |
| Lice se promeni | Bolji početni kadar, sa krupnijim i oštrijim licem |
| Meša perjem umesto vrhom | Dodaj u `[6-7s]`: `feathers up, metal tip down` |

**Ako Flow odbije scenu zbog strele u ramenu,** ne zaobilazi zabranu. Promeni šalu: strela se zabode u drveni naslon
pored njenog ramena, a ona je izvuče i promeša čaj. Vizuelno je skoro isto, a niko nije pogođen. U tom slučaju
zameni `[1-2s]` i `[5-6s]`:

```
[1-2s] One arrow flies in very fast from the upper right edge of the picture and thuds into the
wooden back of the chair, right beside her left shoulder. It stays there, feathers pointing to
the upper right. She does not flinch, does not blink, her expression does not change.
[5-6s] She pulls the arrow out of the wood in one smooth, effortless move.
```

## 7. Montaža i objava

- Muziku dodaj posle, iz Instagram biblioteke. **Prekini je na oko 13. sekundi**, tačno pre gutljaja.
- Gutljaj ostavi sa zvukom vetra i vatre.
- Izvezi u 1080x1920. Naslovna: trenutak kad meša čaj strelom.
- Ideja je tuđa, pa je lepo da u opisu označiš autora: „inspirisano videom @...“. Još bolje, dodaj nešto svoje, na primer
  džezvu i fildžan umesto metalne šolje, ili opanke i šajkaču umesto kaputa.
- Označi da je video napravljen pomoću AI.
- Zvuk iz Omnija je tih. U `strela-i-caj.mp4` je već pojačan.
- Prompt je za izmišljen lik. Ako je sheet napravljen po stvarnoj osobi, nemoj da je stavljaš u ovu scenu.

## 8. Izvori

- [Google Flow: pravljenje videa](https://support.google.com/flow/answer/16353334)
- [Google Flow: modeli i mogućnosti](https://support.google.com/flow/answer/16352836)
- [Google Flow: krediti](https://support.google.com/flow/answer/16526234)
- [Google Flow: jezik i ograničenja](https://support.google.com/flow/answer/16353544)
- [Google DeepMind: vodič za Omni promptove](https://deepmind.google/models/gemini-omni/prompt-guide/)
- [Google AI Studio: Omni dokumentacija](https://aistudio.google.com/docs/omni)
- [Google Cloud: vodič za Veo 3.1](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)
