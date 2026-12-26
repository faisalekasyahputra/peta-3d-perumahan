# Bunyi benda (angin, mesin, pohon roboh, batu, paving, benih, langkah, burung), dihitung dari model getaran benda, tanpa sampel. Ditulis dengan bantuan model codex (cx/gpt-6.3-astra) lewat 9router, 26 Desember 2026.
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve

R = 48000
_TAU = 2.0 * np.pi
_EPS = 1e-12


# ---------------------------------------------------------------------------
# Signal utilities
# ---------------------------------------------------------------------------

def _n(d):
    return max(1, int(d * R))


def _time(n):
    return np.arange(n, dtype=np.float64) / R


def _scene(d):
    return np.zeros((_n(d), 2), dtype=np.float64)


def _rms(x):
    return np.sqrt(np.mean(x * x) + _EPS)


def _unit(x):
    return x / _rms(x)


def _smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def _filter(x, lo=0.0, hi=0.0, order=2):
    lo = float(np.clip(lo, 0.0, R * 0.475))
    hi = float(np.clip(hi, 0.0, R * 0.475))

    if lo and hi:
        if hi <= lo:
            hi = min(R * 0.49, lo + 10.0)
        sos = butter(order, (lo, hi), btype="bandpass", fs=R, output="sos")
    elif lo:
        sos = butter(order, lo, btype="highpass", fs=R, output="sos")
    elif hi:
        sos = butter(order, hi, btype="lowpass", fs=R, output="sos")
    else:
        return x

    return sosfilt(sos, x, axis=0)


def _noise(rng, n, lo, hi, order=2):
    return _unit(_filter(rng.standard_normal(n), lo, hi, order))


def _colored(rng, n, color="pink", lo=30.0, hi=15000.0):
    w = rng.standard_normal(n)

    if color == "brown":
        y = lfilter([1.0], [1.0, -0.9975], w)
    elif color == "pink":
        # A mixture of leaky integrators approximates a 1/f power spectrum.
        y = 0.16 * w
        for f, gain in ((35, 1.0), (180, 0.93), (950, 0.83), (4800, 0.73)):
            a = np.exp(-_TAU * f / R)
            y += gain * np.sqrt(1.0 - a * a) * lfilter(
                [1.0], [1.0, -a], w
            )
    else:
        y = w

    return _unit(_filter(y, lo, hi))


def _mod(rng, n, rate=1.0, octaves=5):
    # Equal energy per octave, with independent irregular control points.
    z = np.zeros(n)
    pos = np.arange(n, dtype=np.float64)
    duration = n / R

    for k in range(octaves):
        f = rate * 2.0 ** k
        count = max(3, int(duration * f) + 4)
        xp = (np.arange(count) - 1.0 + rng.uniform(-0.22, 0.22, count))
        xp *= R / f
        z += np.interp(pos, xp, rng.standard_normal(count))

    z /= np.sqrt(octaves)
    return np.tanh(z)


def _vary(rng, n, depth=0.45, rate=0.8):
    return np.exp(depth * _mod(rng, n, rate))


def _control(value, n):
    x = np.asarray(value, dtype=np.float64)
    if x.ndim == 0:
        return np.full(n, np.clip(float(x), 0.0, 1.0))

    x = x.reshape(-1)
    if len(x) == 0:
        return np.zeros(n)
    if len(x) != n:
        x = np.interp(
            np.linspace(0.0, 1.0, n),
            np.linspace(0.0, 1.0, len(x)),
            x,
        )

    x = np.clip(np.nan_to_num(x), 0.0, 1.0)
    a = np.exp(-1.0 / (R * 0.006))
    return lfilter([1.0 - a], [1.0, -a], x, zi=[a * x[0]])[0]


def _env(n, attack, decay, power=1.0):
    t = _time(n)
    return _smooth(t / max(attack, 1.0 / R)) * np.exp(
        -(t / max(decay, 1.0 / R)) ** power
    )


def _bell(t, center, left, right=None):
    if right is None:
        right = left
    width = np.where(t < center, left, right)
    return np.exp(-0.5 * ((t - center) / np.maximum(width, 1.0 / R)) ** 2)


def _window(n, attack=0.002, release=0.025):
    t = _time(n)
    return _smooth(t / max(attack, 1.0 / R)) * _smooth(
        (n / R - t - 1.0 / R) / max(release, 1.0 / R)
    )


def _add(bus, start, sound, gain=1.0, pan=0.0):
    if len(sound) == 0:
        return
    i = int(round(start * R))
    j = max(0, -i)
    i = max(0, i)
    count = min(len(sound) - j, len(bus) - i)
    if count <= 0:
        return

    s = sound[j:j + count]
    if np.ndim(gain):
        gain = np.asarray(gain)[j:j + count]
    if np.ndim(pan):
        pan = np.asarray(pan)[j:j + count]

    p = np.clip(pan, -0.98, 0.98)
    a = s * gain
    bus[i:i + count, 0] += a * np.sqrt(1.0 - p)
    bus[i:i + count, 1] += a * np.sqrt(1.0 + p)


def _burst(rng, d, lo, hi, attack=0.002, decay=None, color="pink"):
    n = _n(d)
    if decay is None:
        decay = d * 0.29
    x = _colored(rng, n, color, lo, hi)
    x *= _env(n, attack, decay)
    x *= _vary(rng, n, 0.42, 8.0)
    return x * _window(n, min(attack, 0.0008), min(0.02, d * 0.15))


def _poisson(rng, d, rate):
    count = rng.poisson(max(0.0, d * rate))
    return np.sort(rng.uniform(0.0, d, count))


def _grains(rng, n, rate, length, lo, hi, color="pink",
            density=None, groups=5, roughness=0.75):
    # Marked Poisson processes share a small bank of independently generated
    # kernels. Log-normal marks vary both grain energy and contact duration.
    out = np.zeros(n)
    d = n / R

    if density is not None:
        density = np.maximum(np.asarray(density), 0.0)
        ceiling = max(float(np.max(density)), _EPS)
    else:
        ceiling = 1.0

    count = rng.poisson(rate * d * ceiling)
    if count == 0:
        return out

    indices = rng.integers(0, n, count)
    if density is not None:
        indices = indices[rng.random(count) < density[indices] / ceiling]
    if len(indices) == 0:
        return out

    marks = rng.lognormal(0.0, roughness, len(indices))
    marks = np.minimum(marks, 8.0)
    marks *= rng.choice((-1.0, 1.0), len(indices))
    labels = rng.integers(0, groups, len(indices))

    for k in range(groups):
        mask = labels == k
        if not np.any(mask):
            continue

        dur = length * np.clip(rng.lognormal(0.0, 0.48), 0.32, 3.2)
        m = max(12, _n(dur))
        low = lo * rng.uniform(0.75, 1.25)
        high = hi * rng.uniform(0.70, 1.22)
        kernel = _colored(rng, m, color, low, high)

        attack = min(dur * rng.uniform(0.035, 0.22), 0.003)
        kernel *= _env(m, attack, dur * rng.uniform(0.18, 0.43))
        kernel *= _window(m, 0.00012, dur * 0.18)
        kernel /= np.sqrt(np.sum(kernel * kernel) + _EPS)

        train = np.zeros(n)
        np.add.at(train, indices[mask], marks[mask])
        out += fftconvolve(train, kernel, mode="full")[:n]

    # Preserve density changes instead of normalizing every time segment.
    norm = np.sqrt(max(rate, 1.0) / R * np.exp(2.0 * roughness ** 2))
    out /= max(norm, _EPS)
    out *= _vary(rng, n, 0.40, 1.1)
    return out


def _resonate(x, frequency, decay):
    frequency = np.clip(frequency, 15.0, R * 0.46)
    w = _TAU * frequency / R
    radius = np.exp(-1.0 / (R * max(decay, 0.0004)))
    return lfilter(
        [np.sin(w) * np.sqrt(max(1.0 - radius * radius, _EPS))],
        [1.0, -2.0 * radius * np.cos(w), radius * radius],
        x,
    )


# Nominal resonances are deliberately inharmonic, not harmonic series.
# Entries: modes, low-mode decay, contact duration, contact LP, dry fraction.
_MATERIALS = {
    "soil": (
        (39, 63, 89, 137, 214, 359, 604, 1080),
        0.055, 0.0130, 1450, 0.62,
    ),
    "cloth": (
        (54, 93, 148, 231, 374, 628, 1170, 2120),
        0.042, 0.0060, 5200, 0.72,
    ),
    "canvas": (
        (83, 142, 226, 351, 588, 987, 1630, 2740, 4810),
        0.033, 0.0028, 9300, 0.80,
    ),
    "grass": (
        (58, 92, 157, 246, 432, 810, 1480),
        0.035, 0.0090, 2800, 0.75,
    ),
    "stone": (
        (93, 155, 263, 398, 617, 977, 1490, 2280, 3530),
        0.078, 0.0037, 5200, 0.47,
    ),
    "granite": (
        (70, 127, 219, 346, 548, 866, 1367, 2100, 3420, 5260),
        0.102, 0.0031, 6100, 0.46,
    ),
    "brick": (
        (126, 217, 347, 568, 912, 1410, 2160, 3260, 4820),
        0.046, 0.0026, 6400, 0.64,
    ),
    "paver": (
        (144, 239, 381, 587, 921, 1470, 2230, 3680),
        0.034, 0.0038, 4400, 0.62,
    ),
    "wood": (
        (83, 146, 231, 384, 614, 1010, 1640, 2810, 4580),
        0.083, 0.0038, 5600, 0.52,
    ),
    "frame": (
        (55, 98, 167, 281, 459, 738, 1180, 1940, 3190),
        0.130, 0.0051, 4600, 0.49,
    ),
    "board": (
        (107, 181, 286, 441, 719, 1168, 1870, 3090, 4890),
        0.092, 0.0033, 6700, 0.56,
    ),
    "steel": (
        (87, 153, 267, 432, 711, 1128, 1837, 2960, 4780, 7480),
        0.220, 0.0018, 10200, 0.42,
    ),
    "track": (
        (123, 218, 359, 578, 943, 1510, 2370, 3920, 5990),
        0.081, 0.0022, 6900, 0.53,
    ),
    "roof": (
        (61, 109, 178, 294, 482, 763, 1250, 1980, 3170, 5260),
        0.172, 0.0023, 8700, 0.58,
    ),
    "tile": (
        (173, 287, 452, 741, 1190, 1820, 2910, 4610, 6980),
        0.066, 0.0028, 6900, 0.53,
    ),
    "rubber": (
        (84, 146, 239, 380, 617, 980, 1630),
        0.044, 0.0062, 2900, 0.66,
    ),
    "twig": (
        (231, 382, 629, 1021, 1630, 2620, 4280, 7100),
        0.027, 0.0012, 10800, 0.78,
    ),
}


def _hit(rng, material, scale=1.0, hardness=1.0, duration=None,
         bounces=None, damping=1.0):
    modes, decay, contact, cutoff, dry = _MATERIALS[material]

    scale *= rng.lognormal(0.0, 0.045)
    hardness = np.clip(hardness * rng.lognormal(0.0, 0.10), 0.3, 2.2)
    decay *= damping * rng.uniform(0.82, 1.19) / np.sqrt(scale)
    contact *= rng.uniform(0.78, 1.27) / hardness
    cutoff = min(17800.0, cutoff * hardness ** 0.75)

    if bounces is None:
        bounces = int(rng.integers(2, 7))

    gaps = rng.uniform(0.004, 0.013) / np.sqrt(hardness)
    gap_ratio = rng.uniform(0.46, 0.77)
    times = [0.0]

    for _ in range(bounces - 1):
        times.append(times[-1] + gaps)
        gaps *= gap_ratio * rng.uniform(0.88, 1.08)

    if duration is None:
        duration = min(0.85, max(0.085, decay * 4.7 + times[-1]))

    n = _n(duration)
    exc = np.zeros(n)
    attenuation = rng.uniform(0.42, 0.72)

    for j, start in enumerate(times):
        index = int(start * R)
        if index >= n:
            break

        width = contact * rng.uniform(0.68, 1.28)
        m = min(n - index, max(12, _n(width * 3.8)))
        if m < 4:
            continue

        x = _noise(rng, m, 35.0, cutoff * rng.uniform(0.76, 1.14), 2)
        x *= _env(m, width * rng.uniform(0.10, 0.28), width * 0.78)
        x *= _window(m, 0.00009, min(width * 0.5, 0.001))
        exc[index:index + m] += (
            x * attenuation ** j * rng.uniform(0.84, 1.16)
        )

    body = np.zeros(n)
    f0 = modes[0] * scale
    for frequency in modes:
        f = frequency * scale * rng.lognormal(0.0, 0.032)
        if f > R * 0.44:
            continue

        tau = decay * (f / f0) ** -0.43 * rng.uniform(0.73, 1.29)
        weight = (f / f0) ** -0.19 * rng.lognormal(0.0, 0.34)
        body += weight * _resonate(exc, f, tau)

    # Match energies over a fixed contact interval, not the entire tail.
    ref = min(n, _n(0.052))
    body /= _rms(body[:ref])
    exc /= _rms(exc[:ref])
    result = (1.0 - dry) * body + dry * exc
    result *= _window(n, 0.00037, min(duration * 0.20, 0.045))
    return result / max(_rms(result[:ref]), 0.05)


def _impact(bus, rng, start, material, gain, pan=0.0, **kwargs):
    sound = _hit(rng, material, **kwargs)
    _add(bus, start, sound, gain, pan)


def _creak(rng, d, lo, hi, rate=75.0):
    n = _n(d)
    t = _time(n)
    shape = _bell(t, d * rng.uniform(0.35, 0.62), d * 0.24, d * 0.29)
    density = shape * (0.66 + 0.6 * _mod(rng, n, 5.3))
    rub = _grains(
        rng, n, rate, 0.009, lo, hi, "pink",
        density=np.maximum(density, 0.0), groups=4, roughness=0.55,
    )
    friction = _noise(rng, n, lo * 0.8, hi)
    friction *= 0.12 * shape * _vary(rng, n, 0.9, 11.0)
    return (rub + friction) * _window(n, 0.003, min(0.035, d * 0.22))


def _leaves(rng, n, rate=130.0):
    soft = _colored(rng, n, "pink", 530, 11200)
    fine = _grains(rng, n, rate, 0.018, 1100, 12900, groups=5)
    return (0.58 * soft + 0.46 * fine) * _vary(rng, n, 0.74, 0.65)


def _finish(rng, bus, distance=3.0, wet=0.16, release=0.075,
            floor=0.0022, drive=1.20):
    n = len(bus)
    dry = np.nan_to_num(bus, copy=True)
    dry = _filter(dry, 21.0, 0.0, 2)

    # Slightly different microphone responses and fractional phase shifts.
    cutoff = np.clip(19000.0 / (1.0 + 0.036 * distance), 2900, 19500)
    for c in range(2):
        dry[:, c] = _filter(
            dry[:, c], 0.0, cutoff * rng.uniform(0.925, 1.035), 2
        )
        a = rng.uniform(0.12, 0.58)
        dry[:, c] = lfilter([a, 1.0], [1.0, a], dry[:, c])

    y = dry.copy()
    mono = 0.5 * (dry[:, 0] + dry[:, 1])

    if wet > 0.0:
        near = _filter(mono, 65.0, rng.uniform(4500, 8300))
        far = _filter(mono, 125.0, rng.uniform(1700, 3700))
        ground = rng.uniform(0.0025, 0.0082)
        reflections = [
            (ground, rng.uniform(0.52, 0.88), near, 0.0006),
            (rng.uniform(0.040, 0.065), 0.43, far, 0.0038),
            (rng.uniform(0.067, 0.092), 0.28, far, 0.0050),
            (rng.uniform(0.094, 0.118), 0.17, far, 0.0060),
        ]

        for delay, level, source, spread in reflections:
            p = rng.uniform(-0.76, 0.76)
            polarity = rng.choice((-1.0, 1.0)) if delay < 0.01 else 1.0
            for c in range(2):
                dt = delay + rng.uniform(-spread, spread)
                index = max(1, int(dt * R))
                if index >= n:
                    continue
                gain = np.sqrt(1.0 + (2 * c - 1) * p)
                y[index:, c] += (
                    source[:n - index] * wet * level * gain * polarity
                    * rng.uniform(0.88, 1.12)
                )

    ref = max(float(np.max(np.abs(y))), _EPS)
    if ref < 1e-9:
        for c in range(2):
            y[:, c] = _colored(rng, n, "pink", 90, 9000)
        ref = max(float(np.max(np.abs(y))), _EPS)

    y /= ref

    for c in range(2):
        noise = _colored(rng, n, "pink", 55, 12700)
        y[:, c] += floor * noise * _vary(rng, n, 0.22, 0.45)

    # Low-order microphone/preamp compression with a small asymmetry.
    bias = rng.uniform(-0.035, 0.035)
    y = np.tanh(drive * y + bias) - np.tanh(bias)

    fade = _window(
        n,
        min(0.002, n / R * 0.14),
        min(release, n / R * 0.28),
    )
    y *= fade[:, None]

    peak = np.max(np.abs(y))
    if peak > _EPS:
        y *= rng.uniform(0.884, 0.918) / peak

    return np.ascontiguousarray(np.nan_to_num(y), dtype=np.float64)


# ---------------------------------------------------------------------------
# Parachuting and movement through air
# ---------------------------------------------------------------------------

def wind_freefall(rng, d, speed):
    n = _n(d)
    v = _control(speed, n)
    bus = _scene(d)

    gust = _vary(rng, n, 0.46, 0.45)
    pressure = _colored(rng, n, "brown", 24, 310)
    pressure *= _vary(rng, n, 0.83, 3.1)
    _add(bus, 0, pressure, (0.12 + 0.76 * v ** 1.5) * gust,
         0.22 * _mod(rng, n, 1.4))

    # Wake shedding is irregular; the flutter rate controls contact density,
    # not a sinusoidal oscillator in the audible signal.
    flutter_rate = rng.uniform(18.0, 23.0) + 5.0 * _mod(rng, n, 2.4)
    flutter_rate = np.clip(flutter_rate, 14.0, 28.0)
    phase = np.cumsum(flutter_rate) / R
    events = np.flatnonzero(np.diff(np.floor(phase)) > 0)

    for c in range(2):
        low = _colored(rng, n, "brown", 42, 760)
        mid = _colored(rng, n, "pink", 190, 4200)
        high = _noise(rng, n, 2800, rng.uniform(12600, 17300))
        turbulence = _vary(rng, n, 0.64, 1.9)

        x = (
            low * (0.12 + 0.48 * v)
            + mid * (0.05 + 0.57 * v ** 1.4)
            + high * (0.009 + 0.30 * v ** 2.6)
        )
        bus[:, c] += x * gust * turbulence

        train = np.zeros(n)
        index = events + rng.integers(-110, 111, len(events))
        index = index[(index >= 0) & (index < n)]
        train[index] = rng.lognormal(-0.15, 0.46, len(index))
        kernel = _burst(rng, 0.034, 115, 3900, 0.0012, 0.008)
        flutter = fftconvolve(train, kernel, mode="full")[:n]
        bus[:, c] += flutter * (0.10 + 0.48 * v) * turbulence

        fabric = _grains(rng, n, 42, 0.022, 470, 7400, groups=4)
        bus[:, c] += 0.095 * fabric * (0.12 + v ** 1.6)

    return _finish(rng, bus, 0.25, 0.012, 0.085, 0.0015, 1.48)


def canopy_open(rng):
    d = 1.20
    n = _n(d)
    t = _time(n)
    bus = _scene(d)

    center = rng.uniform(0.28, 0.38)
    rush = _bell(t, center, 0.135, 0.275)

    for pan in (-0.68, 0.64):
        fabric = _leaves(rng, n, 340)
        air = _colored(rng, n, "brown", 38, 1400)
        _add(bus, 0, fabric, 0.31 * rush, pan)
        _add(bus, 0, air, 0.36 * rush, pan * 0.65)

    count = int(rng.integers(3, 6))
    times = np.cumsum(rng.uniform(0.033, 0.081, count)) + 0.087
    for j, start in enumerate(times):
        _impact(
            bus, rng, start, "canvas",
            rng.uniform(0.57, 1.12) * (0.83 + 0.17 * j / count),
            rng.uniform(-0.68, 0.68),
            scale=rng.uniform(0.76, 1.27),
            hardness=rng.uniform(0.91, 1.38),
        )

    thump = times[-1] + rng.uniform(0.025, 0.067)
    _impact(bus, rng, thump, "cloth", 1.75, -0.07,
            scale=0.62, hardness=0.69, damping=1.65)
    _add(bus, thump - 0.014,
         _burst(rng, 0.42, 25, 235, 0.012, 0.105, "brown"), 1.42, 0.06)

    for pan in (-0.44, 0.39):
        _add(bus, thump + rng.uniform(0.025, 0.15),
             _creak(rng, 0.42, 540, 4600, 125), 0.25, pan)

    _add(bus, 0.57, _burst(rng, 0.54, 180, 9200, 0.038, 0.16),
         0.24, 0.28)
    return _finish(rng, bus, 0.65, 0.035, 0.14)


def canopy_flutter(rng, d):
    n = _n(d)
    bus = _scene(d)
    gust = _vary(rng, n, 0.85, 0.56)

    for pan in (-0.72, 0.68):
        cloth = _grains(rng, n, 86, 0.033, 360, 10300,
                        groups=6, roughness=0.63)
        air = _colored(rng, n, "pink", 110, 5100)
        _add(bus, 0, cloth, 0.40 * gust, pan)
        _add(bus, 0, air, 0.20 * gust * _vary(rng, n, 0.5, 1.8), pan)

    for start in _poisson(rng, d, 4.5):
        index = min(n - 1, int(start * R))
        _impact(bus, rng, start, "cloth",
                rng.uniform(0.13, 0.38) * gust[index],
                rng.uniform(-0.72, 0.72),
                scale=rng.uniform(1.2, 2.7), hardness=1.35,
                damping=0.55, duration=0.095)

    for start in _poisson(rng, d, 0.76):
        _add(bus, start, _creak(rng, rng.uniform(0.10, 0.28), 590, 5100),
             rng.uniform(0.055, 0.14), rng.uniform(-0.7, 0.7))

    return _finish(rng, bus, 0.75, 0.028, 0.10)


def landing_grass(rng):
    d = 1.13
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    heel = rng.uniform(0.13, 0.19)
    other = heel + rng.uniform(0.115, 0.213)
    side = rng.choice((-1.0, 1.0))

    for start, pan, gain in (
        (heel, -0.30 * side, 1.0),
        (other, 0.34 * side, rng.uniform(0.82, 1.15)),
    ):
        _impact(bus, rng, start, "grass", 0.95 * gain, pan,
                scale=0.88, hardness=0.77)
        _impact(bus, rng, start + 0.019, "soil", 1.36 * gain, pan,
                scale=0.78, damping=1.28)
        _impact(bus, rng, start + rng.uniform(0.046, 0.080),
                "rubber", 0.41, pan * 0.8, scale=0.92)
        _add(bus, start - 0.035,
             _burst(rng, 0.30, 270, 7800, 0.018, 0.081), 0.54, pan)

    body = _bell(t, other + 0.085, 0.047, 0.115)
    _add(bus, 0, _colored(rng, n, "brown", 26, 180), body * 0.92, 0.03)

    for pan in (-0.56, 0.59):
        _add(bus, 0, _leaves(rng, n, 240),
             0.26 * _bell(t, other, 0.145, 0.26), pan)

    for start in np.sort(rng.uniform(other + 0.01, other + 0.45,
                                     int(rng.integers(5, 10)))):
        _impact(bus, rng, start, "track", rng.uniform(0.044, 0.125),
                rng.uniform(-0.45, 0.45), scale=rng.uniform(1.5, 2.8),
                duration=0.14, damping=0.65)

    return _finish(rng, bus, 1.4, 0.12, 0.13)


# ---------------------------------------------------------------------------
# Earthmoving machinery
# ---------------------------------------------------------------------------

def _engine_train(rng, rpm):
    n = len(rpm)
    # Four-stroke inline six: three firings per crankshaft revolution.
    phase = np.cumsum(rpm / (20.0 * R))
    crossings = np.flatnonzero(np.diff(np.floor(phase)) > 0) + 1
    offsets = rng.normal(0.0, 0.00048 * R, len(crossings)).astype(int)
    index = np.clip(crossings + offsets, 0, n - 1)

    cylinder_gain = rng.uniform(0.81, 1.16, 6)
    cylinder_gain *= np.array([1.04, 0.93, 1.02, 0.91, 1.06, 0.96])
    gain = cylinder_gain[np.arange(len(index)) % 6]
    gain *= rng.lognormal(-0.012, 0.115, len(index))
    return index, gain


def diesel(rng, d, load):
    n = _n(d)
    bus = _scene(d)
    v = _control(load, n)
    rpm = 1100.0 + 800.0 * v
    rpm += 34.0 * _mod(rng, n, 0.67) + 18.0 * _mod(rng, n, 8.4)
    rpm = np.clip(rpm, 1020.0, 1980.0)

    index, levels = _engine_train(rng, rpm)
    levels *= 0.58 + 0.79 * v[index]

    exhaust = np.zeros(n)
    clatter = np.zeros(n)
    combustion = np.zeros(n)

    # Different cylinders excite slightly different exhaust paths.
    for k in range(6):
        train = np.zeros(n)
        np.add.at(train, index[k::6], levels[k::6])
        m = _n(0.057)
        t = _time(m)
        width = rng.uniform(0.0021, 0.0045)

        pulse = _noise(rng, m, 32, 1350)
        pulse *= _env(m, 0.0005, width * 1.8)
        pressure = (
            _env(m, 0.00035, width)
            - 0.35 * _env(m, 0.002, width * 2.5)
        )
        pulse = 0.60 * pulse + 1.2 * pressure
        pulse *= _window(m, 0.00024, 0.007)

        kernel = 0.48 * pulse
        for f, tau, gain in (
            (89, 0.012, 1.0),
            (172, 0.009, 0.73),
            (318, 0.006, 0.48),
            (617, 0.004, 0.32),
        ):
            kernel += gain * _resonate(
                pulse, f * rng.uniform(0.91, 1.09), tau
            )
        exhaust += fftconvolve(train, kernel, mode="full")[:n]

        kc = _burst(rng, 0.025, 780, 7600, 0.0003, 0.0021, "white")
        clatter += fftconvolve(train, kc, mode="full")[:n]

        kb = _burst(rng, 0.036, 42, 370, 0.0007, 0.006, "brown")
        combustion += fftconvolve(train, kb, mode="full")[:n]

    exhaust = _unit(_filter(exhaust, 28, 1800))
    combustion = _unit(combustion)
    clatter = _unit(clatter)

    vibration = _vary(rng, n, 0.19, 1.6)
    _add(bus, 0, exhaust, (0.61 + 0.63 * v) * vibration, -0.13)
    _add(bus, 0, combustion, 0.51 + 0.32 * v, 0.10)
    _add(bus, 0, clatter, 0.12 + 0.16 * v, 0.28)

    # Turbo is turbulent narrow-band air, not a swept oscillator.
    for pan in (-0.47, 0.55):
        whine = (
            0.52 * _noise(rng, n, 1570, 2080, 3) * (1.0 - v)
            + 0.72 * _noise(rng, n, 2220, 2950, 3) * v
            + 0.30 * _noise(rng, n, 3400, 4670, 3) * v ** 2
        )
        _add(bus, 0, whine, (0.019 + 0.048 * v) * _vary(rng, n), pan)

        rumble = _colored(rng, n, "brown", 26, 260)
        _add(bus, 0, rumble,
             (0.19 + 0.22 * v) * _vary(rng, n, 0.29, 2.5), pan)

        ticks = _grains(rng, n, 155, 0.011, 510, 6100, "pink",
                        groups=5, roughness=0.48)
        _add(bus, 0, ticks, 0.060 + 0.073 * v, pan)

    return _finish(rng, bus, 5.3, 0.19, 0.11, 0.0018, 1.54)


def tracks(rng, d, speed):
    n = _n(d)
    bus = _scene(d)
    v = _control(speed, n)
    movement = 0.035 + v ** 0.78

    for pan in (-0.58, 0.57):
        soil = _colored(rng, n, "brown", 36, 870)
        grit = _grains(rng, n, 240, 0.017, 140, 4400,
                       groups=5, roughness=0.65)
        _add(bus, 0, soil, 0.43 * movement * _vary(rng, n), pan)
        _add(bus, 0, grit, 0.27 * movement, pan)

        rate = (1.7 + 12.8 * v) * (1.0 + 0.18 * _mod(rng, n, 1.1))
        phase = np.cumsum(rate) / R + rng.random()
        events = np.flatnonzero(np.diff(np.floor(phase)) > 0)
        train = np.zeros(n)
        labels = rng.integers(0, 4, len(events))

        for group in range(4):
            ii = events[labels == group]
            ii = np.clip(
                ii + rng.normal(0, 0.006 * R, len(ii)).astype(int),
                0, n - 1,
            )
            train.fill(0.0)
            np.add.at(train, ii,
                      rng.lognormal(-0.12, 0.39, len(ii)) * movement[ii])
            kernel = _hit(rng, "track", scale=rng.uniform(0.75, 1.21),
                          damping=rng.uniform(0.68, 1.0), duration=0.22)
            kernel = _filter(kernel, 54, rng.uniform(2800, 4700))
            x = fftconvolve(train, kernel, mode="full")[:n]
            _add(bus, 0, x, 0.78, pan + rng.uniform(-0.10, 0.10))

    for start in _poisson(rng, d, 1.25):
        index = min(n - 1, int(start * R))
        dur = rng.uniform(0.095, 0.35)
        m = _n(dur)
        f = rng.uniform(980, 2320)
        friction = _noise(rng, m, f * 0.74, f * 1.26, 3)
        friction += 0.43 * _noise(rng, m, f * 1.56, f * 2.17)
        friction *= _vary(rng, m, 0.91, 12.0)
        friction *= _bell(_time(m), dur * 0.43, dur * 0.21, dur * 0.23)
        friction *= _window(m, 0.008, 0.035)
        _add(bus, start, friction, 0.14 * movement[index],
             rng.uniform(-0.65, 0.65))

    return _finish(rng, bus, 4.1, 0.18, 0.10, 0.002, 1.42)


def tree_fall(rng):
    d = 2.40
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    impact = rng.uniform(1.56, 1.75)

    for pan in (-0.66, 0.61):
        leaves = _leaves(rng, n, 310)
        rush = _bell(t, impact - 0.13, 0.39, 0.24)
        _add(bus, 0, leaves, 0.29 * rush, pan)
        air = _colored(rng, n, "brown", 34, 1100)
        _add(bus, 0, air, 0.49 * rush * _vary(rng, n), pan * 0.76)

    # Accelerating tensile failure, then the last load-bearing fibres break.
    count = int(rng.integers(22, 38))
    u = np.sort(rng.random(count))
    times = 0.045 + (impact - 0.29) * (1.0 - (1.0 - u) ** 1.75)

    for start in times:
        progress = start / impact
        _impact(bus, rng, start, "twig",
                rng.uniform(0.070, 0.18) * (0.55 + 1.6 * progress),
                rng.uniform(-0.44, 0.42),
                scale=rng.uniform(0.65, 1.46),
                duration=rng.uniform(0.045, 0.092),
                damping=0.82)

    for start in np.sort(rng.uniform(impact - 0.47, impact - 0.13,
                                     int(rng.integers(2, 4)))):
        _impact(bus, rng, start, "wood", rng.uniform(0.67, 1.12),
                rng.uniform(-0.26, 0.25), scale=rng.uniform(0.64, 1.04),
                hardness=1.42, damping=1.18)
        _add(bus, start, _burst(rng, 0.17, 170, 7700, 0.0008, 0.032),
             0.63, rng.uniform(-0.36, 0.35))

    _add(bus, 0.15, _creak(rng, impact - 0.30, 105, 1700, 110),
         0.25, -0.22)

    _impact(bus, rng, impact, "soil", 2.05, 0.12, scale=0.62,
            hardness=0.80, damping=1.85)
    _impact(bus, rng, impact + 0.021, "wood", 1.17, 0.18,
            scale=0.61, hardness=0.74, damping=1.35)
    _add(bus, impact - 0.015,
         _burst(rng, 0.61, 23, 187, 0.014, 0.165, "brown"),
         2.01, 0.07)

    for start in _poisson(rng, d - impact, 23.0) + impact:
        age = start - impact
        _impact(bus, rng, start, "twig",
                rng.uniform(0.11, 0.43) * np.exp(-age / 0.29),
                rng.uniform(-0.80, 0.80), scale=rng.uniform(0.58, 1.32),
                duration=0.095)

    return _finish(rng, bus, 7.0, 0.24, 0.18, 0.0018, 1.39)


def earth_push(rng, d):
    n = _n(d)
    bus = _scene(d)
    force = _vary(rng, n, 0.69, 0.52)

    for pan in (-0.63, 0.59):
        dirt = _colored(rng, n, "brown", 35, 770)
        gravel = _grains(rng, n, 390, 0.019, 120, 5400, "pink",
                         groups=7, roughness=0.83)
        sand = _grains(rng, n, 850, 0.006, 850, 9500, "pink",
                       groups=4, roughness=0.63)
        _add(bus, 0, dirt, 0.54 * force, pan)
        _add(bus, 0, gravel, 0.47 * force, pan)
        _add(bus, 0, sand, 0.15 * force * _vary(rng, n), pan)

    blade = _colored(rng, n, "pink", 105, 1280)
    blade = sum(
        gain * _resonate(blade, f * rng.uniform(0.94, 1.06), tau)
        for f, tau, gain in ((132, 0.015, 0.9), (247, 0.012, 0.7),
                             (413, 0.008, 0.47), (799, 0.005, 0.35))
    )
    _add(bus, 0, _unit(blade), 0.19 * force, 0.08)

    for start in _poisson(rng, d, 4.6):
        material = rng.choice(("twig", "stone", "soil"), p=(0.45, 0.35, 0.20))
        _impact(bus, rng, start, material, rng.uniform(0.14, 0.44),
                rng.uniform(-0.66, 0.66), scale=rng.uniform(0.68, 1.52),
                damping=0.65, duration=0.14)

    for start in _poisson(rng, d, 0.86):
        _add(bus, start, _creak(rng, rng.uniform(0.13, 0.34), 130, 3100),
             0.18, rng.uniform(-0.45, 0.45))

    return _finish(rng, bus, 4.4, 0.18, 0.12, 0.002, 1.38)


def excavator_dig(rng):
    d = 1.40
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    bite = rng.uniform(0.15, 0.23)

    _impact(bus, rng, bite, "soil", 1.49, -0.18,
            scale=0.69, damping=1.35)
    _impact(bus, rng, bite + 0.017, "steel", 0.58, -0.25,
            scale=0.72, damping=0.55, hardness=0.73)
    _add(bus, bite, _burst(rng, 0.47, 30, 410, 0.006, 0.13, "brown"),
         0.92, -0.12)

    scrape = _bell(t, 0.49, 0.145, 0.20)
    pour = _bell(t, 0.94, 0.145, 0.218)
    hiss = _bell(t, 0.62, 0.26, 0.27)

    for pan in (-0.54, 0.58):
        hydraulic = _noise(rng, n, 1450, 10800)
        hydraulic *= _vary(rng, n, 0.47, 3.3)
        _add(bus, 0, hydraulic, 0.125 * hiss, pan)

        grit = _grains(rng, n, 460, 0.016, 115, 6100,
                       density=0.08 + scrape + 0.8 * pour, groups=6)
        _add(bus, 0, grit, 0.47 * (scrape + pour), pan)

        falling = _grains(rng, n, 680, 0.009, 350, 8800,
                          density=0.04 + 1.5 * pour, groups=5)
        _add(bus, 0, falling, 0.28 * pour, pan)

        soil = _colored(rng, n, "brown", 45, 790)
        _add(bus, 0, soil, 0.44 * scrape + 0.29 * pour, pan)

    for start in np.sort(rng.uniform(0.32, 1.20, int(rng.integers(7, 14)))):
        _impact(bus, rng, start, rng.choice(("stone", "soil", "twig")),
                rng.uniform(0.075, 0.29), rng.uniform(-0.59, 0.58),
                scale=rng.uniform(0.83, 1.64), duration=0.135, damping=0.6)

    _add(bus, 0.45, _creak(rng, 0.39, 200, 2700, 92), 0.19, 0.23)
    return _finish(rng, bus, 4.6, 0.20, 0.14, 0.002, 1.37)


# ---------------------------------------------------------------------------
# Construction, masonry and ground contacts
# ---------------------------------------------------------------------------

def stone_drop(rng, size):
    size = float(np.clip(size, 0.0, 1.0))
    d = 0.83 + 0.34 * size
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    scale = 1.36 - 0.76 * size
    count = int(rng.integers(5, 10))
    start = rng.uniform(0.045, 0.086)
    gap = rng.uniform(0.084, 0.126)
    origin = rng.uniform(-0.32, 0.32)

    for j in range(count):
        gain = (1.0 if j == 0 else rng.uniform(0.48, 0.94))
        gain *= np.exp(-0.20 * j)
        _impact(bus, rng, start, "stone", gain,
                origin + rng.uniform(-0.25, 0.25),
                scale=scale * rng.uniform(0.87, 1.21),
                hardness=rng.uniform(0.65, 1.12),
                damping=0.79 + 0.30 * size)
        if j == 0:
            first = start
        start += gap * rng.uniform(0.75, 1.23)
        gap *= rng.uniform(0.73, 0.92)

    _impact(bus, rng, first + 0.012, "soil", 0.82 + 0.76 * size,
            origin * 0.7, scale=0.92 - 0.31 * size, damping=1.45)
    _add(bus, first, _burst(rng, 0.53, 26, 245, 0.008, 0.105, "brown"),
         0.57 + 0.80 * size, origin * 0.57)

    debris = _bell(t, first + 0.09, 0.05, 0.22 + 0.06 * size)
    for pan in (-0.57, 0.61):
        _add(bus, 0, _grains(rng, n, 220, 0.012, 240, 6300),
             0.16 * debris, pan)

    return _finish(rng, bus, 3.1, 0.17, 0.125, 0.002, 1.40)


def slab_thud(rng, kind):
    settings = {
        "granite": (0.96, 0.78, 1.35, 0.85, 1.12),
        "brick": (0.69, 1.08, 0.70, 1.08, 0.84),
        "frame": (0.94, 0.81, 0.93, 0.92, 1.18),
        "board": (0.73, 1.06, 0.56, 1.10, 0.91),
        "steel": (1.12, 0.85, 1.01, 1.04, 1.19),
        "roof": (1.23, 0.81, 1.38, 1.12, 1.15),
    }
    if kind not in settings:
        raise ValueError("kind must be granite, brick, frame, board, steel or roof")

    d, scale, mass, hardness, damping = settings[kind]
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    start = rng.uniform(0.046, 0.091)
    pan = rng.uniform(-0.35, 0.35)

    _impact(bus, rng, start, kind, 1.15, pan,
            scale=scale, hardness=hardness, damping=damping)
    _impact(bus, rng, start + rng.uniform(0.013, 0.038), kind,
            rng.uniform(0.42, 0.76), -pan + rng.uniform(-0.20, 0.20),
            scale=scale * rng.uniform(0.91, 1.17),
            hardness=hardness * 0.83, damping=damping * 0.83)

    _impact(bus, rng, start + 0.009, "soil", mass, pan * 0.6,
            scale=0.70, hardness=0.72, damping=1.24)

    low = _burst(rng, 0.51, 27, 260, 0.007, 0.115, "brown")
    _add(bus, start, low, 0.68 * mass, pan * 0.42)

    if kind in ("frame", "board"):
        _add(bus, start + 0.032, _creak(rng, 0.30, 180, 3400, 85),
             0.24, -pan)
        for offset in np.cumsum(rng.uniform(0.022, 0.065, 3)):
            _impact(bus, rng, start + offset, "wood",
                    0.20 * np.exp(-offset / 0.22), rng.uniform(-0.57, 0.57),
                    scale=rng.uniform(1.1, 1.7), damping=0.67)

    if kind == "roof":
        for offset in np.sort(rng.uniform(0.016, 0.43,
                                           int(rng.integers(7, 13)))):
            _impact(bus, rng, start + offset, "roof",
                    rng.uniform(0.26, 0.64) * np.exp(-offset / 0.37),
                    rng.uniform(-0.78, 0.78),
                    scale=rng.uniform(0.77, 1.55),
                    hardness=rng.uniform(0.84, 1.35),
                    damping=rng.uniform(0.55, 0.93))
        _impact(bus, rng, start + 0.045, "frame", 1.31, 0.03,
                scale=0.62, damping=1.54)

    if kind == "steel":
        _add(bus, start + 0.055, _creak(rng, 0.24, 610, 4500, 150),
             0.14, pan + 0.24)

    if kind in ("granite", "brick"):
        for offset in np.sort(rng.uniform(0.045, 0.29, 5)):
            _impact(bus, rng, start + offset, "brick",
                    0.15 * np.exp(-offset / 0.20),
                    rng.uniform(-0.56, 0.56), scale=rng.uniform(1.25, 2.15),
                    damping=0.56, duration=0.10)

    dust = _bell(t, start + 0.095, 0.050, 0.196)
    for side in (-0.56, 0.59):
        _add(bus, 0, _grains(rng, n, 295, 0.011, 380, 8400),
             0.12 * dust, side)
        _add(bus, 0, _colored(rng, n, "pink", 230, 4500),
             0.083 * dust, side)

    return _finish(rng, bus, 3.6, 0.19, 0.13, 0.002, 1.37)


def _paver_event(rng, bus, start, pan, gain):
    scale = rng.uniform(0.90, 1.14)
    _impact(bus, rng, start, "paver", 0.81 * gain, pan,
            scale=scale, hardness=0.83, duration=0.14, damping=0.82)
    _impact(bus, rng, start + rng.uniform(0.008, 0.022), "soil",
            0.33 * gain, pan - 0.025, scale=1.23,
            duration=0.105, damping=0.56)

    tap = start + rng.uniform(0.088, 0.129)
    _impact(bus, rng, tap, "rubber", 0.84 * gain, pan + 0.025,
            scale=1.16, hardness=1.12, duration=0.105, damping=0.73)
    _impact(bus, rng, tap + 0.003, "paver", 0.47 * gain, pan,
            scale=scale * 1.05, hardness=0.78,
            duration=0.105, damping=0.63)

    n = _n(0.162)
    grit = _grains(rng, n, 235, 0.0065, 650, 8500, groups=3)
    grit *= _env(n, 0.002, 0.046) * _window(n, 0.001, 0.024)
    _add(bus, start, grit, 0.13 * gain, pan)


def paver_click(rng):
    bus = _scene(0.25)
    _paver_event(rng, bus, rng.uniform(0.008, 0.017),
                 rng.uniform(-0.25, 0.25), 1.0)
    return _finish(rng, bus, 1.35, 0.055, 0.036, 0.0016, 1.22)


def paver_run(rng, d, rate):
    n = _n(d)
    bus = _scene(d)
    rate = max(0.10, float(rate))
    start = min(d * 0.09, rng.uniform(0.02, 0.09))
    tempo = rng.uniform(0.94, 1.06)
    event = 0

    while start < d:
        pos = np.clip(start / max(d, _EPS), 0.0, 1.0)
        pan = -0.81 + 1.62 * _smooth(pos) + rng.uniform(-0.065, 0.065)
        gain = rng.lognormal(-0.06, 0.16) * (0.85 + 0.15 * np.sin(np.pi * pos))
        _paver_event(rng, bus, start, pan, gain)

        if event % 4 == 0:
            tempo = np.clip(tempo * rng.lognormal(0.0, 0.065), 0.80, 1.22)

        interval = rng.lognormal(-0.018, 0.19) / (rate * tempo)
        if rng.random() < 0.09:
            interval *= rng.uniform(1.25, 1.73)
        start += max(0.035, interval)
        event += 1

    for pan in (-0.62, 0.60):
        sand = _grains(rng, n, 145, 0.018, 330, 6700, groups=4)
        _add(bus, 0, sand, 0.035 * _vary(rng, n, 0.65), pan)

    return _finish(rng, bus, 2.7, 0.13, 0.08, 0.0019, 1.26)


# ---------------------------------------------------------------------------
# Planting, footsteps and domestic Foley
# ---------------------------------------------------------------------------

def seed_scatter(rng):
    d = 0.70
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    release = rng.uniform(0.141, 0.198)

    sleeve = _colored(rng, n, "pink", 190, 7300)
    sleeve *= _bell(t, release - 0.051, 0.046, 0.070)
    _add(bus, 0, sleeve, 0.36, np.linspace(-0.52, 0.19, n))

    _add(bus, release - 0.08,
         _burst(rng, 0.22, 520, 9700, 0.018, 0.061), 0.22, -0.39)

    for pan in (-0.71, -0.21, 0.35, 0.73):
        arrival = release + rng.uniform(0.046, 0.16)
        envelope = _bell(t, arrival + 0.052, 0.041, rng.uniform(0.073, 0.129))
        seeds = _grains(
            rng, n, rng.uniform(155, 260), 0.0058, 760, 11400,
            "pink", density=envelope, groups=6, roughness=0.85,
        )
        _add(bus, 0, seeds, rng.uniform(0.19, 0.32), pan)

        soil = _grains(rng, n, 90, 0.008, 185, 2800,
                       density=envelope, groups=3)
        _add(bus, 0, soil, 0.11, pan * 0.8)

    return _finish(rng, bus, 1.1, 0.085, 0.097, 0.0019, 1.20)


def grass_grow(rng, d):
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    growth = _smooth(t / max(0.90 * d, _EPS))
    density = (0.08 + 1.53 * growth) * _vary(rng, n, 0.64, 0.67)

    for pan in (-0.73, 0.64):
        foliage = _grains(rng, n, 205, 0.022, 510, 10600,
                          density=density, groups=6, roughness=0.74)
        stems = _grains(rng, n, 52, 0.036, 170, 4100,
                        density=density, groups=5, roughness=0.81)
        soft = _colored(rng, n, "pink", 290, 7500)
        _add(bus, 0, foliage, 0.35 * (0.55 + 0.45 * growth), pan)
        _add(bus, 0, stems, 0.22 * (0.40 + 0.60 * growth), pan * 0.72)
        _add(bus, 0, soft, 0.13 * density, pan)

    for start in _poisson(rng, d, 4.2):
        pos = min(n - 1, int(start * R))
        if rng.random() > 0.13 + 0.83 * growth[pos]:
            continue
        _add(bus, start, _creak(rng, rng.uniform(0.040, 0.14),
                                rng.uniform(450, 1300), 6400, 110),
             rng.uniform(0.040, 0.14), rng.uniform(-0.78, 0.78))

    return _finish(rng, bus, 1.15, 0.095, 0.12, 0.0022, 1.19)


def plant_pop(rng):
    d = 0.50
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    start = rng.uniform(0.09, 0.147)

    _impact(bus, rng, start, "soil", 0.91, rng.uniform(-0.22, 0.22),
            scale=1.24, hardness=0.78, damping=0.71, duration=0.22)
    _impact(bus, rng, start + 0.035, "grass", 0.46, -0.12,
            scale=1.26, damping=0.63, duration=0.15)

    for pan in (-0.59, 0.62):
        foliage = _leaves(rng, n, 265)
        motion = _bell(t, start + 0.055, 0.071, 0.11)
        _add(bus, 0, foliage, 0.32 * motion, pan)
        dirt = _grains(rng, n, 285, 0.012, 180, 4900,
                       density=0.05 + motion, groups=4)
        _add(bus, 0, dirt, 0.23 * motion, pan * 0.75)

    _add(bus, start + 0.041, _creak(rng, 0.18, 400, 4500, 95),
         0.12, 0.26)
    return _finish(rng, bus, 1.1, 0.09, 0.079, 0.0019, 1.25)


def step(rng, surface):
    if surface not in ("paving", "grass", "tile"):
        raise ValueError("surface must be paving, grass or tile")

    d = rng.uniform(0.39, 0.49)
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    heel = rng.uniform(0.037, 0.064)
    toe = heel + rng.uniform(0.108, 0.166)
    side = rng.choice((-1.0, 1.0))
    pan = side * rng.uniform(0.09, 0.31)
    mass = rng.uniform(0.84, 1.22)

    _impact(bus, rng, heel, "rubber", 0.91 * mass, pan,
            scale=rng.uniform(0.80, 1.07), hardness=0.86, damping=0.79)
    _impact(bus, rng, toe, "rubber", 0.62 * mass, pan * 0.66,
            scale=rng.uniform(1.01, 1.28), hardness=0.77, damping=0.68)

    if surface == "grass":
        for start, gain in ((heel, 0.73), (toe, 0.55)):
            _impact(bus, rng, start + 0.006, "grass", gain, pan,
                    scale=rng.uniform(0.8, 1.1), damping=0.73)
            _impact(bus, rng, start + 0.012, "soil", gain * 0.69, pan,
                    scale=0.99, hardness=0.68, damping=0.72)
        for p in (pan - 0.35, pan + 0.35):
            grass = _leaves(rng, n, 310)
            shape = _bell(t, heel + 0.018, 0.032, 0.071)
            shape += 0.74 * _bell(t, toe + 0.03, 0.032, 0.071)
            _add(bus, 0, grass, 0.31 * shape, p)
        scuff_band = (260, 6900)
        wet = 0.10
    else:
        material = "tile" if surface == "tile" else "paver"
        for start, gain in ((heel, 0.57), (toe, 0.37)):
            _impact(bus, rng, start + 0.002, material, gain, pan,
                    scale=rng.uniform(0.90, 1.19),
                    hardness=0.68, damping=0.81)

        if surface == "tile":
            scuff_band = (690, 8300)
            wet = 0.24
            if rng.random() < 0.65:
                rub = _creak(rng, 0.10, 1050, 3900, 165)
                _add(bus, toe + 0.018, rub, 0.13, pan)
        else:
            scuff_band = (370, 6400)
            wet = 0.15
            grit = _grains(rng, n, 170, 0.009, 430, 6800,
                           density=_bell(t, toe, 0.091, 0.071), groups=4)
            _add(bus, 0, grit, 0.12, pan)

    scuff = _burst(rng, 0.145, *scuff_band, attack=0.009, decay=0.043)
    _add(bus, toe - rng.uniform(0.024, 0.057), scuff, 0.28, pan * 0.8)
    _add(bus, heel - 0.022,
         _burst(rng, 0.124, 185, 5700, 0.011, 0.036), 0.11, -pan)
    return _finish(rng, bus, 1.45, wet, 0.065, 0.0018, 1.25)


def furniture(rng):
    d = 0.35
    bus = _scene(d)
    mass = rng.uniform(0.0, 1.0)
    scale = 1.32 - 0.61 * mass
    first = rng.uniform(0.025, 0.047)
    pan = rng.uniform(-0.32, 0.32)
    gaps = np.cumsum(rng.uniform(0.007, 0.029, int(rng.integers(2, 5))))
    gaps -= gaps[0]

    for i, gap in enumerate(gaps):
        gain = rng.uniform(0.73, 1.12) * np.exp(-gap / 0.103)
        p = pan + (-1.0 if i % 2 else 1.0) * rng.uniform(0.11, 0.28)
        _impact(bus, rng, first + gap, "wood", gain, p,
                scale=scale * rng.uniform(0.95, 1.08),
                hardness=0.92, damping=0.77, duration=0.245)
        _impact(bus, rng, first + gap + 0.002, "tile", gain * 0.51, p,
                scale=rng.uniform(0.94, 1.19),
                hardness=0.84, damping=0.68, duration=0.18)

    _add(bus, first, _burst(rng, 0.27, 31, 320, 0.005, 0.063, "brown"),
         0.33 + 0.80 * mass, pan * 0.54)
    _add(bus, first + gaps[-1], _creak(rng, 0.15, 220, 4100, 105),
         0.16, -pan)
    return _finish(rng, bus, 1.6, 0.23, 0.055, 0.0018, 1.30)


def whoosh(rng, d, peak):
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    peak = float(np.clip(peak, 0.0, 1.0))
    center = peak * d
    width = d * rng.uniform(0.125, 0.205)
    proximity = _bell(t, center, width * 0.87, width * 1.18)
    air_shape = _bell(t, center, width * 1.38, width * 1.65)
    direction = rng.choice((-1.0, 1.0))
    pan = 0.76 * direction * np.tanh((t - center) / max(width, _EPS))

    body = _colored(rng, n, "brown", 32, 640)
    body *= _vary(rng, n, 0.46, 2.6)
    _add(bus, 0, body, 0.78 * air_shape, pan * 0.72)

    for side in (-0.33, 0.33):
        turbulent = _colored(rng, n, "pink", 145, 4900)
        bright = _noise(rng, n, 1900, 11300)
        cloth = _grains(rng, n, 110, 0.026, 330, 8400,
                        density=0.08 + proximity, groups=5)

        x = 0.47 * turbulent * air_shape
        x += 0.19 * bright * proximity ** 1.6
        x += 0.23 * cloth * proximity
        x *= _vary(rng, n, 0.45, 3.4)
        _add(bus, 0, x, 1.0, np.clip(pan + side, -0.93, 0.93))

    return _finish(rng, bus, 0.85, 0.069, min(0.14, d * 0.22),
                   0.0017, 1.29)


def gate_metal(rng, d):
    n = _n(d)
    t = _time(n)
    bus = _scene(d)
    center = d * rng.uniform(0.43, 0.59)
    passage = _bell(t, center, d * 0.21, d * 0.25)
    pan = 0.55 * np.tanh((t - center) / max(d * 0.24, _EPS))

    pressure = _colored(rng, n, "brown", 29, 490)
    _add(bus, 0, pressure, (0.19 + 0.77 * passage) * _vary(rng, n), pan)

    for side in (-0.68, 0.66):
        air = _colored(rng, n, "pink", 94, 5300)
        _add(bus, 0, air, (0.13 + 0.25 * passage) * _vary(rng, n), side)

        pavement = _grains(rng, n, 76, 0.018, 240, 4900,
                            groups=4, roughness=0.62)
        _add(bus, 0, pavement, 0.072 * (0.4 + passage), side)

        excitation = _colored(rng, n, "pink", 47, 2400)
        excitation *= passage * _vary(rng, n, 0.74, 2.1)
        frame = np.zeros(n)
        for f, tau, gain in (
            (73, 0.081, 0.82), (137, 0.056, 0.65),
            (224, 0.046, 0.51), (387, 0.032, 0.39),
            (693, 0.023, 0.24), (1150, 0.017, 0.16),
        ):
            frame += gain * _resonate(
                excitation, f * rng.uniform(0.93, 1.08), tau
            )
        _add(bus, 0, _unit(frame), 0.086, side)

    for start in _poisson(rng, d, 0.67):
        _impact(bus, rng, start, "steel", rng.uniform(0.033, 0.087),
                rng.choice((-0.65, 0.65)), scale=rng.uniform(0.63, 1.16),
                hardness=0.51, damping=0.75)

    return _finish(rng, bus, 3.2, 0.29, 0.13, 0.0022, 1.22)


# ---------------------------------------------------------------------------
# Distant living ambience
# ---------------------------------------------------------------------------

def _bird_syllable(rng, duration, frequency, species):
    n = _n(duration)
    t = _time(n)
    u = t / max(duration, _EPS)

    # Frequency trajectories follow independently perturbed gesture points.
    # Breath, onset instability and asymmetric envelopes soften the phrases.
    if species == 0:
        anchors = np.array([0.0, 0.14, 0.38, 0.66, 0.85, 1.0])
        contour = np.array([0.84, 1.02, 1.14, 1.08, 0.91, 0.87])
        attack, release = 0.10, 0.28
        vibrato = rng.uniform(0.009, 0.020)
    elif species == 1:
        anchors = np.array([0.0, 0.19, 0.43, 0.58, 0.78, 1.0])
        contour = np.array([1.06, 1.13, 0.99, 1.04, 0.88, 0.82])
        attack, release = 0.055, 0.22
        vibrato = rng.uniform(0.021, 0.045)
    elif species == 2:
        anchors = np.array([0.0, 0.23, 0.48, 0.74, 1.0])
        contour = np.array([0.93, 0.98, 1.04, 1.01, 0.94])
        attack, release = 0.16, 0.34
        vibrato = rng.uniform(0.005, 0.014)
    else:
        anchors = np.array([0.0, 0.17, 0.39, 0.61, 0.82, 1.0])
        contour = np.array([0.87, 1.04, 0.96, 1.09, 1.01, 0.90])
        attack, release = 0.08, 0.25
        vibrato = rng.uniform(0.012, 0.032)

    contour *= rng.lognormal(0.0, 0.024, len(contour))
    f = frequency * np.interp(u, anchors, contour)
    rate = rng.uniform(17, 34) * (1.0 + 0.13 * _mod(rng, n, 8.0))
    trill_phase = _TAU * np.cumsum(rate) / R + rng.uniform(0, _TAU)
    f *= 1.0 + vibrato * np.sin(trill_phase) * _smooth(u * 4.0)
    f *= 1.0 + 0.007 * _mod(rng, n, 23.0, 4)

    phase = _TAU * np.cumsum(f) / R + rng.uniform(0.0, _TAU)
    breath = _noise(rng, n, frequency * 0.51,
                    min(14500.0, frequency * 2.4))
    voice = 0.76 * np.sin(phase)
    voice += rng.uniform(0.11, 0.29) * np.sin(
        2.0 * phase + rng.uniform(0.0, _TAU)
    )
    if frequency < 3800:
        voice += rng.uniform(0.035, 0.11) * np.sin(
            3.0 * phase + rng.uniform(0.0, _TAU)
        )

    envelope = _smooth(u / attack) * _smooth((1.0 - u) / release)
    envelope *= 0.86 + 0.14 * _mod(rng, n, 9.0)
    if species in (1, 3):
        envelope *= 0.79 + 0.21 * np.sin(trill_phase + 0.4)

    voice += (0.085 + 0.12 * (1.0 - envelope)) * breath
    return voice * envelope * _window(n, 0.0015, 0.006)


def _bird_phrase(rng, bus, start, species, pan, gain):
    settings = (
        (2100, 3370, 2, 5, 0.088, 0.195, 0.045, 0.125),
        (3250, 5100, 3, 8, 0.037, 0.092, 0.021, 0.071),
        (790, 1510, 2, 4, 0.163, 0.338, 0.094, 0.223),
        (1680, 2840, 3, 7, 0.053, 0.143, 0.028, 0.098),
    )
    low, high, n0, n1, d0, d1, gap0, gap1 = settings[species]
    base = rng.uniform(low, high)
    count = int(rng.integers(n0, n1 + 1))
    distance = rng.uniform(13.0, 54.0)
    cutoff = 13500.0 / (1.0 + 0.048 * distance)
    gesture = rng.normal(0.0, 0.045)
    offset = start

    for k in range(count):
        if offset >= len(bus) / R:
            break
        dur = rng.uniform(d0, d1)
        drift = gesture * (k / max(1, count - 1) - 0.5)
        frequency = base * (1.0 + drift) * rng.lognormal(0.0, 0.045)
        syllable = _bird_syllable(rng, dur, frequency, species)
        syllable = _filter(syllable, 240, cutoff * rng.uniform(0.91, 1.08))
        level = gain * rng.uniform(0.65, 1.12) * (1.0 - 0.18 * k / count)
        _add(bus, offset, syllable, level, pan + rng.uniform(-0.044, 0.044))
        _add(bus, offset + rng.uniform(0.042, 0.093),
             _filter(syllable, 450, cutoff * 0.71),
             0.13 * level, pan * 0.47 + rng.uniform(-0.22, 0.22))
        offset += dur + rng.uniform(gap0, gap1)


def _insects(rng, n):
    t = _time(n)
    x = np.zeros(n)
    for low, high in ((3240, 4280), (5050, 6740), (7200, 9180)):
        band = _noise(rng, n, low * rng.uniform(0.94, 1.06),
                      high * rng.uniform(0.94, 1.06), 3)
        rate = rng.uniform(22, 47) * (1.0 + 0.17 * _mod(rng, n, 1.5))
        phase = _TAU * np.cumsum(rate) / R + rng.uniform(0, _TAU)
        texture = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(phase)) ** 2
        texture *= _vary(rng, n, 0.82, rng.uniform(0.27, 0.75))
        x += band * texture
    return x / np.sqrt(3.0)


def birds(rng, d):
    n = _n(d)
    bus = _scene(d)

    for pan in (-0.76, 0.73):
        leaves = _leaves(rng, n, 96)
        air = _colored(rng, n, "brown", 68, 1450)
        insects = _insects(rng, n)
        _add(bus, 0, leaves, 0.035 * _vary(rng, n, 0.69, 0.34), pan)
        _add(bus, 0, air, 0.029 * _vary(rng, n, 0.47, 0.28), pan * 0.65)
        _add(bus, 0, insects, 0.029, pan)

    # Individual birds retain a location and phrase family across responses.
    positions = rng.uniform(-0.84, 0.84, 4)
    positions[0] = rng.uniform(-0.79, -0.22)
    positions[1] = rng.uniform(0.22, 0.79)
    first = rng.uniform(0.035, 0.19) * min(1.0, d)
    species = int(rng.integers(0, 4))
    _bird_phrase(rng, bus, first, species, positions[species],
                 rng.uniform(0.34, 0.55))

    for species, rate in enumerate((0.20, 0.17, 0.105, 0.135)):
        starts = _poisson(rng, d, rate)
        previous = -2.0
        for start in starts:
            if start < 0.22 or start - previous < 0.65:
                continue
            gain = rng.uniform(0.18, 0.46)
            _bird_phrase(rng, bus, start, species, positions[species], gain)
            previous = start

    return _finish(rng, bus, 5.5, 0.21, 0.15, 0.0017, 1.14)


def _murmur(rng, duration):
    n = _n(duration)
    t = _time(n)
    x = np.zeros(n)
    base = rng.uniform(105, 208)
    glottal_rate = base * (1.0 + 0.10 * _mod(rng, n, 2.7))
    phase = np.cumsum(glottal_rate) / R
    index = np.flatnonzero(np.diff(np.floor(phase)) > 0)
    index = np.clip(
        index + rng.integers(-13, 14, len(index)), 0, n - 1
    )

    pulse = np.zeros(n)
    np.add.at(pulse, index, rng.lognormal(-0.08, 0.22, len(index)))
    pulse = _unit(_filter(pulse, 75, 1350))
    source = 0.36 * pulse + 0.86 * _colored(rng, n, "pink", 85, 3300)

    # Random overlapping vowel-like cavities, without phoneme sequences.
    syllables = _poisson(rng, duration, 5.3)
    if len(syllables) == 0:
        syllables = np.array([duration * 0.34])

    formants = (
        (330, 1070, 2280),
        (510, 1510, 2470),
        (670, 1180, 2640),
        (405, 1920, 2850),
    )

    labels = rng.integers(0, len(formants), len(syllables))
    for k, fs in enumerate(formants):
        train = np.zeros(n)
        ii = (syllables[labels == k] * R).astype(int)
        if len(ii) == 0:
            continue
        np.add.at(train, ii, rng.uniform(0.45, 1.0, len(ii)))
        length = _n(rng.uniform(0.13, 0.24))
        envelope = _env(length, 0.025, 0.073)
        envelope *= _window(length, 0.005, 0.035)
        envelope = fftconvolve(train, envelope, mode="full")[:n]

        voice = np.zeros(n)
        for f, weight, tau in zip(fs, (1.0, 0.57, 0.23),
                                  (0.0031, 0.0021, 0.0016)):
            voice += weight * _resonate(
                source, f * rng.uniform(0.92, 1.08), tau
            )
        x += _unit(voice) * envelope

    x *= _vary(rng, n, 0.65, 1.7)
    x *= _window(n, min(0.08, duration * 0.16),
                 min(0.14, duration * 0.22))
    return _filter(x, 145, rng.uniform(1400, 2200))


def _distant_motor(rng, n):
    t = _time(n)
    d = n / R
    center = rng.uniform(0.30, 0.72) * d
    width = rng.uniform(0.19, 0.35) * d
    approach = _bell(t, center, width, width * 1.24)

    rate = rng.uniform(28, 42) + rng.uniform(6, 13) * approach
    rate *= 1.0 + 0.052 * _mod(rng, n, 0.87)
    phase = np.cumsum(rate) / R
    index = np.flatnonzero(np.diff(np.floor(phase)) > 0)
    index = np.clip(
        index + rng.normal(0.0, 0.00071 * R, len(index)).astype(int),
        0, n - 1,
    )

    train = np.zeros(n)
    np.add.at(train, index, rng.lognormal(-0.07, 0.17, len(index)))
    kernel = _burst(rng, 0.057, 56, 1720, 0.0006, 0.007, "brown")
    kernel += 0.31 * _resonate(kernel, rng.uniform(125, 178), 0.011)
    kernel += 0.22 * _resonate(kernel, rng.uniform(275, 390), 0.006)
    exhaust = fftconvolve(train, kernel, mode="full")[:n]
    exhaust = _unit(_filter(exhaust, 54, 1090))
    road = _colored(rng, n, "brown", 44, 740)
    motor = (0.72 * exhaust + 0.37 * road) * approach
    motor *= _vary(rng, n, 0.26, 0.87)
    position = rng.choice((-1.0, 1.0)) * 0.52 * np.tanh(
        (t - center) / max(width, _EPS)
    )
    return motor, position


def village(rng, d):
    n = _n(d)
    bus = _scene(d)

    for pan in (-0.77, 0.72):
        wind = _colored(rng, n, "brown", 39, 880)
        foliage = _leaves(rng, n, 78)
        distant = _colored(rng, n, "pink", 92, 2800)
        _add(bus, 0, wind, 0.16 * _vary(rng, n, 0.43, 0.28), pan)
        _add(bus, 0, foliage, 0.11 * _vary(rng, n, 0.75, 0.42), pan)
        _add(bus, 0, distant, 0.052 * _vary(rng, n, 0.34, 0.22), pan)
        _add(bus, 0, _insects(rng, n), 0.023, pan)

    # Several distant talkers overlap, with independent pauses and positions.
    for k in range(3):
        pan = rng.uniform(-0.67, 0.67)
        start = rng.uniform(-0.32, 0.43) * min(d, 1.0)
        while start < d:
            duration = rng.uniform(0.47, 1.63)
            voice = _murmur(rng, duration)
            gain = rng.uniform(0.048, 0.107)
            _add(bus, start, voice, gain, pan)
            _add(bus, start + rng.uniform(0.062, 0.112),
                 _filter(voice, 180, 1150), gain * 0.19, -pan * 0.48)
            start += duration + rng.uniform(0.19, 1.74)

    motor, position = _distant_motor(rng, n)
    _add(bus, 0, motor, rng.uniform(0.086, 0.147), position)

    for start in _poisson(rng, d, 0.105):
        _bird_phrase(rng, bus, start, int(rng.integers(0, 4)),
                     rng.uniform(-0.82, 0.82), rng.uniform(0.041, 0.103))

    return _finish(rng, bus, 9.0, 0.23, 0.18, 0.0028, 1.17)


# ---------------------------------------------------------------------------
# Render and validate all public generators without writing audio files.
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    rng = np.random.default_rng(1)
    duration = 3.0
    n = _n(duration)
    t = _time(n)

    speed = np.clip(
        0.14 + 0.77 * _smooth(t / 1.83)
        + 0.06 * _mod(rng, n, 0.63),
        0.0, 1.0,
    )
    load = np.clip(
        0.20 + 0.64 * _bell(t, 1.73, 0.73, 0.88)
        + 0.095 * _mod(rng, n, 0.93),
        0.0, 1.0,
    )

    tests = [
        ("wind_freefall", wind_freefall, (duration, speed), duration),
        ("canopy_open", canopy_open, (), 1.20),
        ("canopy_flutter", canopy_flutter, (duration,), duration),
        ("landing_grass", landing_grass, (), 1.13),
        ("diesel", diesel, (duration, load), duration),
        ("tracks", tracks, (duration, speed), duration),
        ("tree_fall", tree_fall, (), 2.40),
        ("earth_push", earth_push, (duration,), duration),
        ("excavator_dig", excavator_dig, (), 1.40),
        ("stone_drop", stone_drop, (0.75,), 0.83 + 0.34 * 0.75),
        ("slab_thud:granite", slab_thud, ("granite",), 0.96),
        ("slab_thud:brick", slab_thud, ("brick",), 0.69),
        ("slab_thud:frame", slab_thud, ("frame",), 0.94),
        ("slab_thud:board", slab_thud, ("board",), 0.73),
        ("slab_thud:steel", slab_thud, ("steel",), 1.12),
        ("slab_thud:roof", slab_thud, ("roof",), 1.23),
        ("paver_click", paver_click, (), 0.25),
        ("paver_run", paver_run, (duration, 3.2), duration),
        ("seed_scatter", seed_scatter, (), 0.70),
        ("grass_grow", grass_grow, (duration,), duration),
        ("plant_pop", plant_pop, (), 0.50),
        ("step:paving", step, ("paving",), None),
        ("step:grass", step, ("grass",), None),
        ("step:tile", step, ("tile",), None),
        ("furniture", furniture, (), 0.35),
        ("whoosh", whoosh, (1.15, 0.43), 1.15),
        ("gate_metal", gate_metal, (duration,), duration),
        ("birds", birds, (duration,), duration),
        ("village", village, (duration,), duration),
    ]

    print(
        f"{'Generator':<23} {'RMS':>9} {'Peak':>9} "
        f"{'Centroid Hz':>13} {'Duration s':>12}"
    )
    print("-" * 70)

    for name, function, args, expected_duration in tests:
        audio = function(rng, *args)

        assert isinstance(audio, np.ndarray), name
        assert audio.dtype == np.float64, (name, audio.dtype)
        assert audio.ndim == 2 and audio.shape[1] == 2, (name, audio.shape)
        assert len(audio) > 0, name

        if expected_duration is not None:
            assert audio.shape == (_n(expected_duration), 2), (
                name, audio.shape, _n(expected_duration)
            )
        else:
            assert _n(0.39) <= len(audio) <= _n(0.49), (name, audio.shape)

        assert np.all(np.isfinite(audio)), name

        peak_value = float(np.max(np.abs(audio)))
        assert 0.2 <= peak_value <= 1.0, (name, peak_value)

        rms_value = float(np.sqrt(np.mean(audio * audio)))
        spectrum = np.abs(
            np.fft.rfft(audio * np.hanning(len(audio))[:, None], axis=0)
        )
        magnitude = np.mean(spectrum, axis=1)
        frequencies = np.fft.rfftfreq(len(audio), 1.0 / R)
        centroid = float(
            np.dot(frequencies, magnitude) / (np.sum(magnitude) + _EPS)
        )

        print(
            f"{name:<23} {rms_value:9.5f} {peak_value:9.5f} "
            f"{centroid:13.1f} {len(audio) / R:12.4f}"
        )

    print("-" * 70)
    print(f"All {len(tests)} renders passed.")