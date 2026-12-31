"""Shipping container, closed, with its doors toward Studio's +Z."""

from shipkit import *

m = MapMesh("Container")
for _ in container(m, dented=False):
    pass
m.finish(tint="#E05240")
