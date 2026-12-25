"""Tray assembly and layer geometry."""

def create(model):
    from . import layer
    return layer.create(model)
