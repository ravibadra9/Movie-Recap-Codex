"""Original background beds synthesised here (no third-party recording or melody).
'romance' was used in the approved sample. The other moods are starting points and have not been auditioned by the creator."""
import numpy as np

# (bass, chord tones...) as MIDI notes, one row per bar
MOODS = {
    "romance": dict(bar=4.0, steps=(1, 2, 3, 4, 3, 2, 3, 2), chords=[(45, 57, 60, 64, 67), (41, 57, 60, 64, 65), (48, 55, 60, 64, 71), (43, 55, 59, 62, 64)]),
    "horror": dict(bar=5.0, steps=(1, 3, 2, 4), chords=[(38, 53, 56, 59, 62), (37, 52, 55, 58, 61), (38, 53, 56, 59, 63), (36, 51, 54, 57, 60)]),
    "scifi": dict(bar=4.0, steps=(1, 2, 3, 4, 1, 2, 3, 4), chords=[(40, 55, 59, 62, 66), (36, 55, 60, 64, 71), (43, 59, 62, 66, 69), (38, 54, 57, 62, 64)]),
    "thriller": dict(bar=3.0, steps=(1, 2, 1, 3, 1, 2, 1, 4), chords=[(38, 50, 53, 57, 62), (38, 50, 53, 58, 62), (34, 50, 53, 58, 62), (33, 49, 52, 57, 61)]),
    "comedy": dict(bar=2.4, steps=(1, 3, 2, 3, 1, 4, 2, 3), chords=[(48, 60, 64, 67, 72), (53, 60, 65, 69, 72), (55, 59, 62, 67, 71), (48, 60, 64, 67, 72)]),
    "epic": dict(bar=4.0, steps=(1, 2, 3, 4, 3, 4, 3, 2), chords=[(38, 57, 62, 65, 69), (46, 58, 62, 65, 70), (41, 57, 60, 65, 69), (48, 55, 60, 64, 67)]),
}


def bed(total, mood="romance", sr=48000):
    spec = MOODS[mood]
    bar, steps, chords = spec["bar"], spec["steps"], spec["chords"]
    n = int(total * sr)
    piano, strings = np.zeros(n + sr * 6), np.zeros(n + sr * 6)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def note(midi, at, gain):
        t = np.arange(int(3.2 * sr)) / sr
        f = hz(midi)
        tone = sum(np.sin(2 * np.pi * f * h * t) * a * np.exp(-t * (1.1 + 0.7 * h)) for h, a in ((1, 1), (2, .45), (3, .18), (4, .08)))
        tone *= np.minimum(t / 0.012, 1) * np.clip((3.2 - t) / 0.3, 0, 1)
        k = int(at * sr)
        piano[k:k + len(tone)] += tone[:max(0, len(piano) - k)] * gain

    for b in range(int(np.ceil(total / bar))):
        start, chord = b * bar, chords[b % len(chords)]
        note(chord[0], start, 0.5)
        for i, step in enumerate(steps):
            note(chord[step] + (12 if step > 2 else 0), start + i * bar / len(steps), 0.34 if i % 2 == 0 else 0.24)
        t = np.arange(int((bar + 1.2) * sr)) / sr
        env = np.minimum(t / 1.4, 1) * np.clip((bar + 1.2 - t) / 1.2, 0, 1)
        pad = 0
        for m in chord[1:4]:
            for detune in (0.997, 1.0, 1.003):
                f = hz(m) * detune
                phase = 2 * np.pi * f * t + 0.004 * f / 5 * np.sin(2 * np.pi * 5 * t)
                pad = pad + np.sin(phase) + 0.3 * np.sin(2 * phase)
        k = int(start * sr)
        strings[k:k + len(t)] += (pad * env)[:max(0, len(strings) - k)]
    dry = piano / np.abs(piano).max() + 0.45 * strings / np.abs(strings).max()
    ir = np.random.default_rng(7).standard_normal(int(2.2 * sr)) * np.exp(-np.arange(int(2.2 * sr)) / sr * 2.6)
    size = 1 << int(np.ceil(np.log2(len(dry) + len(ir))))
    wet = np.fft.irfft(np.fft.rfft(dry, size) * np.fft.rfft(ir, size), size)[:len(dry)]
    out = dry + 0.35 * wet / np.abs(wet).max()
    return (out / np.abs(out).max())[:n]
