"""Spisak isecaka -> slike.json. Stil Dostupno: crno-belo, pun kontrast, providna pozadina."""
import json
# id, velicina, opis
V="1024x1536";K="1024x1024";S="1536x1024"
P=[
("ruka-papir",V,"One human hand and forearm in a dark suit sleeve rising vertically from the bottom edge, holding up one large completely blank white paper card, landscape, facing the viewer."),
("usta",S,"A close-up of one human mouth with slightly parted lips speaking, cut out as an oval collage piece, only lips and a little skin around."),
("lupa",V,"One human hand and forearm in a dark suit sleeve rising from the bottom edge, holding up one large old magnifying glass with clear empty glass."),
("vaga",V,"One antique brass balance scale with two empty pans hanging perfectly level, front view, on a tall column base."),
("zena-misli",V,"A woman around thirty-five in a dark blazer, waist up, puzzled, looking up, one hand touching her chin, the other arm folded; exactly two arms. The lower body is cut by the bottom edge."),
("covek-ledja",V,"A man in a dark suit seen from behind, waist up, scratching the back of his head with one hand, the other arm hanging down; exactly two arms. Cut by the bottom edge."),
("prst-levo",S,"One human hand with a dark suit sleeve entering from the right edge, index finger pointing left."),
("uroboros",K,"One realistic snake forming a perfect circle and biting its own tail, seen from above, the middle of the ring is empty."),
("hrcak",K,"One small hamster running inside a metal exercise wheel on a stand, side view."),
("hram",S,"The ruin of an ancient Greek temple: a row of six broken Doric columns with a part of the entablature, front view, cut flat at the bottom."),
("sto",V,"An ancient Greek wooden writing table seen from the front with papyrus scrolls spread over it, one burning clay oil lamp, and an empty wooden stool pulled back in front of it. No people."),
("filit-stoji",V,"A full-length extremely thin, frail ancient Greek man in a long himation, seen from behind, leaning into strong wind, his cloak blowing sideways to the right, two heavy lead balls tied with rope to his ankles, sandals, face not visible, exactly two arms and two legs."),
("faraon",V,"The head and shoulders of an ancient Egyptian granite statue of a young Ptolemaic king with a striped nemes headdress, front view, slightly damaged stone, cut by the bottom edge."),
("svici",S,"A large pile of rolled papyrus scrolls, some partly unrolled and blank, front view."),
("lampa",K,"One ancient Greek clay oil lamp with a small burning flame, side view."),
("sova",V,"One owl with wide-open round eyes sitting on a short branch, facing the viewer."),
("tanjir",S,"One ancient clay plate with untouched bread, olives and a piece of cheese, seen slightly from above."),
("mesec",K,"One full moon, a perfect disc with clear craters."),
("olovo",S,"Two heavy dull lead balls joined with a short piece of coarse rope, front view."),
("stela",V,"One ancient Greek marble gravestone stele with a triangular pediment and a completely blank smooth front, front view, a little cracked, cut flat at the bottom."),
("tabla",S,"One old school blackboard in a wooden frame, completely blank dark surface with faint chalk dust, front view, perfectly level."),
("kreda",V,"One human hand and forearm in a dark suit sleeve rising from the lower right, holding a piece of white chalk as if writing up to the left."),
("knjige",V,"A tall leaning stack of about ten thick old mathematics books with blank spines, front view."),
("masina",K,"A complicated old mechanical calculating machine with many gears and a crank, front view, no digits."),
("pinokio",V,"A classic carved wooden marionette boy in the style of old Italian 19th-century book illustration, not a cartoon and not a film character: plain wooden head in exact side profile facing right with a short round stub of a nose, tall pointed paper hat, simple paper ruff collar, plain tunic, waist up, visible wooden joints, both arms hanging down. Cut by the bottom edge."),
("nos",S,"One long straight thin smooth turned wooden rod, perfectly horizontal, with a rounded right end, spanning almost the whole width."),
("devojcica",V,"An eleven-year-old schoolgirl seen from behind, waist up, two braids, plain sweater, school backpack, one arm raised high as if to answer a question, the other arm down; exactly two arms, face not visible. Cut by the bottom edge."),
("telefon",V,"One human hand and forearm in a dark suit sleeve rising from the bottom edge, holding a modern smartphone upright with a completely blank white screen facing the viewer, one thumb on the edge."),
]
ST={"predmet":"Isolated photographic cut-out for an editorial paper collage. Strictly black and white, pure neutral grey tones without any colour, very high contrast, crisp deep blacks and bright whites, fine photographic detail, magazine press-photo look. Transparent background, clean exact cut-out edge along the contour, no white outline, no border, no cast shadow, no ground. No text, no letters, no digits, no logos, no watermark. Whole subject visible unless said that the bottom edge cuts it."}
json.dump({"stil":ST,"slike":[{"id":i,"vrsta":"predmet","size":z,"prompt":p} for i,z,p in P]},open("slike.json","w",encoding="utf8"),ensure_ascii=False,indent=1); print(len(P))
