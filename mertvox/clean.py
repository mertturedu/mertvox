"""Remove the hiss that the model adds on top of voiced sounds and between words, and the hum it leaves in long pauses.

Voiced sounds (vowels, m, n, l ...) carry little energy above 5 kHz in a clean voice. Where a reading has more than
that, the high band is turned down to the level of our best rated readings. Consonants such as s, f and t stay as they are.
"""
import numpy as np

FRAME, HOP = 1024, 256
HIGH_LEVEL = -28.0  # dB, 5-14 kHz compared with 0.3-3 kHz in voiced frames
MOST = 15.0  # dB, strongest reduction
FLOOR = 14.0  # dB, reduction between the words
SLOW = 61  # frames, about a third of a second
PAUSE, HUM, MOST_HUM = -18.0, -60.0, 25.0  # dB below loud speech: what counts as a pause, target level, strongest reduction
BLOCK = 2000  # frames handled at once, so that a long reading does not fill the memory


def clean(wave, rate):
    """Return the wave with the same length. Very short sounds (under a third of a second) are returned as they are."""
    if len(wave) < SLOW * HOP:
        return wave
    window = np.sqrt(np.hanning(FRAME + 1)[:-1])
    padded = np.pad(np.asarray(wave, np.float64), (FRAME, 3 * FRAME))
    starts = np.arange(0, len(padded) - 2 * FRAME, HOP)
    f = np.fft.rfftfreq(FRAME, 1 / rate)
    # Voiced = periodic below 1 kHz. A longer window holds at least two periods of a low voice.
    size = 2 * FRAME
    wide = np.pad(padded, (FRAME // 2, FRAME))
    below = np.fft.rfftfreq(2 * size, 1 / rate) < 1000
    lag = np.arange(size)
    pitch = (lag > rate / 450) & (lag < rate / 60)
    taper = np.fft.irfft(np.abs(np.fft.rfft(np.hanning(size), 2 * size)) ** 2)[:size]
    taper = np.maximum(taper / taper[0], 0.1)

    level, high, middle, sharp, periodic = [], [], [], [], []
    for part in np.array_split(starts, len(starts) // BLOCK + 1):
        power = np.abs(np.fft.rfft(padded[part[:, None] + np.arange(FRAME)] * window, axis=1)) ** 2

        def band(low, top):
            return power[:, (f >= low) & (f < top)].sum(1) + 1e-12

        level.append(band(80, rate)), high.append(band(5000, 14000)), middle.append(band(300, 3000)), sharp.append(band(4000, 14000))
        low = np.abs(np.fft.rfft(wide[part[:, None] + np.arange(size)] * np.hanning(size), 2 * size, axis=1)) ** 2 * below
        correlation = np.fft.irfft(low, axis=1)[:, :size]
        periodic.append((correlation / (correlation[:, :1] + 1e-12) / taper)[:, pitch].max(1))
    level, high, middle, sharp, periodic = map(np.concatenate, (level, high, middle, sharp, periodic))
    level = 10 * np.log10(level)
    loud = np.percentile(level, 95)
    hissing = sharp > middle  # s, sh, f
    voiced = np.clip((periodic - 0.55) / 0.2, 0, 1) * (level > loud - 40) * ~hissing

    # The amount follows the reading slowly; only the switch between vowel and consonant is quick. A gain that jumps
    # with every frame makes the voice sound robotic.
    amount = np.clip(10 * np.log10(high / middle) - HIGH_LEVEL, 0, MOST)
    slow = _smooth(amount * voiced, SLOW) / np.maximum(_smooth(voiced, SLOW), 1e-3)
    cut = slow * _smooth(voiced, 11)
    slope = np.clip((f - 3500) / 2000, 0, 1)
    quiet = _smooth(np.clip((loud - 42 - level) / 8, 0, 1) * FLOOR)
    result, weight = np.zeros(len(padded)), np.zeros(len(padded))
    for start, c, q in zip(starts, cut, quiet):
        spectrum = np.fft.rfft(padded[start:start + FRAME] * window)
        result[start:start + FRAME] += np.fft.irfft(spectrum * 10 ** (-(c * slope + q) / 20), FRAME) * window
        weight[start:start + FRAME] += window**2
    return (result / np.maximum(weight, 1e-6))[FRAME:FRAME + len(wave)].astype(np.float32)


def quiet_pauses(wave, rate):
    """Turn the hum down inside pauses of 0.3 s and longer. The speech samples do not change."""
    n = rate // 50
    if len(wave) < 20 * n:
        return wave
    level = np.array([np.sqrt((wave[i:i + n] ** 2).mean()) for i in range(0, len(wave) - n, n)])
    level = 20 * np.log10(level + 1e-7)
    level -= np.percentile(level, 95)
    result, i = wave.copy(), 0
    while i < len(level):
        j = i
        while j < len(level) and level[j] < PAUSE:
            j += 1
        if j - i >= 15 and i > 0 and j < len(level):
            # Keep the end of the last word and the breath before the next one.
            start, end = i * n + int(0.12 * rate), j * n - int(0.1 * rate)
            cut = np.clip(HUM - np.median(level[i + 3:j - 3]), -MOST_HUM, 0)
            if end - start > 0.1 * rate and cut < 0:
                fade = min(int(0.08 * rate), (end - start) // 2)
                shape = np.minimum(1, np.minimum(np.arange(end - start), np.arange(end - start)[::-1]) / fade)
                result[start:end] *= (10 ** (cut * shape / 20)).astype(np.float32)
        i = max(j, i + 1)
    return result


def shorten_pauses(wave, rate, longest):
    """Shorten pauses over `longest` seconds. A tenth of the rest stays, so that they do not all become equally long.
    The cut lies inside the silence; the speech samples do not change."""
    n = rate // 100
    if len(wave) < 40 * n:
        return wave
    level = np.array([np.sqrt((wave[i:i + n] ** 2).mean()) for i in range(0, len(wave) - n, n)])
    level = 20 * np.log10(level + 1e-7)
    quiet = level < np.percentile(level, 95) - 32
    fade, parts, begin, i = rate // 50, [], 0, 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        extra = int(((j - i) / 100 - longest) * 0.9 * rate)
        if i > 0 and j < len(quiet) and extra > 2 * fade:
            # Keep more of the pause before the cut: the last word dies away there.
            start = i * n + int(0.6 * ((j - i) * n - extra))
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            joint = wave[start:start + fade] * (1 - ramp) + wave[start + extra:start + extra + fade] * ramp
            parts += [wave[begin:start], joint]
            begin = start + extra + fade
        i = max(j, i + 1)
    return np.concatenate([*parts, wave[begin:]])


def _smooth(x, size=5):
    kernel = np.hanning(size + 2)[1:-1]
    return np.convolve(x, kernel / kernel.sum(), "same")
