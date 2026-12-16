"""Generate fictional apron chatter with a small procedural formant synth."""
import math
import random
import struct
import wave
from pathlib import Path

RATE = 16000
TAU = math.tau
rng = random.Random(72)
# Vowel formants in Hz. Consonants are short bursts of filtered noise.
FORMANTS = {
    'a': (740, 1280, 2480), 'i': (320, 2360, 3100), 'o': (460, 840, 2460),
    'u': (310, 1130, 2230), 'e': (540, 1840, 2500), 'r': (400, 1230, 1660),
    'm': (240, 1000, 2100), 'l': (390, 1250, 2600), 'y': (310, 1870, 2640),
}
PHRASES = [
    'b ai  s i t i  f o r  tu   g ei t  t e m',
    'g u d  m o r m i m   s a m   f r a m  s i s k o',
    'p a s i f i k   m ai m  s e v e m   a t   g ei t   s i k s',
    's a m f r a m  s i s k o   g u d  i v m i m',
]


def line(phrase, tone):
    samples = []
    phase = 0
    low = high = 0
    for index, letter in enumerate('!  ' + phrase + '   !'):
        vowels = FORMANTS.get(letter)
        duration = 0.094 if vowels else 0.053
        if letter == ' ':
            duration = 0.024
        count = int(duration * rng.uniform(.78, 1.16) * RATE)
        for i in range(count):
            noise = rng.uniform(-1, 1)
            phase += tone * (1 + .083*math.sin(index*.72) - .08*index/len(phrase)) / RATE
            env = min(1, i/120, (count-i)/150)
            if vowels:
                t = (phase % 1) / tone
                value = sum(math.sin(TAU*f*t)*math.exp(-t*(300+j*95))/(1+.4*j)
                            for j, f in enumerate(vowels))
            elif letter == ' ':
                value = 0
            elif letter == '!':
                value = noise*.92
            else:
                value = noise*(.43 if letter in 'sf' else .23)
            signal = math.tanh(2.4*value*env) + noise*.082
            low += .67*(signal-low)
            high += .12*(low-high)
            samples.append(int(max(-1,min(1,low-high))*28000))
    return struct.pack('<%dh' % len(samples), *samples)


for i, phrase in enumerate(PHRASES):
    with wave.open(str(Path(__file__).with_name(f'call{i}.wav')), 'wb') as clip:
        clip.setparams((1,2,RATE,0,'NONE','NONE'))
        clip.writeframes(line(phrase, [129,186,154,109][i]))
