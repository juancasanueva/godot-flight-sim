"""Who speaks in the game, and every word they say.

A phrase has an id and one or more versions; the game picks one. Calls that depend on the
moment ("Badger 1, Magic, two bandits, bearing 040") are put together from pieces, whose
commas keep the voice up. "28R|two eight right" shows the first part and speaks the second.
studio.py turns this into the banks that the game plays.
"""

DIGITS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "niner"]
SMALL = DIGITS[:9] + ["nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                      "seventeen", "eighteen", "nineteen"]
CALLSIGNS = ["Badger", "Jackal", "Talon", "Python", "Anvil", "Pike", "Falcon", "Rogue", "Hammer", "Havoc", "Viper",
             "Lancer", "Raven", "Cobalt", "Dagger", "Hornet", "Mustang", "Nickel", "Outlaw", "Saber", "Tiger", "Uzi",
             "Venom", "Warden", "Dodge", "Knife"]
SPOKEN = {"Uzi": "Oozie", "Saber": "Sayber"}


def digits(text: str) -> str:
    return " ".join(DIGITS[int(c)] for c in text)


def count(n: int) -> str:
    if n < 20:
        return SMALL[n]
    return ["twenty", "thirty", "forty"][n // 10 - 2] + ("" if n % 10 == 0 else "-" + SMALL[n % 10])


def calls() -> dict:
    """The names of the flights, and Skyline 1 for whoever flies outside the campaign."""
    out = {f"call.{name}": [f"{name}|{SPOKEN.get(name, name)}"] for name in CALLSIGNS}
    out |= {f"num.{n}": [f"{n},|{DIGITS[n]},"] for n in range(1, 9)}
    out["call.Skyline"] = ["Skyline 1,|Skyline one,"]
    return out


def bearings(before: str) -> dict:
    return {f"{before[:4].strip()}.{b:03}": [f"{before} {b:03},|{before} {digits(f'{b:03}')},"] for b in range(0, 360, 10)}


# -- AWACS ----------------------------------------------------------------------------

MAGIC = calls() | bearings("bearing") | {
    "self": ["Magic,"],
    "hail": ["Skyline 1, Magic,|Skyline one, Magic,"],
    "count.1": ["single bandit,", "one bandit,"],
    "count.2": ["two bandits,", "a pair of bandits,"],
    "count.3": ["three bandits,"],
    "count.4": ["four bandits,"],
    "count.many": ["many bandits,", "a heavy group,"],
    "hot": ["hot.", "coming at you."],
    "cold": ["cold.", "running away."],
    "flank": ["flanking.", "crossing."],
    "more": ["More bandits behind them.", "There is a second group behind them."],
    "second": ["the second group is turning in,", "new group inbound,"],
    "merged": ["you are merged!", "merged!"],
    "missile": ["missile in the air!", "missile launch!"],
    "sam": ["SAM launch! SAM launch!|Sam launch! Sam launch!"],
    "again": ["another missile!", "another launch!"],
    "tracked": ["a SAM site is tracking you.|a sam site is tracking you."],
    "break.left": ["Break left! Break left!", "Break left, now!"],
    "break.right": ["Break right! Break right!", "Break right, now!"],
    "splash": ["good kill.", "splash confirmed.", "kill confirmed. Good work."],
    "left.1": ["one bandit left."],
    "left.2": ["two bandits left."],
    "left.3": ["three bandits left."],
    "clean": ["picture clean. Outstanding work.", "the sky is clear. Well done."],
    "hit": ["are you hit? You are trailing smoke.", "you are trailing smoke. Say your status."],
    "chute": ["I have a good chute. Rescue is on the way.", "good chute, good chute. The helicopter is on its way."],
    "six": ["bandit on your six!", "he is behind you!"],
    "edge": ["you are leaving the area. Turn back.", "turn back. You are leaving the area."],
    "radar": ["radar contact.", "I have you on radar."],
    "effect": ["good effect on target.", "target destroyed. Good work."],
    "done": ["your task is complete. Return to base.", "that is all we need. Come home."],
    "station": ["Magic is on station."],
    "friendly": ["cease fire! Cease fire! That was a friendly!", "check fire! That was one of ours!"],
    "taken": ["Our troops have taken the airfield.", "The airfield is ours."],
    "fallen": ["We have lost the airfield."],
} | {f"range.{n}": [f"{n} miles,|{count(n)} miles," if n > 1 else "1 mile,|one mile,"] for n in range(1, 41)}

# -- The player -----------------------------------------------------------------------

YOU = {
    "fox1": ["Fox one!"],
    "fox2": ["Fox two!"],
    "fox3": ["Fox three!"],
    "rifle": ["Rifle!"],
    "magnum": ["Magnum!"],
    "bomb": ["Bomb away!", "Weapon away!"],
    "guns": ["Guns, guns, guns!"],
    "splash.1": ["Splash one!"],
    "splash.2": ["Splash two!"],
    "splash.3": ["Splash three!"],
    "splash.4": ["Splash four!"],
    "splash.more": ["Splash another one!", "That's another one!"],
    "ground": ["Good hit!", "Target destroyed!", "Direct hit!"],
    "decoy": ["It went for the decoys.", "He decoyed it.", "No good, he shook it."],
    "hit": ["I'm hit!", "I've taken a hit!"],
    "fire": ["I'm on fire!", "Engine fire!"],
    "dry": ["Winchester. No missiles left.", "I'm out of missiles."],
    "attack": ["Attack my target.", "Wingmen, engage my target."],
    "cover": ["Cover me.", "Wingmen, cover me."],
    "form": ["Stay in formation.", "Close up. Stay with me."],
    "bail": ["Ejecting! Ejecting!"],
    "off": ["Cleared for take-off.", "Rolling."],
    "land": ["Cleared to land.", "Roger, cleared to land."],
    "bye": ["Thank you. Good day.", "Good day."],
    "ball": ["Ball in sight.", "I have the ball."],
}

# -- The back seat --------------------------------------------------------------------

HOURS = ["twelve", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven"]
BACK = {
    "missile.ahead": ["Missile! On the nose!", "Missile, twelve o'clock!"],
    "missile.behind": ["Missile! On our six!", "Missile, behind us!"],
    "missile.left": ["Missile! Left side!", "Missile, nine o'clock!"],
    "missile.right": ["Missile! Right side!", "Missile, three o'clock!"],
    "sam": ["SAM launch! SAM launch!|Sam launch! Sam launch!"],
    "break.left": ["Break left! Break left!", "Break left, now!"],
    "break.right": ["Break right! Break right!", "Break right, now!"],
    "flares": ["Flares! Flares!", "Drop flares!"],
    "chaff": ["Chaff! Chaff!", "Drop chaff!"],
    "fooled.heat": ["It took the flares!", "The flares worked!"],
    "fooled.radar": ["It took the chaff!", "The chaff worked!"],
    "past": ["It went past us!", "It missed! We're clear."],
    "spike": ["We're spiked!", "He's locking us up!"],
    "tracked": ["SAM radar is on us!|Sam radar is on us!", "A SAM site is tracking us!|A sam site is tracking us!"],
    "six": ["He's on our six!", "Bandit on our tail!"],
    "splash": ["Splash one! Nice shot!", "You got him!", "Good kill! Good kill!"],
    "clean": ["That was the last one!", "That's all of them. Nice flying!"],
    "ground": ["Good hit!", "Right on target!"],
    "hit": ["We're hit!", "We've taken a hit!"],
    "fire": ["Engine fire! Pull the throttle back!", "We're on fire! Throttle back!"],
    "out": ["The fire is out.", "Fire's out. Good."],
    "doomed": ["She's gone! Eject! Eject!", "We're going down! Eject!"],
    "dry": ["That was our last missile."],
    "airborne": ["Airborne. Gear up.", "And we're flying."],
    "landed": ["Nice landing.", "Smooth. Welcome home."],
} | {f"tally.{h}": [f"Tally! {HOURS[h % 12].capitalize()} o'clock!", f"Bandit, {HOURS[h % 12]} o'clock!"] for h in range(1, 13)}


# -- The wingmen ----------------------------------------------------------------------

def wingman(me: str) -> dict:
    return {
        "in": [f"{me}, ready.", f"{me} is with you, lead."],
        "airborne": [f"{me}, airborne.", f"{me} is airborne."],
        "attack": [f"{me}, engaging!", f"{me} is in hot!"],
        "cover": [f"{me}, covering you.", f"{me}, I've got your back."],
        "form": [f"{me}, back in formation.", f"{me}, closing up."],
        "bomb": [f"{me}, weapon away!", f"{me}, rifle!"],
        "unable": [f"{me}, unable.", f"{me}, negative, I'm out of range."],
        "fox2": [f"{me}, Fox two!"],
        "fox3": [f"{me}, Fox three!"],
        "guns": [f"{me}, guns, guns, guns!"],
        "splash": [f"{me}, splash one!", f"{me}, I got him! Splash one!"],
        "defend": [f"{me} is defending!", f"{me}, missile on me!"],
        "hit": [f"{me}, I'm hit!", f"{me}, I'm hit, still flying!"],
        "down": [f"{me} is going down! Ejecting!", f"{me}, I'm out! Ejecting!"],
        "good": ["Good kill, lead!", "Nice shot, lead!", "Great shot, lead!"],
        "ground": ["Good hit, lead!", "Right on target, lead!"],
        "missile": ["Lead, missile!", "Missile, lead!"],
        "sam": ["SAM launch! Lead, SAM launch!|Sam launch! Lead, sam launch!"],
        "again": ["Another one!", "Here comes another one!", "And another one!"],
        "break.left": ["Lead, break left! Break left!", "Break left, lead!"],
        "break.right": ["Lead, break right! Break right!", "Break right, lead!"],
        "six": ["Lead, check six!", "Lead, bandit on your tail!"],
        "smoke": ["Lead, you're hit! You're trailing smoke!", "Lead, you're on fire!"],
        "lost": ["Lead is down! Lead is down!"],
    }


def friend() -> dict:
    return calls() | {
        "fox2": ["Fox two!"],
        "fox3": ["Fox three!"],
        "splash": ["splash one!", "got one!"],
        "defend": ["defending!", "we're defending!"],
        "down": ["mayday, mayday! We're going down!", "we've lost one!"],
        "bomb": ["weapons away!", "bombs away!"],
    }


# -- The cockpit ----------------------------------------------------------------------

COCKPIT = {
    "pullup": ["Pull up! Pull up!"],
    "altitude": ["Altitude. Altitude."],
    "fire": ["Warning. Engine fire."],
    "missile": ["Missile! Missile!"],
    "flares": ["Flares low."],
    "chaff": ["Chaff low."],
    "flares.out": ["Flares empty."],
    "chaff.out": ["Chaff empty."],
    "eject": ["Eject! Eject!"],
}

# -- The carrier ----------------------------------------------------------------------

PADDLES = {
    "tension": ["You're in tension. Run it up.", "Catapult is ready. Run it up."],
    "shot": ["Good shot. Good hunting.", "Airborne. Good luck out there."],
    "call": ["Three quarter mile. Call the ball."],
    "roger": ["Roger ball."],
    "good": ["Looking good. Keep it coming.", "On glideslope. On centerline."],
    "high": ["You're high.", "You're a little high."],
    "low": ["You're low. Power.", "Power! You're low."],
    "left": ["Come left.", "Left for line-up."],
    "right": ["Come right.", "Right for line-up."],
    "wave": ["Wave off! Wave off!"],
    "bolter": ["Bolter! Bolter! Bolter!"],
} | {f"wire.{n}": [f"Got the {DIGITS[n]} wire. {word}"] for n, word in
     [(1, "A little short."), (2, "Good trap."), (3, "Perfect trap!"), (4, "Good trap. A little long.")]}


# -- The towers -----------------------------------------------------------------------

SIDE = {"L": " left", "R": " right", "C": " center"}


def tower(fields: dict, runways: str, landed: list, zero=True, flights=False) -> dict:
    """fields: code -> what the tower calls itself. In America a runway has no leading zero."""
    out = {f"field.{code}": [name] for code, name in fields.items()}
    for ident in runways.split():
        number = ident[:2] if zero else ident[:2].lstrip("0")
        words = digits(number) + (SIDE[ident[2]] if len(ident) > 2 else "")
        for key, end in [("off", "cleared for take-off."), ("land", "cleared to land.")]:
            out[f"{key}.{ident}"] = [f"runway {number}{ident[2:]}, {end}|runway {words}, {end}"]
    out |= bearings("wind")
    out |= {f"at.{n}": [f"at {n},|at {count(n)},"] for n in range(2, 42, 2)}
    out |= {
        "calm": ["wind calm,"],
        "airborne": ["good flight.", "radar contact. Have a good flight.", "good day."],
        "landed": landed,
        "cross": ["Caution, crosswind.", "Watch the crosswind."],
        "call.Skyline": ["Skyline 1,|Skyline one,"],
    }
    return out | (calls() if flights else {})


BAY = tower({"SFO": "San Francisco Tower,", "KOAK": "Oakland Tower,", "KNGZ": "Alameda Tower,",
             "KHAF": "Half Moon Bay,", "KSQL": "San Carlos Tower,"},
            "28R 10L 28L 10R 01L 19R 01R 19L 12 30 15 33 07 25 13 31",
            ["welcome back. Exit when able.", "nice landing. Welcome to the Bay."], zero=False, flights=True)
YORK = tower({"KJFK": "Kennedy Tower,", "KLGA": "La Guardia Tower,|La Gwardia Tower,", "KEWR": "Newark Tower,|New-erk Tower,",
              "KNOP": "Floyd Bennett Tower,", "KTEB": "Teterboro Tower,|Teeterburrow Tower,"},
             "31L 13R 13L 31R 04L 22R 04R 22L 31 13 04 22 11 29 06 24 01 19",
             ["welcome to New York. Exit when able.", "nice landing. Welcome to New York."], zero=False, flights=True)
PARIS = tower({"LFPG": "De Gaulle Tower,|Duh Gawl Tower,", "LFPO": "Orly Tower,", "LFPB": "Le Bourget Tower,|Luh Boorzhay Tower,"},
              "08L 26R 08R 26L 09L 27R 09R 27L 06 24 07 25 02 20 03 21 09 27",
              ["welcome to Paris. Vacate when able.", "bonjour, and welcome to Paris."])
RIO = tower({"SBGL": "Galeão Tower,|Gallay-ow Tower,", "SBRJ": "Santos Dumont Tower,|Santos Doo-mont Tower,",
             "SBJR": "Jacarepaguá Tower,|Zhackareh-pa-gwah Tower,"},
            "10 28 15 33 02L 20R 02R 20L 03 21",
            ["welcome to Rio. Vacate when able.", "nice landing. Welcome to Rio."])
CAPE = tower({"FACT": "Cape Town Tower,", "FAYP": "Ysterplaat Tower,|Ayster-plot Tower,", "FAWF": "Wingfield Tower,",
              "FAYF": "Youngsfield Tower,"},
             "01 19 16 34 02 20 05 23",
             ["welcome to Cape Town. Vacate when able.", "lovely landing. Welcome to Cape Town."], flights=True)

# What the others say to each other near an airport: a tower and a crew of an invented airline.
CHATTER = {
    "bay": [
        ["Seabird four one, San Francisco Tower, runway two eight right, cleared to land.",
         "Cleared to land, two eight right, Seabird four one."],
        ["Redwood two one six, line up and wait, runway one left.", "Line up and wait, one left, Redwood two one six."],
        ["Harbor seven, traffic is a fighter, two o'clock, three miles, low and fast.", "Looking for the traffic, Harbor seven."],
        ["Golden Coast niner eight, contact departure. Good day.", "Over to departure, Golden Coast niner eight. So long."],
        ["Seabird three two, hold short of runway two eight left.", "Holding short, two eight left, Seabird three two."],
        ["Redwood five zero, go around. I say again, go around.", "Going around, Redwood five zero."],
        ["Pelican one two, taxi to gate four via Alpha.", "Gate four via Alpha, Pelican one two. Thank you."],
    ],
    "york": [
        ["Knickerbock four four, Kennedy Tower, runway three one left, cleared to land.",
         "Cleared to land, three one left, Knickerbock four four."],
        ["Hudson one seven, taxi faster please, there's a heavy behind you.", "Hudson one seven, speeding up."],
        ["Northern Light two zero, number five for departure.", "Number five, Northern Light two zero. We've got time."],
        ["Empire eight eight, caution, wake turbulence. Cleared for take-off.", "Cleared for take-off, Empire eight eight."],
        ["Hudson six one, contact ground, point niner.", "Ground on point niner, Hudson six one. Good night."],
        ["Atlantic three, traffic is a military jet over the river.", "We see it, Atlantic three. Wow."],
    ],
    "paris": [
        ["Lutece four one, De Gaulle Tower, runway two six left, cleared to land.",
         "Cleared to land, two six left, Lutece four one."],
        ["Hirondelle one two, line up runway two seven right and wait.", "Lining up and waiting, Hirondelle one two."],
        ["Hexagone seven, contact departure. Au revoir.", "Departure, Hexagone seven. Au revoir, merci."],
        ["Lutece niner three, vacate left and contact ground.", "Vacating left, Lutece niner three."],
        ["Mistral five zero, traffic is a fighter near the tower, below you.", "Traffic in sight, Mistral five zero."],
        ["Hirondelle two eight, wind two four zero at eight, cleared for take-off.", "Cleared for take-off, Hirondelle two eight."],
    ],
    "rio": [
        ["Carioca four one, Galay-ow Tower, runway one zero, cleared to land.", "Cleared to land, one zero, Carioca four one."],
        ["Tucano two two, line up and wait, runway one five.", "Line up and wait, one five, Tucano two two."],
        ["Arara seven, traffic is a fighter, over the bay, two miles.", "Traffic in sight, Arara seven."],
        ["Tucano six zero, contact departure. Boa viagem.", "Departure, Tucano six zero. Obrigado."],
        ["Carioca one eight, taxi to stand twelve.", "Stand twelve, Carioca one eight."],
        ["Arara five three, expect a view of Sugarloaf on the right.", "Always a pleasure, Arara five three."],
    ],
    "cape": [
        ["Protea four one, Cape Town Tower, runway one niner, cleared to land.", "Cleared to land, one niner, Protea four one."],
        ["Springhare two zero, the wind is gusting. Cleared for take-off.", "Cleared for take-off, Springhare two zero."],
        ["Table Bay seven, traffic is a fighter near the mountain.", "Looking out, Table Bay seven."],
        ["Protea one six, vacate right and contact ground.", "Vacating right, Protea one six. Cheers."],
        ["Kingfisher three three, line up and wait, runway zero one.", "Line up and wait, zero one, Kingfisher three three."],
        ["Springhare eight five, contact approach. Good day.", "Approach, Springhare eight five. Good day."],
    ],
}
CREWS = ["am_liam", "bm_lewis", "af_nova", "am_echo", "bf_isabella", "bm_daniel"]

# -- The cast -------------------------------------------------------------------------

# Speaker: the name in the subtitles, the voice (or a blend of two), its pace, its lines.
CAST = {
    "magic": ("Magic", "af_sarah", 1.12, MAGIC),
    "you": ("", "am_michael", 1.15, YOU), # The game puts in the name of the flight.
    "back": ("Back seat", "am_fenrir", 1.15, BACK),
    "two": ("Two", "am_eric", 1.15, wingman("Two")),
    "three": ("Three", "af_bella", 1.15, wingman("Three")),
    "four": ("Four", "am_onyx", 1.15, wingman("Four")),
    "jack": ("", "am_puck+am_eric", 1.15, friend()),
    "jill": ("", "af_kore+bf_emma", 1.15, friend()),
    "cockpit": ("Cockpit", "bf_emma", 1.05, COCKPIT),
    "paddles": ("Paddles", "am_onyx+am_fenrir", 1.1, PADDLES),
    "bay": ("Tower", "af_heart", 1.12, BAY),
    "york": ("Tower", "am_puck", 1.18, YORK),
    "paris": ("Tower", "ff_siwis", 1.05, PARIS),
    "rio": ("Tower", "pm_alex", 1.05, RIO),
    "cape": ("Tower", "bm_george", 1.08, CAPE),
}
CLEAN = {"cockpit"} # Not over the radio.


def versions(speaker: str):
    """Every clip of a speaker: id, number of the version, text on the screen, spoken text."""
    for key, texts in CAST[speaker][3].items():
        for n, text in enumerate(texts):
            shown, _, spoken = text.partition("|")
            yield key, n, shown, spoken or shown
