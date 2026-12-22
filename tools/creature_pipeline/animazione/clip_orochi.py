"""Clip dell'Orochi: otto colli che pensano ognuno per conto suo, otto code, un corpo che pesa come una collina.

Tutto è in ritardo lungo la catena (`lag`): prima si muove la radice, poi la punta. Le teste non sono mai in fase: ogni
collo ha il suo periodo, sempre un divisore della durata della clip, così i cicli si chiudono.
Attacchi (design/bestiary/schede-dettaglio/eight-vales.md): morso a ghigliottina, spazzata di code, soffio di nebbia.
"""

import math

import numpy as np
from motore import Curve, smooth
from motore_colli import Neck

TAU = 2 * math.pi
FRONT, HIGH, REAR = (1, 2, 3), (4, 5), (6, 7, 8)
# sfasamento di ogni testa, scelto a mano: vicine mai in fase
PHASE = {1: 0.00, 2: 0.41, 3: 0.77, 4: 0.19, 5: 0.58, 6: 0.90, 7: 0.33, 8: 0.68}


class Clip:
    def __init__(self, name, length, pose, loop=False, speed=0.0, contact=None):
        self.name, self.length, self.pose, self.loop, self.speed, self.contact = name, length, pose, loop, speed, contact

    def frames(self, fps):
        return int(round(self.length * fps))


def sin(t, period, phase=0.0):
    return math.sin(TAU * (t / period + phase))


def bump(t, a, b, c, d):
    """Sale fra a e b, tiene, scende fra c e d."""
    return smooth(t, a, b) * (1 - smooth(t, c, d))


def wave(t, period, phase, side, up, turns=0.75):
    """Onda che viaggia dalla radice alla testa; ferma alla radice, piena a due terzi, quasi spenta alla testa."""

    def shape(s):
        env = s**1.5 * (1 - 0.75 * s**3)
        a = TAU * (t / period + phase - turns * s)
        return np.stack([env * side[0] * np.sin(a), env * side[1] * np.sin(a), env * up * np.sin(a + 1.3)], 1)

    return shape


def flick(t, start):
    """Lingua che esce, vibra due volte e rientra: (uscita in metri, (su, lato), bocca)."""
    out = bump(t, start, start + 0.16, start + 0.55, start + 0.78)
    buzz = out * math.sin(TAU * 4.2 * (t - start))
    return (
        1.7 * out,
        (16 * buzz, 5 * out * math.sin(TAU * 1.3 * (t - start))),
        9 * bump(t, start - 0.16, start + 0.06, start + 0.66, start + 0.95),
    )


class Orochi:
    def __init__(self, sk):
        self.sk = sk
        self.side = {n: r["left"] for n, r in sk.rest.items()}
        self.along = {}
        for n, idx in sk.tails.items():
            ln = np.linalg.norm(sk.T[idx] - sk.H[idx], axis=1)
            self.along[n] = (np.cumsum(ln) - ln / 2) / ln.sum()

    # -------------------------------------------------------- strati di base
    def tails(self, t, period, amp, turns=1.1, only=None):
        """Code che ondeggiano a terra: l'angolo cresce verso la punta."""
        out = {}
        for n, s in self.along.items():
            a = TAU * (t / period + n * 0.37 - turns * s)
            out[n] = (amp * (0.15 + 0.85 * s) * np.sin(a), np.zeros(len(s)))
        return out

    def life(self, n, t, length, calm=1.0, beats=None):
        """Movimento di fondo di una testa: respiro, sguardo che si sposta, onda lenta nel collo."""
        slow, mid = length, length / (2 if n % 2 else 3)
        p = PHASE[n]
        return Neck(
            move=(0.030 * calm * sin(t, mid, p + 0.2), 0.045 * calm * sin(t, slow, p), 0.028 * calm * sin(t, mid, p)),
            pitch=4.0 * calm * sin(t, mid, p - 0.16),
            yaw=9.0 * calm * sin(t, slow, p - 0.10) + 2.5 * calm * sin(t, mid, p + 0.4),
            roll=3.0 * calm * sin(t, slow, p - 0.22),
            wave=wave(t, mid, p, self.side[n][:2] * 0.035 * calm, 0.012 * calm),
            jaw=1.5 * (1 + sin(t, mid, p + 0.5)) * 0.5,
        )

    @staticmethod
    def add(k, move=(0, 0, 0), pitch=0.0, yaw=0.0, roll=0.0, jaw=0.0, keep=1.0):
        """Somma un gesto alla posa di fondo; `keep` spegne il fondo mentre il gesto comanda."""
        return Neck(
            tuple(keep * a + b for a, b in zip(k.move, move)),
            keep * k.pitch + pitch,
            keep * k.yaw + yaw,
            keep * k.roll + roll,
            keep * k.jaw + jaw,
            k.wave,
            k.tongue,
            k.lick,
        )

    def tremble(self, t, w, rate=7.0):
        """Il dorso vibra: gli alberi tremano prima dei colpi grossi."""
        return w * (0.13 * math.sin(TAU * rate * t) + 0.06 * math.sin(TAU * rate * 1.63 * t + 1))

    # -------------------------------------------------------- cicli
    def idle(self, length=12.0):
        when = {1: 1.2, 2: 7.6, 3: 4.4, 4: 9.9, 5: 2.9, 6: 6.1, 7: 10.6, 8: 5.2}

        def pose(t):
            necks = {}
            for n in PHASE:
                k = self.life(n, t, length)
                k.tongue, k.lick, jaw = flick(t, when[n])
                k.jaw += jaw
                necks[n] = k
            breath = sin(t, length / 2)
            return {
                "body": {"spine_01": (0.35 * breath, 0, 0.25 * sin(t, length)), "chest": (-0.8 * breath, 0.4 * sin(t, length, 0.2), 0)},
                "neck": necks,
                "tail": self.tails(t, length / 2, 5.0),
            }

        return Clip("Idle", length, pose, loop=True)

    def crawl(self, name, length, speed, lean, sway, tail, calm, turns):
        """Striscia: il corpo serpeggia, le code spingono con un'onda che va indietro, le teste restano puntate avanti."""

        def pose(t):
            necks = {}
            for n in PHASE:
                front = n not in REAR
                k = self.life(n, t, length, calm)
                late = -0.12 - 0.02 * n
                necks[n] = self.add(
                    k,
                    move=(
                        lean * (1 if front else 0.3),
                        0.035 * sway / 3 * sin(t, length, late),
                        -lean * 0.45 + 0.02 * sin(t, length / 2, late),
                    ),
                    pitch=lean * 26 * (1 if front else 0.4) + 1.5 * sin(t, length / 2, late),
                    yaw=-sway * 0.8 * sin(t, length, late),
                )
            return {
                "hips": (0, 0, 0),
                "body": {
                    "hips": (0, sway * 0.55 * sin(t, length), 0.5 * sway * 0.3 * sin(t, length, -0.1)),
                    "spine_01": (0.6 * sin(t, length / 2, 0.1), -sway * 0.8 * sin(t, length, -0.12), 0),
                    "chest": (-1.0 * sin(t, length / 2, 0), sway * 0.55 * sin(t, length, -0.24), -0.25 * sway * sin(t, length, -0.2)),
                },
                "neck": necks,
                "tail": self.tails(t, length, tail, turns),
                "ground": speed,
            }

        return Clip(name, length, pose, loop=True, speed=speed)

    # -------------------------------------------------------- morso
    def bite(self, name, heads, length=3.6, windup=1.15, strike=0.42, gap=0.0):
        """Morso a ghigliottina. La testa si ritrae e si alza, le fauci si spalancano, il collo scatta teso e la bocca si chiude.

        `heads`: {collo: (affondo avanti, di lato, in basso)} in frazioni di collo. Le altre teste si scansano e guardano.
        """
        t1 = windup + strike
        order = {n: i * gap for i, n in enumerate(heads)}
        draw = {
            "back": Curve([(0, 0), (windup * 0.72, -0.19), (windup, -0.21), (t1, 0), (length, 0)]),
            "rise": Curve([(0, 0), (windup * 0.72, 0.10), (windup + 0.06, 0.115), (t1 + 0.04, 0), (length, 0)]),
            "out": Curve([(windup - 0.04, 0), (t1 - 0.05, 1.0), (t1 + 0.10, 1.03), (t1 + 0.38, 0.97), (length - 0.25, 0), (length, 0)]),
            "down": Curve([(windup + 0.02, 0), (t1, 1.0), (t1 + 0.10, 1.02), (t1 + 0.38, 0.88), (length - 0.7, 0), (length, 0)]),
            "pitch": Curve(
                [
                    (0, 0),
                    (windup * 0.5, -6),
                    (windup, -14),
                    (t1 - 0.02, 44),
                    (t1 + 0.08, 52),
                    (t1 + 0.45, 40),
                    (length - 0.35, -2),
                    (length, 0),
                ]
            ),
            "jaw": Curve(
                [
                    (0, 0),
                    (windup * 0.45, 6),
                    (windup * 0.9, 46),
                    (windup + strike * 0.55, 50),
                    (t1 + 0.03, 4),
                    (t1 + 0.11, 0),
                    (t1 + 0.22, 5),
                    (t1 + 0.32, 0),
                    (length, 0),
                ]
            ),
            "roll": Curve(
                [(0, 0), (windup, 7), (t1 + 0.06, -5), (t1 + 0.24, 9), (t1 + 0.42, -6), (t1 + 0.62, 2), (length - 0.2, 0), (length, 0)]
            ),
        }
        first, last = windup, t1 + gap * (len(heads) - 1)

        def pose(t):
            env = bump(t, 0, 0.4, length - 0.5, length)
            necks = {}
            for n in PHASE:
                k = self.life(n, t, length, 0.8)
                if n in heads:
                    q = t - order[n]
                    reach, across, down = heads[n]
                    hit = smooth(q, windup, t1) * (1 - smooth(q, t1 + 0.4, length - 0.2))
                    necks[n] = self.add(
                        k,
                        move=(
                            draw["back"](q) + reach * draw["out"](q),
                            across * hit - 0.10 * bump(q, 0.1, windup * 0.8, windup, t1),
                            draw["rise"](q) - down * draw["down"](q),
                        ),
                        pitch=draw["pitch"](q) * (0.8 if n == 1 else 1),
                        yaw=across * 40 * hit,
                        roll=draw["roll"](q),
                        jaw=draw["jaw"](q),
                        keep=1 - 0.85 * env,
                    )
                else:  # si scansano dal lato opposto e seguono la preda con il muso
                    near = min(heads, key=lambda h: abs(h - n))
                    way = 1  # chi morde sta sul fianco destro: tutte le altre gli fanno largo verso sinistra
                    late = 0.06 * abs(n - near)
                    away = bump(t, 0.15 + late, windup + late, last + 0.3 + late, length - 0.1)
                    snap = bump(t, windup + late, t1 + 0.1 + late, last + 0.5 + late, length - 0.1)
                    necks[n] = self.add(
                        k,
                        move=(-0.05 * away + 0.06 * snap, 0.10 * way * away * (1 if n < 5 else 0.3), 0.03 * away - 0.05 * snap),
                        pitch=-5 * away + 13 * snap,
                        yaw=-5 * way * away,
                        jaw=12 * bump(t, windup + late, t1 + 0.1 + late, last + 0.2, last + 1.0 + late),
                    )
            pull = Curve([(0, 0), (first, -1.0), (t1, 1.25), (t1 + 0.35, 0.8), (length - 0.3, 0), (length, 0)])(t)
            tail = self.tails(t, length, 4.0)
            for n, (yaw, lift) in tail.items():
                s = self.along[n]
                tail[n] = (
                    yaw * (1 - 0.4 * env),
                    lift + np.array([5 * x * bump(t - 0.22 * x, windup, t1 + 0.1, t1 + 0.3, t1 + 1.0) for x in s]),
                )
            return {
                "body": {"spine_01": (0.9 * pull, 0, 0), "chest": (2.2 * pull, 0, self.tremble(t, bump(t, 0.3, 0.8, windup, t1)))},
                "neck": necks,
                "tail": tail,
            }

        return Clip(name, length, pose, contact=t1)

    # -------------------------------------------------------- spazzata di code
    def sweep(self, length=5.4, windup=1.7, strike=0.42):
        t1 = windup + strike
        lift = Curve([(0, 0), (0.5, 0.10), (windup * 0.8, 0.94), (windup, 1.0), (t1, 0), (t1 + 0.24, 0.075), (t1 + 0.52, 0), (length, 0)])
        swing = Curve([(0, 0), (windup, -1.0), (t1 + 0.05, 0.95), (t1 + 0.5, 1.12), (length - 0.35, 0), (length, 0)])

        def pose(t):
            tail, base = {}, self.tails(t, length, 4.0)
            hold = bump(t, 0.2, 0.9, t1 + 0.8, length)
            for n, s in self.along.items():
                late = 0.05 * ((n * 3) % 8) / 2  # non tutte insieme: le frustate arrivano a raffica
                up = np.array([lift(t - late - 0.20 * x) for x in s])
                turn = np.array([swing(t - late - 0.24 * x) for x in s])
                bow = (
                    58 * np.sin(np.pi * np.minimum(s * 0.92, 1)) * np.clip(s / 0.3, 0, 1) - 26 * s**2
                )  # arco: su alla radice, punta che ricade
                shiver = 1.6 * bump(t, 0.9, 1.3, windup - 0.1, windup + 0.1) * s * np.sin(TAU * (5.5 * t - 1.2 * s) + n)
                tail[n] = (base[n][0] * (1 - hold) + turn * (16 + 20 * s) * (0.75 + 0.25 * s), up * bow + shiver * up)
            necks = {}
            for n in PHASE:
                late = 0.05 * n
                up, down = (
                    bump(t, 0.3 + late, windup, windup + 0.1 + late, t1 + 0.3 + late),
                    bump(t, windup + 0.1 + late, t1 + 0.25 + late, t1 + 0.9, length - 0.2),
                )
                necks[n] = self.add(
                    self.life(n, t, length, 0.8),
                    move=(-0.05 * up + 0.07 * down, 0, 0.05 * up - 0.10 * down),
                    pitch=-9 * up + 14 * down,
                    jaw=8 * up + 26 * bump(t, windup + late, t1 + late, t1 + 0.5, t1 + 1.3),
                )
            jolt = Curve([(0, 0), (windup, -1), (t1, 1.3), (t1 + 0.3, -0.35), (t1 + 0.7, 0.12), (t1 + 1.1, 0), (length, 0)])(t)
            shake = self.tremble(t, bump(t, 0.35, 0.9, windup, t1) + 1.3 * bump(t, t1 - 0.05, t1 + 0.05, t1 + 0.1, t1 + 0.8))
            return {
                "body": {"spine_01": (-1.3 * jolt, 1.2 * jolt, shake), "chest": (-1.6 * jolt, 0, shake * 0.7)},
                "neck": necks,
                "tail": tail,
            }

        return Clip("orochi_tail_sweep", length, pose, contact=t1)

    # -------------------------------------------------------- soffio di nebbia
    def mist(self, length=5.0, windup=1.4, blow=1.9):
        """Tutte le teste davanti inspirano indietro, poi soffiano basse spazzando da un lato all'altro."""

        def pose(t):
            necks = {}
            for n in PHASE:
                late = 0.07 * ((n * 5) % 8)
                w = 1.0 if n not in REAR else 0.55
                draw = bump(t, 0.1 + late, windup - 0.15, windup + 0.05 + late * 0.5, windup + 0.45 + late * 0.5)
                out = bump(t, windup + late * 0.5, windup + 0.45 + late * 0.5, windup + blow, windup + blow + 0.9 + late * 0.5)
                fan = math.sin(math.pi * 1.5 * (smooth(t, windup, windup + blow + 0.3) - 0.33)) * out
                necks[n] = self.add(
                    self.life(n, t, length, 0.8),
                    move=(w * (-0.12 * draw + 0.15 * out), 0.07 * w * fan, w * (0.07 * draw - 0.20 * out)),
                    pitch=w * (-13 * draw + 15 * out),
                    yaw=-14 * w * fan,
                    jaw=w * (7 * draw + 34 * out + 1.2 * out * math.sin(TAU * 9 * t + n)),
                    keep=1 - 0.6 * out,
                )
            chest = Curve([(0, 0), (windup, -1), (windup + 0.5, 0.8), (windup + blow, 1), (length, 0)])(t)
            return {
                "body": {
                    "spine_01": (1.0 * chest, 0, 0),
                    "chest": (3.0 * chest, 0, self.tremble(t, 0.5 * bump(t, windup, windup + 0.3, windup + blow, windup + blow + 0.5), 9)),
                },
                "neck": necks,
                "tail": self.tails(t, length, 5.0),
            }

        return Clip("orochi_mist", length, pose, contact=windup + 0.3)

    # -------------------------------------------------------- ruggito, colpo, resa, bevuta
    def roar(self, length=5.6):
        """Ruggito in cascata: comincia la testa più alta, le altre la seguono verso i lati."""
        order = {4: 0, 5: 1, 3: 2, 6: 3, 2: 4, 7: 5, 1: 6, 8: 7}

        def pose(t):
            necks = {}
            for n in PHASE:
                a = 0.15 + 0.15 * order[n]
                dip = bump(t, a, a + 0.45, a + 0.5, a + 0.95)
                cry = bump(t, a + 0.5, a + 1.0, 3.6 + 0.06 * order[n], 4.7 + 0.06 * order[n])
                buzz = cry * smooth(t, a + 0.8, a + 1.2)
                necks[n] = self.add(
                    self.life(n, t, length, 0.8),
                    keep=1 - 0.6 * cry,
                    move=(
                        -0.05 * dip + 0.03 * cry,
                        0.03 * cry * sin(t, 1.9, PHASE[n]),
                        -0.09 * dip + 0.085 * cry + 0.002 * buzz * math.sin(TAU * 8 * t + n),
                    ),
                    pitch=12 * dip - 24 * cry + 1.0 * buzz * math.sin(TAU * 7.5 * t + n),
                    yaw=6 * cry * sin(t, 1.9, PHASE[n] - 0.1),
                    roll=3 * cry * sin(t, 1.3, PHASE[n]),
                    jaw=4 * dip + 46 * cry + 1.6 * buzz * math.sin(TAU * 10 * t + n),
                )
                k = necks[n]
                k.lick = (10 * buzz + 5 * buzz * math.sin(TAU * 6 * t + n), 6 * buzz * math.sin(TAU * 2.3 * t + n))
            chest = Curve([(0, 0), (0.6, 0.8), (1.7, -1.0), (3.8, -0.9), (length, 0)])(t)
            tail = self.tails(t, length, 5.0)
            for n, (yaw, up) in tail.items():
                s = self.along[n]
                tail[n] = (yaw, np.array([20 * x * bump(t - 0.3 * x, 0.8 + 0.08 * n, 1.9 + 0.08 * n, 3.4, 4.8) for x in s]))
            return {
                "body": {"spine_01": (1.2 * chest, 0, 0), "chest": (2.6 * chest, 0, self.tremble(t, bump(t, 0.9, 1.6, 3.6, 4.6)))},
                "neck": necks,
                "tail": tail,
            }

        return Clip("Roar", length, pose, contact=1.2)

    def hit(self, length=1.5):
        """Colpo alla testa 3: scatta di lato e torna; le vicine sussultano con un attimo di ritardo."""

        def pose(t):
            necks = {}
            for n in PHASE:
                far = abs(n - 3)
                w, late = (1.0, 0.0) if n == 3 else (0.42 / far**0.5, 0.05 + 0.03 * far)
                a = Curve([(late, 0), (late + 0.15, 1), (late + 0.42, -0.28), (late + 0.75, 0.10), (min(length, late + 1.1), 0)])(t)
                necks[n] = self.add(
                    self.life(n, t, length, 0.5),
                    move=(-0.10 * w * a, 0.10 * w * a, 0.035 * w * a),
                    pitch=-15 * w * a,
                    yaw=-20 * w * a,
                    roll=13 * w * a,
                    jaw=24 * w * bump(t, late, late + 0.13, late + 0.3, late + 0.8),
                )
            jolt = Curve([(0, 0), (0.14, 1), (0.42, -0.3), (0.8, 0), (length, 0)])(t)
            return {
                "body": {"chest": (-2.0 * jolt, 1.0 * jolt, self.tremble(t, bump(t, 0.02, 0.1, 0.15, 0.8)))},
                "neck": necks,
                "tail": self.tails(t, length, 3.0),
            }

        return Clip("Hit", length, pose, contact=0.02)

    def bowed(self, n, t, a):
        """Testa che cede: prima il collo si affloscia, poi il muso segue; un piccolo rimbalzo quando si ferma."""
        q = Curve([(a, 0), (a + 1.25, 1.0), (a + 1.6, 0.955), (a + 2.1, 1.0)])(t)
        low = {1: 0.20, 2: 0.34, 3: 0.32, 4: 0.28, 5: 0.26, 6: 0.36, 7: 0.28, 8: 0.20}[n]
        late = Curve([(a + 0.15, 0), (a + 1.5, 1.08), (a + 2.2, 1.0)])(t)
        return (
            (0.16 * q, {1: 0.24, 2: -0.12, 3: -0.02, 4: 0.16, 5: -0.02, 6: -0.22, 7: 0.10, 8: 0.0}[n] * q, -low * q),
            27 * late,
            8 * late * (1 if n % 2 else -1),
        )

    def yield_(self, length=4.6):
        order = {8: 0, 1: 1, 7: 2, 2: 3, 6: 4, 3: 5, 5: 6, 4: 7}

        def pose(t):
            necks = {}
            for n in PHASE:
                move, pitch, roll = self.bowed(n, t, 0.1 + 0.28 * order[n])
                gone = smooth(t, 0.1, 2.4)
                necks[n] = self.add(
                    self.life(n, t, length, 0.7),
                    move=move,
                    pitch=pitch,
                    roll=roll,
                    keep=1 - 0.85 * gone,
                    jaw=9 * bump(t, 0.3 + 0.28 * order[n], 0.9 + 0.28 * order[n], 1.3 + 0.28 * order[n], 2.3 + 0.28 * order[n]),
                )
            sag = Curve([(0, 0), (0.4, -0.4), (3.2, 1.05), (length, 1)])(t)
            tail = self.tails(t, length, 4.0)
            for n in tail:
                tail[n] = (tail[n][0] * (1 - smooth(t, 0.3, 3.0)), tail[n][1])
            return {"body": {"spine_01": (1.0 * sag, 0, 0), "chest": (2.4 * sag, 0, 0)}, "neck": necks, "tail": tail}

        return Clip("Yield", length, pose)

    def drink(self, length=8.0):
        """Le due teste davanti bevono dai tini, le altre fanno la guardia. È il momento dell'inganno."""
        low = {1: (0.28, 0.24, -0.66), 2: (0.44, -0.24, -0.92)}

        def pose(t):
            necks = {}
            for n in PHASE:
                k = self.life(n, t, length, 0.55 if n in low else 1.0)
                if n in low:
                    lap = sin(t, length / 8, PHASE[n])
                    gulp = max(0.0, sin(t, length / 2, PHASE[n])) ** 2
                    necks[n] = self.add(
                        k,
                        move=tuple(np.array(low[n]) + (0, 0, 0.012 * lap + 0.02 * gulp)),
                        yaw=low[n][1] * 30,
                        pitch=34 + 3 * lap - 5 * gulp,
                        jaw=9 + 6 * lap,
                    )
                    necks[n].tongue, necks[n].lick = 0.55 + 0.55 * sin(t, length / 8, PHASE[n] + 0.25), (-10 * lap, 0)
                else:
                    necks[n] = k
            return {"body": {"chest": (1.5 + 0.5 * sin(t, length / 2), 0, 0)}, "neck": necks, "tail": self.tails(t, length, 6.0)}

        return Clip("orochi_drink", length, pose, loop=True)


def clips(sk, cfg):
    o = Orochi(sk)
    return [
        o.idle(),
        o.crawl("Walk", 6.0, 3.0, 0.03, 3.0, 13.0, 0.8, 1.1),
        o.crawl("Run", 3.2, 9.0, 0.10, 4.5, 20.0, 0.55, 1.25),
        o.bite("Attack", {2: (0.47, -0.14, 0.92)}),
        o.bite("orochi_double_bite", {2: (0.47, -0.14, 0.92), 1: (0.30, 0.20, 0.66)}, length=4.4, gap=0.55),
        o.sweep(),
        o.mist(),
        o.roar(),
        o.hit(),
        o.yield_(),
        o.drink(),
    ]
