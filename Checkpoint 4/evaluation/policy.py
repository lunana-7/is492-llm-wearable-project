"""Executable reference for ContextLens's first-confirmation matching policy.

This module consumes vectors, not face photographs. `source` reproduces the
candidate retention on invalid frames at source commit a9e6d2c. `strict` resets
that candidate. Display hold, camera capture, and inference are outside scope.
"""
from dataclasses import dataclass
import numpy as np


def normalize(x):
    x = np.asarray(x, dtype=np.float64)
    if not np.isfinite(x).all():
        raise ValueError('Vectors must be finite.')
    norm = np.linalg.norm(x, axis=-1, keepdims=True)
    if (norm == 0).any():
        raise ValueError('Zero vectors are invalid.')
    return x / norm


def identity_scores(queries, templates, owners, roster_size):
    dots = np.asarray(queries) @ np.asarray(templates).T
    return np.stack([dots[:, owners == i].max(axis=1) for i in range(roster_size)], axis=1)


@dataclass(frozen=True)
class Variant:
    name: str
    threshold: float = .60
    streak: int = 2
    reset_invalid: bool = True
    margin: float = 0.0


def first_confirmation(scores, valid, variant):
    candidate, streak = None, 0
    for frame, (row, usable) in enumerate(zip(scores, valid)):
        if not usable:
            if variant.reset_invalid:
                candidate, streak = None, 0
            continue
        person = int(np.argmax(row))
        best = float(row[person])
        second = float(np.partition(row, -2)[-2]) if len(row) > 1 else -1.0
        if best < variant.threshold or best - second < variant.margin:
            candidate, streak = None, 0
            continue
        if person == candidate:
            streak += 1
        else:
            candidate, streak = person, 1
        if streak >= variant.streak:
            return person, frame
    return None, None
