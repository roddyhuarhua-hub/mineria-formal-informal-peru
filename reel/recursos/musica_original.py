"""Música de fondo original (composición propia, sin derechos de terceros), hecha nota por nota con numpy.

Pieza tranquila en La menor: un colchón de cuerdas suave, un arpegio de guitarra punteada y una melodía
pentatónica (con aire andino) que entra en la segunda vuelta. Unos 130 segundos.

    python reel/recursos/musica_original.py   # guarda reel/recursos/musica_original.wav
"""
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 44100
TIEMPO = 0.75                    # segundos por tiempo (80 por minuto)
COMPAS = 4 * TIEMPO

NOTAS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

# Progresión de 8 compases (se repite 5 veces); cada acorde: bajo + tres notas.
ACORDES = ["A2 E3 A3 C4", "F2 C3 F3 A3", "C3 G3 C4 E4", "G2 D3 G3 B3",
           "D3 A3 D4 F4", "A2 E3 A3 C4", "E2 B2 E3 G#3", "A2 E3 A3 C4"]

# Melodía pentatónica (La menor: A C D E G). "-" = silencio; cada símbolo dura un tiempo.
MELODIA = ["E5 - D5 C5", "A4 - - -", "C5 D5 E5 -", "D5 - - -",
           "F5 E5 D5 -", "C5 - A4 -", "B4 - G#4 -", "A4 - - -"]


def frecuencia(nota):
    base, octava = nota[:-1], int(nota[-1])
    semitono = NOTAS[base[0]] + base[1:].count("#") - base[1:].count("b")
    return 440.0 * 2 ** ((12 * (octava + 1) + semitono - 69) / 12)


def cuerdas(f, dur):
    """Colchón: tres osciladores un poco desafinados, entrada y salida lentas."""
    t = np.arange(int(dur * SR)) / SR
    onda = sum(np.sin(2 * np.pi * f * d * t) + 0.3 * np.sin(4 * np.pi * f * d * t) for d in (0.997, 1.0, 1.003))
    env = np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 0.8)
    return (onda * env / 3).astype(np.float32)


def punteo(f, dur):
    """Guitarra punteada sencilla: armónicos que se apagan rápido."""
    t = np.arange(int(dur * SR)) / SR
    onda = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.5 + 1.5 * k))
               for k, a in enumerate([1.0, 0.5, 0.25, 0.12], start=1))
    return (onda * np.minimum(1, t / 0.004)).astype(np.float32)


def flauta(f, dur):
    """Melodía tipo quena: seno con vibrato suave y algo de soplo."""
    t = np.arange(int(dur * SR)) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / 0.4)
    fase = 2 * np.pi * f * np.cumsum(vib) / SR
    onda = np.sin(fase) + 0.15 * np.sin(2 * fase) + 0.01 * np.random.default_rng(0).standard_normal(len(t))
    env = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.25)
    return (onda * env).astype(np.float32)


def sumar(pista, onda, ini):
    a = int(ini * SR)
    pista[a:a + len(onda)] += onda[:max(0, len(pista) - a)]


def pieza(vueltas=5):
    total = vueltas * len(ACORDES) * COMPAS + 4
    pista = np.zeros(int(total * SR), dtype=np.float32)
    arpegio = [0, 1, 2, 3, 2, 1, 2, 3]           # corcheas: bajo, quinta, octava, tercera...
    for v in range(vueltas):
        for c, acorde in enumerate(ACORDES):
            notas = acorde.split()
            ini = (v * len(ACORDES) + c) * COMPAS
            for n in notas[1:]:
                sumar(pista, cuerdas(frecuencia(n), COMPAS + 0.8) * 0.07, ini)
            for s, i in enumerate(arpegio):
                sumar(pista, punteo(frecuencia(notas[i]), 1.6) * (0.32 if s == 0 else 0.2), ini + s * TIEMPO / 2)
            if v in (1, 2, 4):                   # la melodía entra y sale, para no tapar la voz
                tiempos = MELODIA[c].split()
                for k, n in enumerate(tiempos):
                    if n == "-":
                        continue
                    largo = 1 + next((j for j, m in enumerate(tiempos[k + 1:]) if m != "-"), len(tiempos) - k - 1)
                    sumar(pista, flauta(frecuencia(n), largo * TIEMPO) * 0.16, ini + k * TIEMPO)
    pista *= np.minimum(1, np.arange(len(pista)) / (3 * SR))                    # entrada suave
    pista *= np.minimum(1, (len(pista) - np.arange(len(pista))) / (4 * SR))    # salida suave
    return pista / np.abs(pista).max() * 0.8


if __name__ == "__main__":
    salida = Path(__file__).parent / "musica_original.wav"
    sf.write(salida, pieza(), SR)
    print(f"Guardé {salida} ({sf.info(str(salida)).duration:.0f} s)")
