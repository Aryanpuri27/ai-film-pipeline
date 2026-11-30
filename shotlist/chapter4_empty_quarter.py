"""Chapter 4 'The Empty Quarter' shot list -> shots.json
Each shot: id, para (narration anchor), model (ltx|h3), refs (character ids), still (FLUX prompt), motion (i2v prompt).
Rule: every shot has an action and a motivated camera move. People: H3. Land, vehicles, objects, crowds: LTX."""
import json
from pathlib import Path

LOOK = ("cinematic film still, shot on 65mm film, anamorphic, natural light, haze, rich contrast, "
        "muted earthy palette, Dune (2021) cinematography, photorealistic, no text, no watermark")

CAST = {
    "thomas": "a thin sunburnt Englishman in his late thirties, short dark hair, small dark moustache, narrow face, "
              "wearing a plain white Arab thobe and a red-and-white checked headcloth with a black agal cord",
    "salih": "an older Omani Bedouin sheikh in his fifties, grey trimmed beard, deep-lined dark weathered face, "
             "faded indigo-brown robe, a white turban-style headcloth, a curved silver khanjar dagger at his belt",
    "guide": "a lean young Omani Bedouin guide in his twenties, short black beard, sharp eyes, faded brown robe, "
             "loose dark headcloth, bare feet, a rifle slung on his back",
    "philby": "a tall heavy-set Englishman in his late forties with a full greying beard and round steel spectacles, "
              "wearing a long brown Arab robe and a white headcloth",
    "thesiger": "a very tall lean Englishman in his mid thirties, prominent broken nose, close-cropped hair, deeply tanned, "
                "wearing a faded Bedouin shirt and a loose headcloth, a dagger at his waist",
    "phillips": "a broad-shouldered American man in his early thirties, crew-cut light brown hair, square jaw, "
                "sweat-stained 1950s khaki work shirt with rolled sleeves, aviator sunglasses pushed up on his head",
}

def S(id, para, model, still, motion, refs=()):
    return dict(id=id, para=para, model=model, refs=list(refs), still=f"{still}. {LOOK}", motion=motion)

SHOTS = [
    # P56 — the Empty Quarter (opens on music)
    S("c4_01", "P56", "ltx", "an endless sea of towering orange sand dunes to every horizon, raking low sunlight, one tiny human figure standing on the highest crest, extreme wide aerial",
      "Extreme wide aerial shot. The camera pulls back slowly and rises, revealing more and more dunes until the tiny figure on the crest is a speck. Wind streams fine sand off every ridge."),
    S("c4_02", "P56", "ltx", "aerial view along a razor-sharp dune ridge in the Empty Quarter, sand blowing off the crest in long golden plumes, deep shadows",
      "The camera flies fast and low along the dune ridge. Thick plumes of sand stream off the crest in the strong wind. Shadows race across the slopes."),
    S("c4_03", "P56", "ltx", "macro close-up of the crest of a dune, sand grains sliding down the slip face, heat shimmer above the sand, blazing sun",
      "Macro shot. A small avalanche of sand pours down the slip face of the dune. Heat shimmer ripples the air above. A black beetle scurries over the crest and disappears."),
    S("c4_04", "P56", "h3", "close-up of a weathered Bedouin hand reaching down toward hot sand under a blazing sun, cracked skin, the shadow of the hand on the sand",
      "The hand presses into the burning sand, flinches and pulls back sharply. The fingers rub together. Grains fall away. Handheld close-up."),
    # P57 — outsiders did not go there
    S("c4_05", "P57", "ltx", "a small Bedouin family caravan at the edge of the great dunes, a stone-lined well, women in black drawing water, camels kneeling",
      "Women haul a leather bucket up from the well on a rope and pour the water into a trough. Camels lower their heads to drink. A child runs between them. Slow lateral dolly."),
    S("c4_06", "P57", "h3", "an old Bedouin man in a faded robe and headcloth kneeling in the sand drawing a map with a stick, marking wells as small circles, a young Bedouin man in a faded brown robe and dark headcloth crouched beside him watching closely, 1930s Arabia, low sun",
      "The old man traces a route across the map with a stick, taps one spot twice and looks up at the young man, who nods slowly and points at another spot. Close two-shot, the camera drifts in.", ["guide"]),
    # P58 — Thomas sets out, December 1930
    S("c4_07", "P58", "ltx", "the coast of Dhofar at Salalah in 1930, coconut palms, a white beach, a mud-brick town, fifteen camels being loaded with goatskin water bags",
      "Men lift heavy water skins onto kneeling camels and pull ropes tight. A camel stands up, grumbling. Palm fronds sway in the sea breeze. Slow push in."),
    S("c4_08", "P58", "h3", "an Englishman in Arab dress and an older Omani sheikh face each other beside loaded camels, palm trees behind, morning light",
      "The Englishman steps forward and offers his hand. The sheikh studies him for a moment, then clasps it firmly. They both turn to look at the desert. Medium shot, slow dolly around them.", ["thomas", "salih"]),
    S("c4_09", "P58", "ltx", "close-up of a goatskin water bag being filled at a stone well, water pouring from a leather bucket, droplets catching the sun",
      "Water pours from the bucket into the goatskin bag, which swells and sags. Droplets splash and sparkle. A hand ties the neck of the bag shut."),
    S("c4_10", "P58", "ltx", "a small camel caravan leaving a coastal town and heading into barren brown mountains, seen from behind, long shadows",
      "The caravan walks away from the camera in single file toward the mountains. Dust rises from the camels' feet. The camera holds still as they grow smaller."),
    # P59 — the road to Ubar
    S("c4_11", "P59", "ltx", "a camel caravan walking through a corridor between two enormous dune walls, single file, riders in robes, golden light",
      "The caravan walks steadily from left to right through the dune corridor, every camel moving forward in the same direction. Sand drifts off the dune walls. The camera tracks with them."),
    S("c4_12", "P59", "h3", "a young Bedouin guide on a camel at the front of a caravan in the dunes, raising his arm",
      "The guide pulls his camel to a halt, slides down to the sand, walks three steps forward and points firmly to the north, calling out over his shoulder. The camera follows him handheld.", ["guide"]),
    S("c4_13", "P59", "ltx", "a wide pale track made of many faint parallel lines running straight between orange dunes toward the horizon, low sun, long shadows",
      "The camera pushes slowly forward along the ancient track toward the horizon. Wind lifts thin veils of sand across the faint parallel lines."),
    S("c4_14", "P59", "h3", "an Englishman in Arab dress standing beside his camel in the dunes, looking north, a sagging half-empty goatskin water bag hanging from the saddle in the foreground",
      "The Englishman stares north along the track, then lowers his eyes to the half-empty water bag. He touches it, his jaw tightens, and he turns away. The focus shifts from the bag to his face.", ["thomas"]),
    S("c4_15", "P59", "ltx", "macro close-up of a hand squeezing a nearly empty goatskin water bag, the leather wrinkled and dry",
      "The hand squeezes the water bag. Only a few drops dribble out of the neck and vanish into the sand."),
    # P60 — cold nights, burning days, rationing
    S("c4_16", "P60", "h3", "night in the desert, Bedouin men wrapped in cloaks huddled around a tiny fire of brushwood, stars, cold blue moonlight",
      "The men hold their hands to the small fire. Their breath shows in the cold air. One feeds a twig to the flames and sparks rise. Slow push in.", ["salih", "guide"]),
    S("c4_17", "P60", "h3", "an Englishman in Arab dress writing in a small leather notebook by firelight at night, sitting on the sand",
      "He writes quickly with a pencil, pauses, blows on his cold fingers, looks up at the dark dunes, then keeps writing. Firelight flickers on his face. Close-up.", ["thomas"]),
    S("c4_18", "P60", "ltx", "midday in the Empty Quarter, a caravan reduced to dark wavering shapes in heavy heat haze, a white blazing sun",
      "The caravan wavers and distorts in the heat haze as it walks toward the camera. The sun burns white. Long lens, slow and heavy."),
    S("c4_19", "P60", "h3", "close-up of a small brass cup half full of water being passed from hand to hand among Bedouin men",
      "One hand pours a small measure of water into the cup and passes it on. The next man drinks a single sip and passes it again. Nobody spills a drop.", ["salih"]),
    S("c4_20", "P60", "h3", "an older Bedouin sheikh kneeling on the sand reading camel tracks, his fingers touching the prints",
      "He traces a camel print with two fingers, picks up a pinch of sand, lets it fall in the wind, then lifts his eyes to the horizon with certainty. Low angle close-up.", ["salih"]),
    # P61 — Doha, never came back
    S("c4_21", "P61", "ltx", "close-up of an old 1930s hand-drawn map of Arabia on a sand-dusted leather case, a pencil in a hand",
      "The pencil draws a small cross on the map and writes a short note beside it. Sand blows across the paper. The hand folds the map away."),
    S("c4_22", "P61", "ltx", "a camel caravan climbing the face of a colossal dune, tiny against a pale sky, footprints trailing behind them",
      "The caravan climbs slowly up the huge dune in a diagonal line, the camels sinking into the soft sand with each step. Wind erases the footprints behind them."),
    S("c4_23", "P61", "ltx", "a camel caravan arriving at a 1930s Gulf coast town of low white houses, turquoise sea, dhows in the harbour, townspeople gathering",
      "The tired caravan walks into the town. People come out of doorways to stare. Children run alongside the camels. A dhow's sail moves in the harbour."),
    S("c4_24", "P61", "h3", "an exhausted Englishman in Arab dress on a camel at the edge of the sea, looking back over his shoulder toward the desert",
      "He turns in the saddle and looks back toward the dunes for a long moment. His expression is unreadable. Then he faces the sea. Slow push in on his face.", ["thomas"]),
    # P62 — Lawrence, airship, death 1935
    S("c4_25", "P62", "ltx", "rain streaming down a window of an English cottage study at dusk, a desk lamp, a large map of Arabia on the desk, bookshelves",
      "Rain runs down the window glass. The camera dollies slowly from the window across the desk toward the map in the lamplight."),
    S("c4_26", "P62", "h3", "a slight man seen from behind in silhouette in a 1930s study, leaning over a map of Arabia on a desk, lamplight, face not visible",
      "The man unrolls the map, flattens it with both hands, and slowly traces a line across the desert with one finger. He stays in shadow, face unseen. Over-the-shoulder shot."),
    S("c4_27", "P62", "ltx", "a detailed scale model of a 1930s rigid airship on a bookshelf, lamplight, dust in the air",
      "The camera dollies slowly past the airship model. Dust floats through the lamplight. Rain shadows from the window crawl over the model's silver skin."),
    S("c4_28", "P62", "ltx", "a 1930s motorcycle on a wet narrow English country lane between hedgerows, grey overcast sky, a rider in a leather coat",
      "The motorcycle speeds away down the wet lane and disappears around a bend. Spray kicks up from the wheels. The camera holds still as the sound fades."),
    # P63 — 'Atlantis of the Sands'
    S("c4_29", "P63", "ltx", "dusk over the dunes, a faint shimmering heat mirage on the far horizon shaped like the ghostly mud-brick towers and walls of an ancient Arabian fortress city, hazy and translucent, orange and violet sky",
      "The mirage city shimmers on the horizon, its towers wavering in the heat, then slowly dissolves into the sky as the camera pushes in."),
    S("c4_30", "P63", "ltx", "an old leather-bound book lying open on sand, wind turning its pages, fine sand blowing across the paper, golden evening light",
      "The wind flips the pages faster and faster. Sand pours across the paper and begins to bury the book. Close, low angle."),
    # P64 — Philby, rival, 1932
    S("c4_31", "P64", "h3", "a bearded Englishman in a brown Arab robe walking briskly through the courtyard of a 1930s mud-brick palace in Riyadh, guards with rifles",
      "He strides through the courtyard, robe swinging, guards stepping aside. He stops, crumples a letter in his fist, and keeps walking. The camera tracks backward in front of him.", ["philby"]),
    S("c4_32", "P64", "ltx", "a large camel caravan by moonlight crossing silver dunes, many camels and riders, cold blue night, a tall man walking on foot ahead of them",
      "The caravan moves steadily across the moonlit dunes from left to right. The tall man walks ahead, leading. Breath clouds rise from the camels. Slow crane down."),
    S("c4_33", "P64", "h3", "a tall bearded Englishman in round spectacles and a brown robe walking at night in the cold desert, moonlight",
      "He pulls his robe tighter against the cold and keeps walking, eyes fixed ahead, breath steaming. He glances at a compass in his hand. Tracking close-up.", ["philby"]),
    # P65 — Wabar legend
    S("c4_34", "P65", "h3", "Bedouin guides telling a story around a campfire at night, one man gesturing dramatically with his hands, faces lit orange",
      "The storyteller sweeps his arm upward to the sky and brings it crashing down. The listeners lean in. Sparks fly up from the fire. Slow circling shot.", ["guide", "philby"]),
    S("c4_35", "P65", "ltx", "a legendary ancient Arabian city of tall mud-brick tower houses and palm gardens in the desert, built of red earth, under a blood-red sky, streaks of fire falling from the clouds, apocalyptic, dreamlike",
      "Fire streaks down from the red clouds onto the castles. Towers burst into flame and smoke rolls across the desert. The camera slowly pushes in."),
    # P66 — the craters
    S("c4_36", "P66", "ltx", "a line of camels and men cresting a high dune and stopping at the top, seen from below, bright sky",
      "The men reach the crest and stop dead, one by one, staring down at something below them. Their robes flap in the wind. Low angle."),
    S("c4_37", "P66", "ltx", "two wide shallow bowl-shaped meteorite craters in flat desert sand, low raised rims scattered with black glassy slag and dark cinders, half filled with drifted sand, wide high aerial view, harsh light",
      "The camera pushes slowly over the edge of the dune to reveal the two black-rimmed craters below. The wind drops. Total stillness."),
    S("c4_38", "P66", "h3", "a bearded Englishman in spectacles walking slowly down into a sand crater littered with black glassy rocks",
      "He slides and walks down the slope into the crater, then stops and turns in a slow circle, taking it in. The camera follows him down from behind, then swings round to his face.", ["philby"]),
    # P67 — meteorite
    S("c4_39", "P67", "ltx", "macro close-up of a hand lifting a lump of shiny black glassy rock from the sand, pitted and bubbled, sunlight",
      "The hand lifts the black glass and turns it slowly in the sunlight. Its bubbled surface glints. Sand trickles off it."),
    S("c4_40", "P67", "ltx", "two hands lifting a heavy rust-red chunk of meteoric iron out of the sand",
      "The hands strain to lift the heavy rusted iron out of the sand. Grains pour off it. It is turned to show its dense pitted surface."),
    S("c4_41", "P67", "h3", "a bearded Englishman in spectacles standing in a crater, slowly looking up at the sky, harsh light",
      "He holds the black glass in one hand and slowly lifts his eyes to the empty sky. A small, stunned smile. Slow push in to a close-up.", ["philby"]),
    # P68 — the fireball
    S("c4_42", "P68", "ltx", "a clear night sky thick with stars over silent dunes, the Milky Way, deep blue",
      "One single bright meteor streaks slowly across the starry sky from upper left toward the dunes, a single glowing head with one long fiery tail, growing brighter. Only one object in the sky. The camera holds still."),
    S("c4_43", "P68", "ltx", "the moment of a meteorite impact in the desert at night, a blinding white flash lighting the dunes",
      "A single blinding white flash on the horizon lights up the whole dark desert. A huge dome of sand and dust bursts outward and upward, glowing orange from inside, then rolls toward the camera. No sparks, no fireworks."),
    S("c4_44", "P68", "ltx", "macro close-up of sand melted into glowing orange molten glass, cooling and cracking, night",
      "The molten glass glows orange, then slowly cools to black, cracking and crackling. Smoke curls up."),
    S("c4_45", "P68", "ltx", "dawn over two fresh craters in the desert, thin smoke rising from them, silent and still",
      "Thin smoke drifts up from the craters in the dawn light. Sand settles. The camera rises slowly into the sky."),
    # P69 — Thesiger at Shisr, 1946
    S("c4_46", "P69", "ltx", "a low limestone hill with a crude crumbling stone fort on top, below it a deep cleft in white rock with a well, desert edge, 1940s",
      "A slow crane down from the ruined fort to the dark mouth of the well in the white rock. Wind moves the dry grass."),
    S("c4_47", "P69", "h3", "a very tall lean Englishman in Bedouin clothes with Bedouin companions watering camels at a well, hauling a leather bucket on a rope",
      "He hauls the rope hand over hand and swings the bucket to a camel, which drinks greedily. A companion laughs and slaps the camel's neck. Medium shot, handheld.", ["thesiger"]),
    S("c4_48", "P69", "h3", "a very tall Englishman in Bedouin clothes at a desert well, glancing up toward a ruined stone fort on the hill above",
      "He glances up at the ruin, shields his eyes for a moment, shrugs, and turns back to the camels. The ruin stays out of focus behind him.", ["thesiger"]),
    # P70 — oil geologists 1948
    S("c4_49", "P70", "ltx", "1948 oil geologists in khaki shirts and pith helmets with a battered truck at a desert well, hauling up a bucket, camels nearby",
      "Two sweating men haul the rope up from the well together, struggling. The bucket comes up half empty. One of them kicks the dust in frustration."),
    S("c4_50", "P70", "h3", "a 1940s oil geologist in a khaki shirt sitting on the running board of a truck writing in a logbook, a ruined fort on the hill behind him",
      "He writes a line in the logbook, glances back at the ruin over his shoulder, shakes his head and snaps the book shut."),
    S("c4_51", "P70", "ltx", "looking down into the dark mouth of a deep well in a cleft of white limestone, a frayed rope hanging into the darkness",
      "The camera pushes slowly down toward the dark well opening. The rope sways. Darkness swallows the frame."),
    # P71 — Thesiger crosses the sands
    S("c4_52", "P71", "ltx", "a tiny line of a few Bedouin and a very tall Englishman with camels walking across colossal dunes, extreme wide, late afternoon",
      "The small group walks across the enormous dune field from right to left. Their long shadows stretch out. The camera drifts slowly sideways."),
    S("c4_53", "P71", "h3", "a very tall Englishman in Bedouin clothes sitting by a camel at night in the desert, writing in a notebook by a small lantern",
      "He writes, stops, and rests his head back against the camel's side, looking up at the stars. The camel shifts and chews. Close, warm light.", ["thesiger"]),
    S("c4_54", "P71", "ltx", "the dark well in the white limestone cleft below a ruined stone fort on a low hill, the desert beyond, golden light",
      "The camera rises slowly up out of the cleft past the well, revealing the ruined fort above, then the whole empty desert beyond it."),
    # P72 — Phillips at Marib, 1951
    S("c4_55", "P72", "ltx", "1951 archaeological excavation at Marib in Yemen, a massive curved oval wall of finely cut ancient limestone blocks, ten metres high, half buried in sand, a row of tall ancient stone pillars nearby, American workers with shovels and wheelbarrows, small figures for scale",
      "Workers shovel sand away from the great curved wall and push wheelbarrows. Dust rises. The camera cranes slowly along the wall."),
    S("c4_56", "P72", "h3", "a broad-shouldered American man in a sweat-stained 1950s khaki shirt directing workers at an excavation, ancient stone wall behind",
      "He points at a section of the wall, shouts an instruction, wipes his forehead with his forearm and pulls down his sunglasses. Medium shot.", ["phillips"]),
    S("c4_57", "P72", "ltx", "armed tribesmen with rifles appearing along the top of a desert ridge, silhouetted against the bright sky",
      "One by one, armed men rise into view along the ridge and stand still, watching. Their robes move in the wind. Long lens."),
    S("c4_58", "P72", "ltx", "1950s expedition trucks being loaded in a hurry at a dig site, equipment thrown in, men running, dust",
      "Men throw crates into the trucks and jump aboard. The trucks lurch away, leaving equipment behind in a cloud of dust."),
    # P73 — trucks, 84 tracks, 1953
    S("c4_59", "P73", "ltx", "two 1950s expedition trucks with huge balloon tyres grinding up a steep dune, sand spraying from the wheels",
      "The trucks claw their way up the dune, engines straining, sand spraying high from the spinning wheels. Low angle, the camera tracks with them."),
    S("c4_60", "P73", "h3", "an American man in a 1950s khaki shirt standing up on the back of a truck in the desert, looking through binoculars",
      "He raises the binoculars, scans the horizon, then lowers them slowly with a grin and shouts to the driver. Low angle.", ["phillips"]),
    S("c4_61", "P73", "ltx", "aerial view of a flat desert plain cut by dozens of parallel camel tracks running straight toward the horizon",
      "A slow aerial push forward along the dozens of parallel tracks, all running toward the distant horizon. Two small trucks follow them far below."),
    # P74 — the dunes stop them
    S("c4_62", "P74", "ltx", "a 1950s truck stuck in deep soft sand at the foot of a gigantic dune wall, wheels buried",
      "The wheels spin and dig deeper, spraying sand. The truck sinks to its axles. Men jump down and start pushing, but it does not move."),
    S("c4_63", "P74", "h3", "an American man in a sweaty khaki shirt standing beside a stuck truck, staring up at a towering wall of dunes",
      "He stops pushing, steps back and looks up at the enormous dunes. His shoulders drop. He takes off his sunglasses. Slow push in.", ["phillips"]),
    # P75 — too big to search; from above
    S("c4_64", "P75", "ltx", "sunset over the Empty Quarter, deep tyre tracks leading toward a wall of dunes, being slowly filled by blowing sand",
      "Wind blows sand across the tyre tracks and slowly fills them in until they disappear. The sun sinks. Close, low angle."),
    S("c4_65", "P75", "ltx", "the Empty Quarter at dusk seen from very high above, endless dunes, the curve of the Earth beginning to appear",
      "The camera rises straight up, higher and higher, until the dunes become a pattern and the curve of the Earth appears at the horizon."),
]

if __name__ == "__main__":
    out = Path(__file__).parent
    json.dump({"cast": CAST, "look": LOOK, "shots": SHOTS}, open(out / "shots.json", "w"), indent=1)
    from collections import Counter
    c = Counter(s["model"] for s in SHOTS)
    print(len(SHOTS), "shots", dict(c), "| refs used:", sorted({r for s in SHOTS for r in s["refs"]}))
