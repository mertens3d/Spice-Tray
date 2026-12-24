import adsk.core
import importlib
import pathlib
import sys
import types
import traceback

# A private package namespace makes relative imports work even when Fusion
# loads this entry file as a standalone module. Reload helpers on each run.
PACKAGE = '_spicetray_local'

def load_modules():
    for name in list(sys.modules):
        if name == PACKAGE or name.startswith(PACKAGE + '.'):
            del sys.modules[name]
    package = types.ModuleType(PACKAGE)
    package.__path__ = [str(pathlib.Path(__file__).resolve().parent)]
    sys.modules[PACKAGE] = package
    importlib.invalidate_caches()
    return [importlib.import_module(PACKAGE+'.'+name) for name in ('settings','geometry','tray','stacking','handles','lattice','layer')]

def run(context):
    app=adsk.core.Application.get()
    stage='Loading modules'
    try:
        settings,geometry,tray,stacking,handles,lattice,layer=load_modules()
        stage='Creating document'
        model=geometry.Model()
        if settings.PART != 'single':
            stage='Modular layer: '+settings.PART
            layer.create(model)
            app.activeViewport.fit()
            return
        stage='Tray body'
        tray.create(model)
        for enabled,module,label in [(settings.ENABLE_STACKING,stacking,'Stacking'),(settings.ENABLE_HANDLES,handles,'Handles'),(settings.ENABLE_LATTICE,lattice,'Lattice')]:
            if enabled:
                stage=label
                module.create(model)
        app.activeViewport.fit()
    except Exception:
        app.userInterface.messageBox(stage+'\n'+traceback.format_exc())
