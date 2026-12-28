# Radio

Everybody who speaks in the game. **N** switches the radio off and on again. **F2 → Radio**
chooses between voices with subtitles, voices alone and silence.

| Who | When |
| --- | --- |
| You | Your shots, kills, hits and orders, the read-back of a clearance and the ball |
| Magic, the AWACS controller | Bearing, range and direction of the enemy, launches, kills, the edge of the area. Always in the Dogfight; in TOTAL WAR only while one of our AWACS flights is on station |
| Two, Three, Four | Your wingmen in TOTAL WAR: ready, the answer to an order, their own shots and trouble, and what is behind you |
| Back seat | In a jet with two seats: missiles and the side they come from, radar locks, bandits in sight, hits and fire |
| Other flights | Ours within 9 km, by their call sign |
| Tower | Wind and runway for take-off and landing at every airfield of the five cities; not in the Dogfight |
| Paddles | The approach to the carrier, wave-offs and the wire you caught |
| Cockpit | "Pull up", altitude, engine fire, the last decoys, "Eject" |
| Airliners | Invented airlines and their tower, within 9.2 km of an airport, in flights without a mission. They have no subtitles |

One call is on the air at a time. A warning cuts off whatever matters less, a call
that would come too late is dropped, and the cockpit speaks over all of them.
Menus, the pause, photos and the replay are silent.

## How it works

`radio.gd` is the frequency: `say(who, lines, weight, life)` puts a call together
from recorded pieces, such as `call.Badger`, `num.1`, `self`, `count.2`, `bear.040`,
`range.12` and `hot`, and plays them as one sentence. It is a node of the flight,
`game.radio`.

Nothing in the game has to report to it. One listener per part of the game looks at
the flight every frame and compares the times of what happened with its last look:
`fight.gd` (shots, kills, missiles, damage, the dogfight), `war.gd` (wingmen, other
flights and AWACS in TOTAL WAR), `fields.gd` (towers, carrier, airliners) and
`cockpit.gd`. Another one only needs `begin()` and `listen()` from `listener.gd`.

## The recordings

The game plays files and needs neither a network nor a speech engine.
`script.py` holds the cast and every word. To change a line or add one, edit it there
and record again. Only lines that have changed are spoken again:

```sh
uv venv voices --python 3.12
uv pip install --python voices/bin/python kokoro-onnx soundfile faster-whisper
cd flight/radio
../../voices/bin/python studio.py speak MODEL OUT
../../voices/bin/python studio.py check OUT
cd ../..
godot --headless --path . -s flight/radio/pack.gd -- OUT
```

`MODEL` is a folder with `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the
[kokoro-onnx releases](https://github.com/thewh1teagle/kokoro-onnx/releases). `OUT` is
a folder outside of the project. `speak` takes about ten minutes without a graphics
card; `1/2` and `2/2` at the end split the work. It also narrows the voice to the band
of a radio and adds the noise of one. `check` writes what a speech recogniser
makes of each clip to `heard-*.json`; it wants the faster-whisper model `base.en` in the
folder `whisper` beside `OUT`.
`pack.gd` writes one compressed bank per speaker into `banks/`, 7 MB in all.

`tests/radio.gd` flies the dogfight, the towers, the carrier and the warnings;
`tests/radio_war.gd` flies a sortie of TOTAL WAR.

## Credits

The voices are synthetic; nobody was recorded or imitated for the game. They were made with
[Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache License 2.0) through
[kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT License). The training
data of that model includes [Koniwa](https://github.com/koniwa/koniwa) (CC BY 3.0) and
[SIWIS](https://datashare.ed.ac.uk/handle/10283/2353) (CC BY 4.0). Neither the model
nor the libraries are part of this repository. Call signs and airlines are fictional.
