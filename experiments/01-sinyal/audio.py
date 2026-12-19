"""Synthesize the short's original stereo ambience and practical sounds."""
import argparse
import array
import math
import random
import sys
import wave

SAMPLE_RATE = 48000
DURATION = 3
TAU = math.tau


def pulse(now, start, decay, frequency):
    age = now - start
    if age < 0:
        return 0.0
    attack = min(1.0, age / 0.009)
    return attack * math.exp(-decay * age) * math.sin(TAU * frequency * age)


def synthesize(path, *, duration=DURATION, signal_at=1.50):
    rng = random.Random(131)
    samples = array.array("h")
    low = [0.0, 0.0]
    drift = [0.0, 0.0]
    offset = signal_at - 1.50
    for index in range(round(SAMPLE_RATE * duration)):
        now = index / SAMPLE_RATE
        fade = min(1.0, now / 0.045, (duration - now) / 0.18)
        wind = 0.035 * (1 + 0.28 * math.sin(TAU * 0.64 * now)) * math.sin(TAU * 49 * now)
        switch = 0.20 * pulse(now, signal_at, 68, 245) + 0.07 * pulse(now, signal_at, 105, 1091)
        beacon = 0.092 * pulse(now, 1.555 + offset, 6.8, 464) + 0.045 * pulse(now, 1.68 + offset, 5.6, 695)
        rustle = math.exp(-((now - (1.13 + offset)) / 0.12) ** 2) * 0.045
        if duration > DURATION:
            rustle += 0.025 * math.exp(-((now - (signal_at - 0.85)) / 0.18) ** 2)
            rustle += 0.035 * math.exp(-((now - (signal_at + 1.45)) / 0.22) ** 2)
        for channel in range(2):
            noise = rng.uniform(-1, 1)
            low[channel] += 0.16 * (noise - low[channel])
            drift[channel] += 0.012 * (low[channel] - drift[channel])
            rain = 0.18 * low[channel] + 0.14 * drift[channel]
            sample = rain + wind + (0.77 if channel == 0 else 1.0) * (switch + beacon) + rustle * noise
            samples.append(round(max(-1.0, min(1.0, sample * fade)) * 32767))
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(path, "wb") as track:
        track.setnchannels(2)
        track.setsampwidth(2)
        track.setframerate(SAMPLE_RATE)
        track.writeframes(samples.tobytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    synthesize(parser.parse_args().output)
