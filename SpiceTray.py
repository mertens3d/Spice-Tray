import adsk.core
import importlib
import pathlib
import sys
import types
import traceback

PACKAGE = '_spicetray_local'


def load_modules():
    for name in list(sys.modules):
        if name == PACKAGE or name.startswith(PACKAGE + '.'):
            del sys.modules[name]
    package = types.ModuleType(PACKAGE)
    package.__path__ = [str(pathlib.Path(__file__).resolve().parent)]
    sys.modules[PACKAGE] = package
    importlib.invalidate_caches()
    return importlib.import_module(PACKAGE + '.src.utils.rebuild_dialog')


def run(context):
    app = adsk.core.Application.get()
    try:
        dialog = load_modules()
        dialog.show(app, str(pathlib.Path(__file__).resolve().parent))
    except Exception:
        app.userInterface.messageBox(traceback.format_exc(), "SpiceTray error", 0, 3)
