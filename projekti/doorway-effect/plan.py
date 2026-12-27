"""Isecci za Doorway Effect, stil Dostupno. Svi ljudi su izmisljeni; Radvanski se ne prikazuje."""
import json
V="1024x1536";K="1024x1024";S="1536x1024"
Z="The same woman in every picture: about thirty-five, dark chin-length bob haircut, striped long-sleeve shirt, plain dark trousers, natural kind face. Exactly one person, two arms, two hands. "
P=[
("vrata-otvorena",V,"One old wooden interior door standing wide open in its complete wooden door frame, front view, the opening in the frame is empty and transparent. Complete, nothing else."),
("vrata",V,"One closed old panelled wooden interior door in its complete wooden door frame, brass handle, front view, complete."),
("zena-stoji",V,Z+"Standing still full length, facing the viewer, one finger on her lips, eyes looking up to the side, she has just forgotten something."),
("zena-misli",V,Z+"Close portrait from the chest up, one hand scratching her head, puzzled raised eyebrows, looking up. Cut by the bottom edge."),
("zena-sleze",V,Z+"From the waist up, shrugging with both open palms raised at her sides, funny helpless look straight at the viewer. Cut by the bottom edge."),
("sto",S,"One plain wooden dining table with an empty top, only one coffee cup on it, front view, complete with four legs."),
("polica",V,"One tall wooden shelf unit with books, a vase and a small plant, spines without any text, front view, complete."),
("lampa",V,"One old hanging ceiling lamp with an enamel shade and a long cable that goes up to the top edge, seen slightly from below."),
("univerzitet",S,"One grand old brick university building with a tall central dome and stairs, generic invented architecture, front view, complete."),
("covek-kutija",V,"One young man, a volunteer in an experiment, plain sweater and trousers, walking in side view to the right, carrying one small closed cardboard box with both hands, full length. Exactly one person, two arms, two legs."),
("mozak",S,"One realistic human brain, anatomical museum model, side view, complete."),
("film",K,"One old metal film reel with a long strip of blank film unrolling from it to the side, complete."),
("knjiga-vrata",S,"One large thick open book lying flat with blank pages, and a small closed wooden door in a door frame standing upright in the middle fold of the book, surreal collage, front view slightly from above."),
("noga",S,"A woman's two legs in plain dark trousers and simple flat shoes from the knees down, in side view, one foot is stepping over a raised wooden door threshold. Exactly two legs. Cut by the top edge."),
("laptop",S,"One open laptop computer, front view, with a completely blank plain white screen, complete."),
("sporet",V,"One old enamel kitchen stove with a cooking pot and a kettle on it, front view, complete."),
("fotelja",K,"One comfortable old armchair with a small floor lamp next to it, front view, complete."),
("makaze",V,"One pair of large old metal household scissors, slightly open, standing vertically with the blades up, complete."),
("zena-vraca",V,Z+"Full length, seen from behind, walking away from the viewer."),
("pescanik",V,"One old wooden hourglass with sand running, front view, complete."),
("naucnici",S,"Three scientists standing side by side, two women and one man of different ages, white lab coats, one of them holds a clipboard, serious curious faces, waist up. Exactly three people. Cut by the bottom edge."),
("zena-glava",V,Z+"Portrait from the chest up, looking up worried at a huge wobbly pile of everyday things balanced on top of her head: books, an alarm clock, a kettle, a shopping bag, a toy car, a laundry basket. Her arms are not visible. Cut by the bottom edge."),
("kljucevi",K,"One ring with three old house keys, complete."),
("sat",K,"One old round alarm clock with two bells, the dial has only plain lines and hands without digits, front view, complete."),
("kesa",V,"One paper grocery bag full of bread, vegetables and milk, no text, front view, complete."),
("racuni",K,"One messy pile of opened envelopes and folded paper bills without any readable text, complete."),
("zena-nosi",V,Z+"Full length, tired but gentle face, standing and carrying in her arms a pile of things that is far too big: folded laundry, a child's teddy bear, a grocery bag, books, a small school backpack hangs on her shoulder. Emotional documentary photograph."),
]
ST=json.load(open("../koliko-predaka-dostupno/slike.json",encoding="utf8"))["stil"]
json.dump({"stil":ST,"slike":[{"id":i,"vrsta":"predmet","size":z,"prompt":p} for i,z,p in P]},open("slike.json","w",encoding="utf8"),ensure_ascii=False,indent=1); print(len(P))
