"""v4.1 sounds: the crystal set (stage 2), stage results, continue countdown and boss rush. Same toolkit as synth.py."""
import numpy as np
from synth import (SR, rng, sweep, osc, noise, env, lp, hp, bp, sweep_lp, mix, finish)
from synth2 import N, at, partials

def glass(d, base, k=1.0, seed=0):
    """inharmonic glass partials"""
    r = np.random.default_rng(seed); fs = base * np.array([1, 1.52, 2.31, 3.18, 4.07]) * r.uniform(.98, 1.02, 5)
    return partials(N(d), fs, d * np.array([1, .8, .6, .42, .3]), k * np.array([1, .6, .5, .35, .25]))
def crystal_chip():     # a shot biting into a crystal block
    d = .13; return finish(mix(glass(d, 2100, .7, 1), hp(noise(N(.03)), 3500) * env(N(.03), .0003, .025, 4) * .7), top=9000)
def crystal_shatter():  # a block bursting: crack, body thump, then a falling scatter of splinters
    d = .75; r = np.random.default_rng(5); parts = [at(hp(noise(N(.09)), 1800) * env(N(.09), .0003, .08, 4), 0, d),
        at(osc('sine', sweep(240, 70, .12)) * env(N(.12), .0005, .11, 3) * .9, 0, d)]
    t = .02
    for i in range(15):
        parts.append(at(glass(.16, r.uniform(1500, 4200), .42 * (1 - i / 18), i), t, d)); t += r.uniform(.015, .06)
    return finish(mix(*parts), drive=1.6, top=9000)
def mirror_ping():      # a beam locking on to a mirror: a clean rising ting
    d = .4; return finish(mix(glass(d, 1560, .8, 9), at(glass(.3, 2340, .5, 10), .05, d)), top=9000)
def prism_charge():     # the Kaleidoscope gathering light: rising shimmer
    d = 1.05; n = N(d); u = np.linspace(0, 1, n)
    x = sum(osc('sine', sweep(f, f * 2.02, d)) * a for f, a in ((330, .5), (495, .4), (742, .3), (1114, .2)))
    return finish(mix(x * u ** 1.4 * (.75 + .25 * np.sin(2 * np.pi * (8 + 22 * u) * np.arange(n) / SR)), hp(noise(n), 4000) * u ** 3 * .25), drive=1.3)
def prism_fire():       # the light released through the mirrors
    d = .8; n = N(d); b = (osc('saw', np.full(n, 196.)) + osc('saw', np.full(n, 294.7)) + osc('square', np.full(n, 588.), .3) * .5) * env(n, .004, .75, 2)
    return finish(mix(lp(b, 4200) * .55, sweep_lp(noise(n), 7500, 700) * env(n, .001, .5, 3) * .6, osc('sine', sweep(120, 40, d)) * env(n, .001, .4, 3)), drive=2.0)
def kal_break():        # the whole thing coming apart
    d = 1.5; r = np.random.default_rng(3); parts = [at(hp(noise(N(.3)), 900) * env(N(.3), .0005, .28, 3), 0, d), at(osc('sine', sweep(150, 34, .6)) * env(N(.6), .001, .55, 3) * 1.4, 0, d)]
    for i in range(34): parts.append(at(glass(.3, r.uniform(700, 3600), .4 * (1 - i / 40), 40 + i), .03 + i * .032 + r.uniform(0, .02), d))
    return finish(mix(*parts), drive=2.0, top=9000)
def tally_tick():       # results counting up
    d = .035; return finish(lp(osc('square', np.full(N(d), 1320.), .3), 5000) * env(N(d), .0005, .03, 3))
def notes(fs, step, last, duty=.35):
    d = step * (len(fs) - 1) + last; parts = []
    for i, f in enumerate(fs):
        L = last if i == len(fs) - 1 else step * 1.6; n = N(min(L, d - i * step))
        parts.append(at((osc('square', np.full(n, float(f)), duty) + osc('square', np.full(n, f * 1.005), .5) * .6) * env(n, .001, L * .95, 2.4), i * step, d))
    return lp(mix(*parts), 6000)
def tally_line():       # a results line landing
    return finish(notes([784, 1175], .05, .12))
def rank_stamp():       # the rank slamming down
    d = .5; n = N(d); return finish(mix(osc('sine', sweep(180, 42, .3)) * env(N(.3), .0004, .28, 3) * 1.3, lp(noise(N(.12)), 2600) * env(N(.12), .0003, .1, 4), at(glass(.4, 880, .35, 77), .02, d)), drive=2.2)
def rank_top():         # S rank fanfare
    return finish(notes([523, 659, 784, 1047, 1319, 1568, 2093], .07, .5))
def continue_tick():    # the countdown
    d = .22; n = N(d); return finish(mix(osc('square', np.full(n, 330.), .5) * env(n, .001, .2, 3), osc('sine', np.full(n, 82.)) * env(n, .001, .2, 3)))
def continue_go():      # credit accepted
    return finish(mix(notes([392, 523, 659, 1047], .065, .35), at(hp(noise(N(.25)), 1500) * env(N(.25), .02, .22, 2) * .25, .1, .54)))
def rush_next():        # boss rush: next target
    return finish(notes([330, 330, 494, 659], .08, .3, .25), drive=1.8)
def train_horn():       # the Iron Express: a five-note air horn with its echo
    d = 1.7; n = N(d); x = sum(osc('saw', np.full(n, f) * (1 + .004 * np.sin(2 * np.pi * 5 * np.arange(n) / SR))) for f in (185., 220., 277.2, 311.1, 370.))
    return finish(lp(x, 2600) * env(n, .05, .5, 2.2, hold=.95) + lp(noise(n), 1800) * env(n, .03, .5, 2, hold=.9) * .3, drive=2.0)
def train_gun():        # heavy wagon gun
    d = .28; n = N(d); return finish(mix(osc('sine', sweep(210, 55, .2)) * env(N(.2), .0004, .18, 3) * 1.3, sweep_lp(noise(n), 6000, 500) * env(n, .0004, .16, 4)), drive=2.4)
def train_tank():       # a fuel tank going up: crack, huge low boom, rolling fire
    d = 2.0; n = N(d); return finish(mix(hp(noise(N(.1)), 1200) * env(N(.1), .0003, .09, 4), osc('sine', sweep(110, 26, 1.1)) * env(N(1.1), .001, 1.0, 2.6) * 1.8, sweep_lp(noise(n), 5200, 160) * env(n, .004, 1.7, 2.6) * 1.1), drive=2.6)
SOUNDS3 = {'crystal-chip': crystal_chip, 'crystal-shatter': crystal_shatter, 'mirror-ping': mirror_ping, 'prism-charge': prism_charge, 'prism-fire': prism_fire,
  'kal-break': kal_break, 'tally-tick': tally_tick, 'tally-line': tally_line, 'rank-stamp': rank_stamp, 'rank-top': rank_top, 'continue-tick': continue_tick,
  'continue-go': continue_go, 'rush-next': rush_next, 'train-horn': train_horn, 'train-gun': train_gun, 'train-tank': train_tank}
if __name__ == '__main__':
    import json, subprocess, base64
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    res = {}
    for k, f in SOUNDS3.items():
        x = f(); assert np.isfinite(x).all() and abs(x).max() <= 1.0001, k
        wavfile.write(k + '.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        res[k] = 'data:audio/wav;base64,' + base64.b64encode(open(k + '.wav', 'rb').read()).decode()
        print('%-16s %.2fs rms %.1f dB peak %.2f' % (k, len(x) / SR, 20 * np.log10(np.sqrt((x ** 2).mean())), abs(x).max()))
    json.dump(res, open('sounds3.json', 'w')); print(sum(map(len, res.values())))
