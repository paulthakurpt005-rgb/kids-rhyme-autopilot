from __future__ import annotations
import hashlib
import json

THEMES = {
 "animals": ("Little Animal Parade", "नन्हे जानवरों की सैर", ["bunny", "lion", "elephant", "monkey"], ["rabbit", "lion", "elephant", "monkey"], ["खरगोश", "शेर", "हाथी", "बंदर"]),
 "space": ("Rocket to the Moon", "चंदा तक रॉकेट", ["rocket", "moon", "star", "planet"], ["rocket", "moon", "star", "planet"], ["रॉकेट", "चंदा", "तारा", "ग्रह"]),
 "weather": ("Rainbow Rain Dance", "रंग-बिरंगी बारिश", ["raindrop", "sunshine", "rainbow", "cloud"], ["raindrop", "sunshine", "rainbow", "cloud"], ["बूँद", "सूरज", "इंद्रधनुष", "बादल"]),
 "numbers": ("Count Along Friends", "गिनती वाले दोस्त", ["one", "two", "three", "four"], ["one", "two", "three", "four"], ["एक", "दो", "तीन", "चार"]),
 "vehicles": ("Busy Little Wheels", "चलती प्यारी गाड़ियाँ", ["bus", "train", "car", "truck"], ["bus", "train", "car", "truck"], ["बस", "रेल", "कार", "ट्रक"]),
 "nature": ("Garden of Tiny Wonders", "नन्हा प्यारा बगीचा", ["flower", "butterfly", "tree", "bee"], ["flower", "butterfly", "tree", "bee"], ["फूल", "तितली", "पेड़", "मधुमक्खी"]),
}

CHARACTER_POOLS = {
 "animals": ["Pip the red panda", "Momo the otter", "Kiki the koala", "Tavi the turtle", "Bobo the penguin", "Nia the fox", "Rumi the raccoon", "Lulu the lamb", "Zuzu the zebra", "Pogo the puppy", "Mimi the mouse", "Toto the toucan"],
 "space": ["Nova the rover", "Comet the star", "Mira the moon sprite", "Orbit the robot", "Zing the alien", "Cosmo the cat", "Astra the astronaut", "Pico the planet", "Luma the comet", "Rex the rocket pilot", "Tiki the satellite", "Blinky the moon bug"],
 "weather": ["Sunny the sun sprite", "Drip the raindrop", "Prism the rainbow", "Puff the cloud", "Breezy the kite", "Misty the dew fairy", "Flash the firefly", "Dewey the frog", "Skippy the puddle duck", "Glimmer the snowflake", "Whirly the windmill", "Poppy the umbrella"],
 "numbers": ["Uno the counting fox", "Duo the twin stars", "Trix the number bot", "Quattro the kite", "Penta the panda", "Six the cricket", "Seven the squirrel", "Eight the octopus", "Nono the narwhal", "Ten the tiny dragon", "Digit the robot", "Countess the cat"],
 "vehicles": ["Rumble the red bus", "Whistle the train", "Zip the little car", "Digger the tractor", "Skye the rescue helicopter", "Ferry Finn", "Rocket the race kart", "Milly the mail van", "Chug the steam engine", "Bree the bicycle", "Tug the boat", "Zoom the scooter"],
 "nature": ["Fern the forest sprite", "Buzzy the bee", "Flutter the butterfly", "Acorn the squirrel", "Petal the flower fairy", "Moss the tiny troll", "Clover the rabbit", "Dandy the dandelion", "Willow the tree spirit", "Berry the ladybug", "Pollen the hummingbird", "Sprout the seedling"],
}

THEME_PRODUCTION = {
 "animals": {"world": "sunlit storybook forest and friendly farm trail", "palette": "warm coral, leaf green, honey gold", "sound": "ukulele, hand claps, woodblock, warm bass, bird calls and playful flute fills"},
 "space": {"world": "glowing observatory, colorful planets and a soft nebula playground", "palette": "deep indigo, teal, violet and luminous gold", "sound": "celesta, bright synth plucks, soft electronic percussion, round bass and sparkling arpeggios"},
 "weather": {"world": "rain-washed pastel town, giant puddles and a rainbow sky", "palette": "aqua, sky blue, lemon yellow and rainbow accents", "sound": "marimba, kalimba, brushed percussion, water-drop foley and airy flute"},
 "numbers": {"world": "oversized playful learning park with tactile number sculptures", "palette": "primary brights balanced with clean pastel backgrounds", "sound": "piano, pizzicato strings, claps, crisp kick, bass and counting call-and-response"},
 "vehicles": {"world": "miniature city, winding roads, station, harbor and construction yard", "palette": "cobalt, orange, mint and sunny yellow", "sound": "bouncy brass, snare brushes, engine-like rhythmic foley, bass and playful piano"},
 "nature": {"world": "lush enchanted garden with macro flowers, dew and tiny pathways", "palette": "emerald, lavender, peach and soft gold", "sound": "acoustic guitar, bells, shaker, soft hand percussion, birdsong and warm bass"},
}

CONCEPTS = [
 ("The Missing Melody", "mystery hunt", "Find the musical notes hidden around the world"),
 ("The Great Giggle Race", "playful challenge", "Complete a friendly obstacle course together"),
 ("A Tiny Rescue Mission", "teamwork adventure", "Help a small friend reach a safe, cozy home"),
 ("The Upside-Down Picnic", "comic surprise", "Prepare a silly picnic when everything gets mixed up"),
 ("The Magical Color Trail", "discovery quest", "Follow changing colors through three playful places"),
 ("The Moonlight Parade", "musical procession", "Build a parade with a big group dance finale"),
 ("The Secret Garden Door", "wonder discovery", "Grow a surprising garden through teamwork"),
 ("The Wobbly Bridge", "problem solving", "Work together to cross a silly moving bridge"),
 ("The Bubble Machine", "visual spectacle", "Repair a bubble machine and celebrate its shapes"),
 ("The Friendly Shadow Show", "imagination play", "Turn shadow shapes into a friendly performance"),
 ("The Great Shape Hunt", "learning quest", "Find shapes hidden in an imaginative environment"),
 ("The Lost Little Drum", "music adventure", "Follow a rhythm clue to reunite a drum with its band"),
 ("The Cloud Castle Party", "fantasy celebration", "Build a floating party space and invite friends"),
 ("The Helpful Helpers Club", "community story", "Complete small acts of kindness around the neighborhood"),
 ("The Surprise Splash Day", "water play", "Discover a safe splash park with playful water effects"),
 ("The Starry Sleepover", "gentle bedtime journey", "Prepare a cozy star-themed sleepover and wind down"),
]

def _pick(seed: str, label: str, values: list[str]) -> str:
    digest = hashlib.sha256((seed + "|" + label).encode("utf-8")).hexdigest()
    return values[int(digest[:12], 16) % len(values)]

def make_song(theme: str, language: str, seed: str, history: list[dict] | None = None,
              fmt: str = "long", trend_report: dict | None = None) -> dict:
    if theme not in THEMES:
        raise KeyError(theme)
    if language not in ("en", "hi"):
        raise ValueError("language must be 'en' or 'hi'")
    history = history or []
    pool = CHARACTER_POOLS[theme]
    recent_characters = {name for item in history[-8:] for name in item.get("characters", [])}
    available = [name for name in pool if name not in recent_characters] or pool
    ranked = sorted(available, key=lambda name: hashlib.sha256((seed + name).encode()).hexdigest())
    characters = ranked[:3]
    concept = _pick(seed, "concept", [json.dumps(item, ensure_ascii=False) for item in CONCEPTS])
    concept_title, story_type, premise = json.loads(concept)
    identity = hashlib.sha256((theme + "|" + concept_title + "|" + "|".join(characters)).encode()).hexdigest()[:16]
    used_signatures = {item.get("signature") for item in history[-60:]}
    if identity in used_signatures:
        # Deterministic salt changes the character/concept selection without random output.
        return make_song(theme, language, seed + "|novelty-retry|" + str(len(used_signatures)), history, fmt, trend_report)
    en_base, hi_base, en_items, _, hi_items = THEMES[theme]
    if language == "en":
        title = f"{concept_title}: {characters[0].split(' the ')[0]}'s {en_base}"
        lines = [
            f"Come along, the day is bright,",
            f"{characters[0].split(' the ')[0]} has a plan just right!",
            f"{characters[1].split(' the ')[0]} brings a clue to see,",
            f"{characters[2].split(' the ')[0]} says, 'Come along with me!'",
            "Step by step, we try together,",
            "Little friends can do whatever!",
            "Clap the beat and sing it loud,",
            "We did it, friends — hooray, we're proud!"
        ]
        chorus = ["Hey-ho, here we go!", "Tap your toes and watch us glow!", "Hey-ho, sing and play!", "Friends make magic every day!"]
        desc = f"An original {story_type} sing-along for preschool children. {premise}. Characters: {', '.join(characters)}."
        localized_characters = characters
    else:
        title = f"{concept_title}: {characters[0].split(' the ')[0]} की {hi_base}"
        lines = [
            "आओ मिलकर धूम मचाएँ,",
            f"{characters[0].split(' the ')[0]} संग कदम बढ़ाएँ।",
            f"{characters[1].split(' the ')[0]} लाया एक इशारा,",
            f"{characters[2].split(' the ')[0]} ने सबको पुकारा।",
            "मिलकर हमने राह बनाई,",
            "हँसी खुशी की धुन बजाई।",
            "ताली बजाओ, गाओ साथ,",
            "दोस्ती से बनती हर बात!"
        ]
        chorus = ["हे हो, चलो चलें!", "गाते-गाते आगे बढ़ें!", "हे हो, झूमो आज!", "मिलकर हर दिन बने खास!"]
        desc = f"बच्चों के लिए मौलिक {story_type} बालगीत। {premise}. पात्र: {', '.join(characters)}."
        localized_characters = characters
    story_beats = [
        {"section": "hook", "action": f"Fast close-up reveal: {characters[0]} discovers the central problem.", "edit": "quick 1-2 second hook, expressive reaction"},
        {"section": "verse_1", "action": f"{characters[1]} arrives with a clue; establish the world and objective.", "edit": "wide establishing shot then character close-ups"},
        {"section": "verse_2", "action": f"{characters[2]} joins; a playful obstacle changes the plan.", "edit": "match cuts on musical beats, clear screen direction"},
        {"section": "chorus", "action": "All characters perform a distinct signature dance with synchronized gestures.", "edit": "wide group shot, rhythmic cuts, visual refrain"},
        {"section": "bridge", "action": "A surprising visual payoff resolves the challenge through teamwork.", "edit": "brief slow-down, reaction close-ups, then rising pace"},
        {"section": "finale", "action": "Celebrate in a transformed environment with a new group formation.", "edit": "hero wide shot, joyful finale, clean end card"},
    ]
    editing_direction = {
        "style": "professional preschool music-video language; polished 3D feature-animation look",
        "pacing": "hook immediately; vary shot length with musical energy; faster chorus cuts; calmer bridge; strong finale",
        "camera": ["wide environment reveal", "character close-up", "low-angle hero shot", "tracking action shot", "overhead choreography shot"],
        "transitions": ["match cut on beat", "motivated whip-pan", "foreground wipe", "musical sparkle transition"],
        "visual_rules": ["no static slideshow", "no repeated bounce loop", "characters act on lyrics", "clean frame composition", "captions never cover faces"],
        "music_direction": f"Original memorable singable melody; {THEME_PRODUCTION[theme]['sound']}; clear bass and rhythmic pulse; intro, instrumental fills, contrasting bridge and musical finale. Vocals must be genuinely sung, never spoken TTS.",
        "sound_design": "Short character vocal reactions, soft environmental ambience, beat-synced playful foley; music and dialogue never compete; preserve vocal intelligibility.",
        "environment": f"{THEME_PRODUCTION[theme]['world']}; build a fully modelled 3D world and change location or set dressing between story sections.",
        "visual_palette": THEME_PRODUCTION[theme]["palette"],
        "format_edit": ("vertical 9:16; fast readable opening; large safe-area character framing; captions in lower safe zone" if fmt == "short" else "horizontal 16:9; cinematic establishing shots; layered foreground/midground/background; deliberate visual breathing room"),
        "trend_basis": (trend_report or {}).get("theme_basis", "creative rotation; no verified trend signal"),
        "trend_confidence": (trend_report or {}).get("confidence", "none"),
        "trend_source": (trend_report or {}).get("source", "not supplied"),
    }
    lyrics = "\n".join(lines + chorus + lines[:4] + chorus)
    return {
        "title": title, "lines": lines, "chorus": chorus, "description": desc, "lyrics": lyrics,
        "concept": concept_title, "story_type": story_type, "premise": premise,
        "characters": localized_characters, "signature": identity, "story_beats": story_beats,
        "editing_direction": editing_direction, "theme": theme, "language": language,
    }
