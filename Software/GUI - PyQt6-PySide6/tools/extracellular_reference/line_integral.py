"""Model-independent finite-line potential reference for analytic tests.

Retains the independent Gauss–Legendre calculation from the retired offline
candidate generator. Inputs are segment endpoints in µm and segment currents
in nA; output is µV. This is not a live Scope waveform generator.
"""
import numpy as np


def finite_line_potential(segments, currents, points, conductivity_S_m=.3):
    """Integrate the finite line kernel at points outside the segments."""
    nodes, weights = np.polynomial.legendre.leggauss(96)
    a, b = np.asarray(segments).transpose(1, 0, 2)
    sample = (.5 * (1 - nodes))[None, :, None] * a[:, None] + (
        .5 * (1 + nodes))[None, :, None] * b[:, None]
    inverse_distance = np.array([
        (.5 / np.linalg.norm(np.asarray(p) - sample, axis=2)) @ weights
        for p in points
    ])
    return (1000 / (4 * np.pi * conductivity_S_m)) * inverse_distance @ currents
