"""Isecci za Koliko predaka, stil Dostupno. Svi ljudi su izmisljeni."""
import json
V="1024x1536";K="1024x1024";S="1536x1024"
P=[
("beba",K,"One happy baby about eight months old in a plain knitted romper, sitting, looking straight at the viewer with big curious eyes, two arms and two legs."),
("roditelji",V,"A young married couple in a 1980s portrait, waist up, standing close together, plain shirt and plain blouse, gentle smiles, looking at the viewer. Exactly two people, natural arms. Cut by the bottom edge."),
("babe-dede",S,"Four grandparents in one row, waist up, two elderly women with headscarves and two elderly men with caps, simple 1950s village clothes, dignified faces looking at the viewer. Exactly four people. Cut by the bottom edge."),
("preci",S,"A large village family portrait from about 1900 in the Balkans: about fifteen people of all ages in folk dress, sitting and standing in three rows, serious faces looking at the viewer, like an old studio photograph. Cut by the bottom edge."),
("gomila",S,"A dense huge crowd of hundreds of ordinary medieval people in simple wool clothes, hoods and headscarves, seen from slightly above and from the front, small faces, filling a wide low shape, cut flat by the bottom edge."),
("dnk",V,"One tall vertical DNA double helix model made of metal and glass balls and rods, scientific laboratory model, complete."),
("kockice",V,"One human hand with a plain shirt sleeve reaching down from the top edge, just releasing two white dice with black dots that fall below the hand."),
("slagalica",K,"A square jigsaw puzzle of blank white pieces, assembled, with exactly one piece missing in the middle, seen from the front."),
("globus",V,"One antique terrestrial globe on a wooden stand, front view, continents visible without any labels."),
("drvo",V,"One mighty very old oak tree with a wide rich crown and large exposed roots, front view, complete."),
("tri-zene",V,"Three generations of women standing in a row holding hands: an elderly grandmother in a headscarf, a middle-aged mother and a young girl about ten, full length, seen from behind, plain long dresses. Exactly three people."),
("pramajka",V,"One prehistoric woman seen from behind, standing, long dark curly hair, fully covered with a long hide cloak, carrying a small child wrapped in hide whose head looks over her shoulder. Full length."),
("praotac",V,"One prehistoric man seen from behind, standing, curly dark hair, fully covered with a long hide cloak, holding a long wooden staff in one hand. Full length."),
("hromozom",K,"One Y chromosome as seen in a scanning electron microscope: a short soft grainy Y-shaped body, three-dimensional."),
("jabuka",K,"One perfect apple with a leaf and one clean bite taken out of it, front view."),
("knjiga",S,"One large old open church register book with completely blank aged pages and a leather binding, and one quill pen lying across it, front view slightly from above."),
("seljak",V,"A Balkan villager around 1820, about fifty, large moustache, tall lambskin cap, embroidered vest and white linen shirt, arms crossed, slightly confused raised eyebrows, looking at the viewer, waist up. Exactly two arms. Cut by the bottom edge."),
("nakovanj",S,"One old blacksmith's anvil on a wooden stump with a heavy hammer lying on it, front view."),
("lekovi",S,"A group of old glass medicine bottles and a small porcelain mortar, blank labels, front view."),
("sablje",K,"Two old curved cavalry sabres crossed, front view."),
("cinija",S,"One empty old wooden bowl with a wooden spoon and a few bread crumbs, seen slightly from above."),
("koliba",S,"One small old wooden village hut buried in deep snow, thick snow on the roof and icicles, front view."),
("ruke",S,"Two hands of a young couple tenderly holding each other, one arm from the left edge in a linen sleeve and one arm from the right edge in an embroidered sleeve. Exactly two hands."),
("kolona",V,"Seven people of different ages and from different centuries walking away from the viewer in a line one behind another, from a prehistoric figure far ahead to an early twentieth century villager nearest, all fully clothed, seen from behind, the nearest one is the largest and holds a burning lantern."),
("porodica",S,"A family of five from three generations sitting close together behind a wooden table, laughing and talking over an old open photo album, front view: grandmother, father, mother, teenage girl, small boy. Exactly five people. Cut by the bottom edge."),
("kocka",K,"One large single white die with black dots, slightly turned so that three faces are visible."),
]
ST={"predmet":"Isolated photographic cut-out for an editorial paper collage. Strictly black and white, pure neutral grey tones without any colour, very high contrast, crisp deep blacks and bright whites, fine photographic detail, magazine press-photo look. Transparent background, clean exact cut-out edge along the contour, no white outline, no border, no cast shadow, no ground. No text, no letters, no digits, no logos, no watermark. Whole subject visible unless said that an edge cuts it."}
json.dump({"stil":ST,"slike":[{"id":i,"vrsta":"predmet","size":z,"prompt":p} for i,z,p in P]},open("slike.json","w",encoding="utf8"),ensure_ascii=False,indent=1); print(len(P))
