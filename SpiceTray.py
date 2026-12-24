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
        'geometry.handles','geometry.lattice','assembly.layer',
        'utils.drafts','utils.diagnostics','utils.progress')]

def run(context):
    app=adsk.core.Application.get()
    ui=app.userInterface
    stage='Loading modules'
    diagnostic=None
    tracker=None
    try:
        modules=load_modules()
        (config,model,assembly,legacy_tray,stacking,handles,lattice,layer,
         drafts,diagnostics,progress)=modules
        project_root=str(pathlib.Path(__file__).resolve().parent)
        diagnostic=diagnostics.DiagnosticLog(project_root)
        tracker=progress.OperationTracker(ui,diagnostic)
        tracker.show(message="Initialization — loading SpiceTray")
        diagnostic.stage_start("Initialization","Loading modules")

        drafts_found,unreliable=drafts.identify_drafts(app)
        if unreliable:
            ui.messageBox(
                "Reliable SpiceTray draft identification is unavailable. "
                "No open documents will be closed.",
                "SpiceTray draft cleanup",
                0,
                2,
            )
            diagnostic.operation_complete(
                "Draft management",
                "Draft identification unavailable; no documents closed",
                0.0,
            )
        elif drafts_found:
            tracker.hide()
            closed=drafts.prompt_and_close_drafts(app,ui,drafts_found)
            tracker.show(message="Initialization — continuing after draft cleanup")
            diagnostic.operation_complete(
                "Draft management",
                f"Closed {len(closed)} of {len(drafts_found)} identified drafts",
                0.0,
            )

        stage='Creating document'
        tracker.stage("Initialization","Creating and marking fresh Fusion document")
        geometry_model=model.Model(tracker,diagnostic.run_id)
        if config.PART != 'single':
            stage='Modular layer: '+config.PART
            tracker.stage(stage,"Exterior walls and perimeter rails")
            layer.create(geometry_model)
            if tracker.cancelled:
                tracker.log.cancel(stage,"Run cancelled")
            app.activeViewport.fit()
            return
        stage='Tray body'
        tracker.stage(stage,"Tray body assembly")
        legacy_tray.create(geometry_model)
        for enabled,module,label in [(config.ENABLE_STACKING,stacking,'Stacking'),(config.ENABLE_HANDLES,handles,'Handles'),(config.ENABLE_LATTICE,lattice,'Lattice')]:
            if enabled:
                stage=label
                tracker.stage(stage,label+" geometry")
                module.create(geometry_model)
        app.activeViewport.fit()
    except Exception as exc:
        if diagnostic:
            diagnostic.exception(stage,"Fusion run",exc)
        ui.messageBox(stage+'\n'+traceback.format_exc(),
                      "SpiceTray error",0,3)
    finally:
        if tracker:
            tracker.hide()
        if diagnostic:
            diagnostic.close()
