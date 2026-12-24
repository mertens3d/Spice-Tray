"""Persistent run logging and operation timing."""

import datetime
import os
import shutil
import time
import traceback
import uuid


class DiagnosticLog:
    def __init__(self, project_root):
        self.project_root = project_root
        self.log_dir = os.path.join(project_root, "logs")
        os.makedirs(self.log_dir, exist_ok=True)
        self.log_path = os.path.join(self.log_dir, "SpiceTray.log")
        self.previous_path = os.path.join(
            self.log_dir,
            "SpiceTray.previous.log",
        )
        if os.path.exists(self.log_path):
            shutil.copy2(self.log_path, self.previous_path)
        self.run_id = uuid.uuid4().hex[:12]
        self.started_at = time.monotonic()
        self.stage = "Initialization"
        self.operation = "Starting run"
        self._write("RUN_START", "Initialization", "Starting SpiceTray run")

    def elapsed(self):
        return time.monotonic() - self.started_at

    def _write(self, event, stage=None, operation=None, detail=None):
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        stage = stage or self.stage
        operation = operation or self.operation
        line = (
            f"{timestamp} run={self.run_id} elapsed={self.elapsed():.3f}s "
            f"event={event} stage={stage} operation={operation}"
        )
        if detail:
            line += " " + detail.replace("\n", "\\n")
        with open(self.log_path, "a", encoding="utf-8") as handle:
            handle.write(line + "\n")
            handle.flush()
            os.fsync(handle.fileno())

    def stage_start(self, stage, operation):
        self.stage = stage
        self.operation = operation
        self._write("START", stage, operation)

    def operation_start(self, stage, operation):
        self.stage = stage
        self.operation = operation
        self._write("OPERATION_START", stage, operation)

    def operation_complete(self, stage, operation, duration):
        self._write(
            "OPERATION_COMPLETE",
            stage,
            operation,
            detail=f"duration={duration:.3f}s",
        )

    def cancel(self, stage, operation):
        self._write("CANCEL", stage, operation)

    def exception(self, stage, operation, exc):
        detail = f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}"
        self._write("EXCEPTION", stage, operation, detail)

    def close(self):
        self._write(
            "RUN_END",
            self.stage,
            self.operation,
            detail=f"total_elapsed={self.elapsed():.3f}s",
        )
