"""Check that the final-surface seam selection does not omit pad edges."""

import importlib
import sys
import types
import unittest
from unittest.mock import patch


class EdgeCollection(list):
    add = list.append
    count = property(len)


def edge(x, y0, y1, z0, z1):
    def point(y,z):
        return types.SimpleNamespace(x=x/10,y=y/10,z=z/10)
    return types.SimpleNamespace(boundingBox=types.SimpleNamespace(
        minPoint=point(y0,z0),maxPoint=point(y1,z1)))


class RevealEdgeTests(unittest.TestCase):
    def test_selects_pad_transition_and_top_but_not_mortise_or_finger(self):
        adsk = types.ModuleType("adsk")
        adsk.core = types.ModuleType("adsk.core")
        adsk.core.ObjectCollection = types.SimpleNamespace(create=EdgeCollection)
        with patch.dict(sys.modules,{"adsk":adsk,"adsk.core":adsk.core}):
            name = "src.assembly.components.reveals"
            previous = sys.modules.pop(name,None)
            try:
                module = importlib.import_module(name)
                plain = edge(0,0,5,0,0)
                transition = edge(0,5,6,-1,0)
                pad = edge(0,6,10,-1,-1)
                top = edge(0,24,24,0,3)
                hole = edge(0,10,10,-1,3)
                finger = edge(0,-4,0,0,0)
                unrelated = edge(3,0,24,0,0)
                body = types.SimpleNamespace(edges=[plain,transition,pad,top,hole,finger,unrelated])
                selected = module._seam_edges(body,[0],lambda x:24)
                self.assertEqual(selected,[plain,transition,pad,top])
            finally:
                sys.modules.pop(name,None)
                if previous:
                    sys.modules[name] = previous
