"""Fusion command dialog for selective group regeneration."""

import traceback
import adsk
import adsk.core
import adsk.fusion

from ..assembly import appearances, builders, names, rebuild
from ..geometry.modular import static_clearance_summary
from ..model import Model
from .diagnostics import DiagnosticLog
from .progress import OperationTracker


_handlers = []
_definition = None


class _Changed(adsk.core.InputChangedEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args):
        changed = args.input
        if not changed.value:
            return
        if changed.id in ("select_all", "deselect_all"):
            selected = changed.id == "select_all"
            for index in range(len(names.GROUPS)):
                changed.commandInputs.itemById(f"group_{index}").value = selected
            changed.value = False


class _Execute(adsk.core.CommandEventHandler):
    def __init__(self, app, document, project_root):
        super().__init__()
        self.app, self.document, self.project_root = app, document, project_root

    def notify(self, args):
        ui = self.app.userInterface
        tracker = None
        log = None
        try:
            if self.app.activeDocument != self.document:
                raise RuntimeError("The active document changed; reopen the rebuild dialog.")
            inputs = args.command.commandInputs
            selected = tuple(name for index, name in enumerate(names.GROUPS)
                             if inputs.itemById(f"group_{index}").value)
            if not selected:
                ui.messageBox("No component groups were selected.", "SpiceTray")
                return
            log = DiagnosticLog(self.project_root)
            tracker = OperationTracker(ui, log)
            tracker.show(message="Preparing selected component groups")
            model = Model(tracker, active_design=True)
            completed, failed, unresolved, planned = rebuild.run(
                model, selected, builders.BUILDERS,
                inputs.itemById("dependencies").value,
                inputs.itemById("validate").value,
                appearances.apply,
            )
            tracker.stage("Finalizing", "Recentering visible assembly")
            self.app.activeViewport.fit()
            self.app.activeViewport.refresh()
            adsk.doEvents()
            tracker.hide()
            skipped = [name for name in planned if name not in completed and name not in failed]
            text = "Completed: " + (", ".join(completed) or "none")
            if failed:
                text += "\nFailed:\n" + "\n".join(f"{key}: {value}" for key, value in failed.items())
            if skipped:
                text += "\nNot built: " + ", ".join(skipped)
            if unresolved:
                text += "\nUnresolved joints/validation: " + "; ".join(unresolved)
            clearance = static_clearance_summary()
            if clearance["tote_width_interference_with_side_pads"] > 0:
                text += ("\nAssumed tote width excess with side pads: "
                         f"{clearance['tote_width_interference_with_side_pads']:.2f} mm.")
            if clearance["square_bottle_divider_foundation_plan_overlap"] > 0:
                text += ("\nAssumed square bottle/foundation plan overlap: "
                         f"{clearance['square_bottle_divider_foundation_plan_overlap']:.2f} mm.")
            text += "\nCalculated warnings only; actual fit requires verification."
            text += "\nFusion assembly joints are not generated in this iteration."
            ui.messageBox(text, "SpiceTray rebuild " + ("incomplete" if failed or skipped else "complete"))
        except Exception as exc:
            if log:
                log.exception("Rebuild", "Fusion command", exc)
            if tracker:
                tracker.hide()
            ui.messageBox(traceback.format_exc(), "SpiceTray rebuild failed", 0, 3)
        finally:
            if tracker:
                tracker.hide()
            if log:
                log.close()


class _Created(adsk.core.CommandCreatedEventHandler):
    def __init__(self, app, document, project_root):
        super().__init__()
        self.app, self.document, self.project_root = app, document, project_root

    def notify(self, args):
        try:
            command = args.command
            command.okButtonText = "Rebuild Selected"
            command.setDialogInitialSize(480, 720)
            design = adsk.fusion.Design.cast(self.app.activeProduct)
            root = design.rootComponent
            inputs = command.commandInputs
            inputs.addTextBoxCommandInput("heading", "", "<b>Components to rebuild</b>", 1, True)
            for index, name in enumerate(names.GROUPS):
                exists = any(occ.component.name == name for occ in root.occurrences)
                inputs.addBoolValueInput(
                    f"group_{index}", f"{name} ({'exists' if exists else 'missing'})",
                    True, "", not exists)
            inputs.addBoolValueInput("select_all", "Select All", True, "", False)
            inputs.addBoolValueInput("deselect_all", "Deselect All", True, "", False)
            inputs.addTextBoxCommandInput("options", "", "<b>Options</b>", 1, True)
            inputs.addBoolValueInput("dependencies", "Include affected dependencies", True, "", False)
            inputs.addBoolValueInput("validate", "Validate mating interfaces (not yet implemented)",
                                     True, "", False)
            changed = _Changed()
            execute = _Execute(self.app, self.document, self.project_root)
            destroy = _Destroy()
            command.inputChanged.add(changed)
            command.execute.add(execute)
            command.destroy.add(destroy)
            _handlers.extend((changed, execute, destroy))
        except Exception:
            self.app.userInterface.messageBox(traceback.format_exc(), "SpiceTray dialog error", 0, 3)


class _Destroy(adsk.core.CommandEventHandler):
    def notify(self, args):
        global _definition
        if _definition and _definition.isValid:
            _definition.deleteMe()
        _definition = None
        _handlers.clear()
        adsk.terminate()


def show(app, project_root):
    global _definition
    design = adsk.fusion.Design.cast(app.activeProduct)
    if not design or not app.activeDocument:
        raise RuntimeError("Open a Fusion design before running SpiceTray.")
    definitions = app.userInterface.commandDefinitions
    command_id = "SpiceTraySelectiveRebuild"
    old = definitions.itemById(command_id)
    if old:
        raise RuntimeError("The SpiceTray rebuild dialog is already open.")
    _definition = definitions.addButtonDefinition(
        command_id, "SpiceTray rebuild", "Rebuild selected SpiceTray components")
    handler = _Created(app, app.activeDocument, project_root)
    _handlers.append(handler)
    _definition.commandCreated.add(handler)
    adsk.autoTerminate(False)
    if not _definition.execute():
        raise RuntimeError("Could not open the SpiceTray rebuild dialog.")
