"""Fusion progress dialog and operation tracking."""

import adsk.core
import time


class OperationTracker:
    def __init__(self, ui, diagnostic_log):
        self.ui = ui
        self.log = diagnostic_log
        self.dialog = ui.createProgressDialog()
        self.dialog.isCancelButtonShown = True
        self.dialog.isBackgroundTranslucent = False
        self.dialog.maximumValue = 100
        self.dialog.progressValue = 0
        self.visible = False
        self.cancelled = False
        self.start_time = time.monotonic()
        self.selected = ()
        self.completed = 0

    def select_groups(self, groups):
        self.selected = tuple(groups)
        self.completed = 0
        self.dialog.maximumValue = max(1, len(self.selected))*100
        self.dialog.progressValue = 0

    def group_complete(self):
        self.completed += 1
        self.dialog.progressValue = self.completed*100

    def _message(self, operation):
        groups = ", ".join(self.selected) if self.selected else "Initializing"
        return (f"Selected: {groups}\n{operation}\n"
                f"Elapsed: {time.monotonic()-self.start_time:.1f}s")

    def show(self, title="SpiceTray V14.2", message="Initializing"):
        self.dialog.message = message
        self.dialog.title = title
        self.dialog.show(title, message, 0, self.dialog.maximumValue)
        self.visible = True
        adsk.doEvents()

    def stage(self, stage_name, operation, maximum=None):
        if maximum is not None and not self.selected:
            self.dialog.maximumValue = maximum
        self.dialog.message = self._message(f"{stage_name}: {operation}")
        self.log.operation_start(stage_name, operation)
        adsk.doEvents()
        self.cancelled = self.dialog.wasCancelled

    def item(self, value, operation, stage_name=None):
        if not self.selected:
            self.dialog.progressValue = value
        self.dialog.message = self._message(operation)
        if stage_name:
            self.log.operation_start(stage_name, operation)
        adsk.doEvents()
        self.cancelled = self.dialog.wasCancelled

    def operation(self, stage_name, operation, callback):
        if self.cancelled:
            return None
        self.log.operation_start(stage_name, operation)
        started = time.monotonic()
        try:
            result = callback()
            self.log.operation_complete(
                stage_name,
                operation,
                time.monotonic()-started,
            )
            adsk.doEvents()
            self.cancelled = self.dialog.wasCancelled
            if self.cancelled:
                self.log.cancel(stage_name, operation)
            return result
        except Exception as exc:
            self.log.exception(stage_name, operation, exc)
            raise

    def hide(self):
        if self.visible:
            try:
                self.dialog.hide()
            except Exception:
                pass
            self.visible = False
