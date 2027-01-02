"""Vaqtlar. Sahnalarda yozilgan vaqt (ovoz faylidagi soniya) -> videodagi soniya.

<video>/vaqt.json: len - ovoz uzunligi, tail - oxiridagi jimlik, gaps - [[ovozdagi joy, necha soniya jimlik qo'shiladi], ...],
ank - ixtiyoriy: ovoz almashtirilganda eski va yangi vaqtlar juftligi (yangi videoda kerak emas).
"""
import json
from pathlib import Path


class Vaqt:
    def __init__(self, papka):
        d = json.loads((Path(papka) / "vaqt.json").read_text())
        self.gaps, self.tail, self.len = d["gaps"], d["tail"], d["len"]
        self.ank = d.get("ank") or [[0, 0], [d["len"], d["len"]]]
        self.dur = self.len + sum(g for _, g in self.gaps) + self.tail

    def S(self, o):
        w = self.ank[-1][1] + o - self.ank[-1][0]
        for (a, b), (c, d) in zip(self.ank, self.ank[1:]):
            if o <= c:
                w = b + (d - b) * (o - a) / (c - a)
                break
        return w + sum(g for a, g in self.gaps if w > a)
