# Podešavanje: novi računar

Ovo je kontrolna lista za računar na kome nema ništa od ovoga. Verzije su one sa kojih je rad tekao 26. 12. 2026. na Windows 10 Pro (10.0.19045). Svaka provera ima komandu.

**Jedna važna stvar pre svega:** `docs/` sam po sebi ne pravi video. Za kolaž treba i kod alata kolaz iz repozitorijuma, a za klipove i slike ključevi i Higgsfield nalog. Ako se prenese samo `docs/`, dobija se znanje, skripte i nalozi, ali ne i motor.

## 1. Programi

| Program | Verzija na kojoj je rađeno | Provera | Napomena |
|---|---|---|---|
| Python | 3.13.7 | `python --version` | Za `.venv` u korenu repozitorijuma |
| Node.js | 24.15.0 | `node -v` | Potreban za Higgsfield CLI |
| npm | 11.12.1 | `npm -v` | Dolazi uz Node |
| ffmpeg i ffprobe | 9.1, gyan.dev „full build“ | `ffmpeg -version` i `ffprobe -version` | Dodati u PATH. Full build ima libx264 i AAC |
| Git for Windows | bilo koja novija | `git --version` | Komande u ovim dokumentima pišu se za **Git Bash** |
| Google Chrome ili Edge | bilo koji | | Higgsfield prijava se otvara u browseru |

Python na Windows: pri instalaciji označiti „Add python.exe to PATH“.

## 2. Repozitorijum i `.venv`

```
git clone https://github.com/gorangardinovacki/python-video.git "AI Video Python"
cd "AI Video Python"
```

**Upozorenje:** na GitHub-u je samo jedan početni commit. Rad od 22. do 26. 12. (`kolaz/production.py`, izmene u `cli.py`, `core/evaluate.py`, `mcp_server.py`, `pipeline.py`, testovi, `docs/`, `projekti/`) nije u git-u. Zato se repozitorijum kopira ceo, sa radnim stablom, a ne klonira. Ako nema kopije, treba je napraviti na starom računaru (`git status` i kopiranje foldera).

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e .[all]
.venv\Scripts\python.exe -m pip install numpy opencv-python-headless pillow faster-whisper onnxruntime fonttools
```

Verzije paketa na kojima je rađeno: numpy 2.5.5, opencv-python-headless 5.1.0.95, pillow 13.0.0, faster-whisper 1.2.1 (ctranslate2 4.9.4, av 19.1.0), onnxruntime 1.32.0, moderngl 5.13.0, pydantic 2.14.4, fonttools (za pravljenje Roboto varijanti).

**Provera:**

```
.venv\Scripts\kolaz.exe doctor              # proverava ffmpeg, enkodere i GPU; otvara svaki enkoder
.venv\Scripts\python.exe -m pytest -q       # ocekivano 130 do 131 test, oko 10 do 20 s
```

## 3. Dve kopije alata kolaz (važno)

Na ovom računaru je postojala druga kopija u `C:\Users\Goran\Documents\PythonVideo`, a `.venv` je bio podešen da je učitava. Posledica: `kolaz.exe` nije video nove komande (`--production`, `kolaz rules`) i render nije imao popravku brojača.

Pravilo:

```
# iz korena repozitorijuma, ne iz foldera projekta:
.venv\Scripts\python.exe -m kolaz validate projekti\ime\scenario.json
# ili sa PYTHONPATH (Git Bash):
export PYTHONPATH="C:/Users/Goran/Documents/AI Video Python"
```

Da se vidi koja kopija se učitava: `.venv\Scripts\python.exe -c "import kolaz; print(kolaz.__file__)"` mora da pokaže fajl u repozitorijumu. Preusmeravanje `.venv` na taj fajl nije urađeno (pitanje ostalo bez odgovora).

## 4. `.env` i ključevi

1. Kopirati `.env.example` u `.env` u korenu repozitorijuma. `.env` je u `.gitignore` i ne sme u git.
2. Upisati ključeve odmah posle `=`, bez razmaka i navodnika:

| Promenljiva | Gde se pravi | Za šta |
|---|---|---|
| `OPENAI_API_KEY` | platform.openai.com/api-keys | Slike, prvi servis. Na dan 26. 12. nalog nije imao kredita (greška 429 `credit_balance_exhausted`) |
| `APIMASTER_API_KEY` | konzola na apimaster.ai | Slike, rezervni servis; model `gpt-image-2.6-sunburst` |
| `APIMASTER_BASE_URL` | već upisano u `.env.example` | `https://apimaster.ai/v1` |
| `GEMINI_API_KEY` | aistudio.google.com/apikey | Glas (`gemini-3.8-flash-tts`), muzika (`lyria-4`), provera izgovora |

**Pravila:** ključevi se ne ispisuju (ni delimično), ne šalju u chat, ne idu u git. Skripte ih čitaju iz fajla. `slike.py` na grešku ispisuje samo šifru greške (`poruka()`), jer poruka servisa ume da sadrži deo ključa. Pre prvog pravog poziva proveriti bez troška: `.venv\Scripts\python.exe -X utf8 projekti\ime\slike.py --provera`.

Ako se ključ ikad slučajno ispiše, zameniti ga u konzoli servisa, a ne samo obrisati fajl.

## 5. Higgsfield (samo za AI video klipove)

```
npm i -g @higgsfield/cli           # verzija 1.2.5
higgsfield auth login              # otvara browser; prijava se radi tamo
higgsfield workspace list          # uzeti ID radnog prostora
higgsfield workspace set <ID>      # bez ovoga svaka komanda javlja da nema izabranog prostora
higgsfield account                 # krediti i transakcije
higgsfield model list --video      # modeli i cene
```

CLI ima aliase `higgsfield`, `higgs` i `hf`. Token od prijave se nikad ne ispisuje.

Radni prostor na kome je rađeno: „Private“, starter plan. ID nije u dokumentima, uzima se iz `workspace list`.

**Ograničenje:** starter plan pušta najviše dva posla istovremeno. Treći se odbija (`rate_limit_reached`, `concurrent_jobs_limit: 2`) i ne naplaćuje se. Vidi [AI-VIDEO-KLING.md](AI-VIDEO-KLING.md), odeljak 3.

### Skillovi za Higgsfield

Instalacija se pokreće iz korena repozitorijuma i piše u `.claude/skills/`:

```
npx --yes skills add higgsfield-ai/skills -p -a claude-code -s '*' -y
```

Instalater označava neke skillove kao rizične, a `higgsfield-websites` kao kritičan. Za klipove je dovoljan `higgsfield-generate`. Ostale je moguće ukloniti. Spisak i zapis o tome: [SKILOVI-I-TRIKOVI.md](SKILOVI-I-TRIKOVI.md), odeljak 1.

## 6. Naši skillovi i fontovi

- **`kolaz-collage-video`:** kopirati `docs/skillovi/kolaz-collage-video/SKILL.md` u `.claude/skills/kolaz-collage-video/SKILL.md` u repozitorijumu. Taj skill čita `docs/PRODUKCIJA.md`.
- **`Goran1` i `Tamara1`:** kopirati `docs/skillovi/Goran1/SKILL.md` i `docs/skillovi/Tamara1/SKILL.md` u `~\.claude\skills\Goran1\` i `~\.claude\skills\Tamara1\`. Opisi u njima pominju putanju `Documents\Video Editing\my-video`, koja nije deo ovog repozitorijuma.
- **Roboto Black:** `docs/skripte/fontovi/Roboto-Black.ttf` (licenca `OFL.txt` u istom folderu). `montaza.py` čita `projekti\jefimija\assets\fonts\Roboto-Black.ttf`. `naslovna.py` i `stori.py` traže font u Windows fontovima i u projektima ispod `..`. Kolaž projekti čitaju `assets\fonts\` u svom folderu (`PRODUKCIJA.md`, `--font Roboto`).

## 7. Prvi projekat na novom računaru

1. `kolaz doctor` je zelen.
2. `pytest` prolazi.
3. `slike.py --provera` javlja da su ključevi učitani (bez troška).
4. Kopirati projekat iz `docs/skripte/` (vidi [skripte/README.md](skripte/README.md)) u `projekti/<ime>/`, pa pokrenuti `validate` nad njegovim scenarijem. Ako javi grešku o fontu, dodati font iz prethodnog koraka.
5. Probni render: `kolaz render scenario.json --draft`. Ako je draft prošao, final je moguć.

## 8. Windows zamke koje smo sreli

- **Konzola i UTF-8:** Python na Windows-u puca na slovima „Č“ i „ž“ u cp1252. Pokretati sa `-X utf8`, ili postaviti `PYTHONIOENCODING=utf-8`.
- **Git Bash i putanje:** `/tmp` i `/c/...` se pretvaraju samo u argumentima programa, ne u skriptama. U skriptama koristiti relativne putanje ili `C:/...`.
- **faster-whisper** je pao na grešku u PyAV-u (`open() got an unexpected keyword argument 'metadata_errors'`). Rešenje: radna kopija 16 kHz mono PCM16, učitana kao `float32` niz i predata modelu.
- **Pokretanje na računaru bez CUDA-e:** faster-whisper traži CUDA biblioteku. Koristiti `device="cpu"` i `compute_type="int8"`.
- **VS Code i premeštanje foldera:** ako je fajl iz foldera otvoren u editoru, Windows ne dozvoljava premeštanje foldera. Zatvoriti tab, premestiti, pa ponovo otvoriti iz novog mesta.
- **Stari tab u VS Code-u** može da napiše stari folder nazad posle premeštanja. Otvarati fajlove iz `projekti/`.
- **Git sync** je u VS Code-u isključen (`.vscode/settings.json`: `git.enabled: false`). Git iz terminala radi.

## 9. Šta treba proveriti pre prvog pravog filma

- [ ] `kolaz doctor` zelen
- [ ] `pytest` prolazi
- [ ] `.env` popunjen, `slike.py --provera` prolazi
- [ ] `higgsfield account` pokazuje kredite (samo ako se radi AI video)
- [ ] `ffmpeg -version` iz Git Bash-a radi
- [ ] Fontovi su na mestu
- [ ] Ovaj dokument je pročitan do kraja
