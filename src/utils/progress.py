"""Fusion progress dialog and operation tracking."""

import adsk.core
import time


class OperationTracker:
    def __init__(self, ui, diagnostic_log):
        self.ui = ui
        self.log = diagnostic_log
        self.dialog = ui.createProgressDialog()
        self.dialog.isCancelButtonShown = True
        self.dialog.isBackgroundTranslucent = True
        self.dialog.maximumValue = 100
        self.dialog.progressValue = 0
        self.visible = False
        self.cancelled = False
        self.start_time = time.monotonic()

    def show(self, title="SpiceTray V13.3.1", message="Initializing"):
        self.dialog.message = message
        self.dialog.title = title
        self.dialog.show(title, message, 0, self.dialog.maximumValue)
        self.visible = True
        adsk.doEvents()

    def stage(self, stage_name, operation, maximum=None):
        if maximum is not None:
            self.dialog.maximumValue = maximum
        self.dialog.progressValue = 0
        self.dialog.message = (
            f"{operation}\nElapsed: {time.monotonic()-self.start_time:.1f}s"
        )
        self.log.operation_start(stage_name, operation)
        adsk.doEvents()
        self.cancelled = self.dialog.wasCancelled

    def item(self, value, operation, stage_name=None):
        self.dialog.progressValue = value
        elapsed = time.monotonic()-self.start_time
        self.dialog.message = f"{operation}\nElapsed: {elapsed:.1f}s"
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
