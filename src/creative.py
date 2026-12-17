from __future__ import annotations
import hashlib

THEMES = {
 "animals": ("Little Animal Parade", "नन्हे जानवरों की सैर", ["bunny", "lion", "elephant", "monkey"], ["rabbit", "lion", "elephant", "monkey"], ["खरगोश", "शेर", "हाथी", "बंदर"]),
 "space": ("Rocket to the Moon", "चंदा तक रॉकेट", ["rocket", "moon", "star", "planet"], ["rocket", "moon", "star", "planet"], ["रॉकेट", "चंदा", "तारा", "ग्रह"]),
 "weather": ("Rainbow Rain Dance", "रंग-बिरंगी बारिश", ["raindrop", "sunshine", "rainbow", "cloud"], ["raindrop", "sunshine", "rainbow", "cloud"], ["बूँद", "सूरज", "इंद्रधनुष", "बादल"]),
 "numbers": ("Count Along Friends", "गिनती वाले दोस्त", ["one", "two", "three", "four"], ["one", "two", "three", "four"], ["एक", "दो", "तीन", "चार"]),
 "vehicles": ("Busy Little Wheels", "चलती प्यारी गाड़ियाँ", ["bus", "train", "car", "truck"], ["bus", "train", "car", "truck"], ["बस", "रेल", "कार", "ट्रक"]),
 "nature": ("Garden of Tiny Wonders", "नन्हा प्यारा बगीचा", ["flower", "butterfly", "tree", "bee"], ["flower", "butterfly", "tree", "bee"], ["फूल", "तितली", "पेड़", "मधुमक्खी"]),
}

def make_song(theme: str, language: str, seed: str) -> dict:
    en_title, hi_title, en_items, _, hi_items = THEMES[theme]
    if language == "en":
        title = en_title
        lines = [
          f"Come along, let's {en_items[0]} and play,", f"{en_items[1].title()} is smiling bright today.",
          f"{en_items[2].title()} says hello to you,", f"{en_items[3].title()} joins the happy crew.",
          "Clap your hands and tap your feet,", "Little friends make life so sweet.",
          "Round and round, we sing and sway,", "Learning something new today!"
        ]
        chorus = ["La la la, come sing with me,", "Happy as a song can be!", "La la la, hooray, hooray,", "Let's all learn and dance today!"]
        desc = f"An original preschool sing-along about {theme}, with simple vocabulary and friendly repetition."
    else:
        title = hi_title
        lines = [
          f"आओ मिलकर खेलें आज,", f"{hi_items[0]} लाया मीठी आवाज़।",
          f"{hi_items[1]} ने हाथ हिलाया,", f"{hi_items[2]} भी संग में आया।",
          f"ताली बजाओ, पैर हिलाओ,", "हँसते-गाते आगे जाओ।",
          f"{hi_items[3]} बोले आओ भाई,", "सीखें, गाएँ, मस्ती छाई!"
        ]
        chorus = ["ला ला ला, सब गाओ जी,", "मिलकर खुशियाँ मनाओ जी।", "ला ला ला, मुस्काओ जी,", "नाचो गाओ, सीखते जाओ जी!"]
        desc = f"बच्चों के लिए {theme} विषय पर सरल शब्दों और दोहराव वाला नया हिंदी बालगीत।"
    # Deterministic variation to avoid identical output while keeping child-safe vocabulary.
    if int(hashlib.sha256(seed.encode()).hexdigest()[:2], 16) % 2:
        lines = lines[4:] + lines[:4]
    return {"title": title, "lines": lines, "chorus": chorus, "description": desc,
            "lyrics": "\n".join(lines + chorus + lines[:4] + chorus)}
