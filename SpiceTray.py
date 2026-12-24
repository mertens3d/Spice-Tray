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
    return [importlib.import_module(PACKAGE+'.src.'+name) for name in (
        'config','model','assembly','assembly.legacy_tray','geometry.stacking',
        'geometry.handles','geometry.lattice','assembly.layer')]

def run(context):
    app=adsk.core.Application.get()
    stage='Loading modules'
    try:
        config,model,assembly,legacy_tray,stacking,handles,lattice,layer=load_modules()
        stage='Creating document'
        geometry_model=model.Model()
        if config.PART != 'single':
            stage='Modular layer: '+config.PART
            layer.create(geometry_model)
            app.activeViewport.fit()
            return
        stage='Tray body'
        legacy_tray.create(geometry_model)
        for enabled,module,label in [(config.ENABLE_STACKING,stacking,'Stacking'),(config.ENABLE_HANDLES,handles,'Handles'),(config.ENABLE_LATTICE,lattice,'Lattice')]:
            if enabled:
                stage=label
                module.create(geometry_model)
        app.activeViewport.fit()
    except Exception:
        app.userInterface.messageBox(stage+'\n'+traceback.format_exc())
