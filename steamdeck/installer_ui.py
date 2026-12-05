"""Small, stdlib-only presentation for the existing Desktop install engines.

Only fixed public events and verified version identifiers enter the private log.
Do not redirect child stdout/stderr here: local setup can print an auth URL.
This module does not read stdin, install software, or decide engine outcomes.
"""
import json
import os
from pathlib import Path
import re
import stat
import sys

MAX_LOG_BYTES = 64 * 1024
MAX_LOG_EVENTS = 128
LOG_NAME = "installer-events.jsonl"
# These codes are used only after the matching verified bootstrap explicitly
# negotiates --bootstrap-progress-v1. Ordinary installer exits remain 0/1.
BOOTSTRAP_OUTCOMES = {2: "declined", 3: "installed-setup-failed", 130: "interrupted"}
STAGES = {
    "identity": "Installer identity",
    "prerequisites": "Desktop Mode prerequisites",
    "delivery": "Matching release and delivery",
    "download": "Runtime download",
    "verification": "Package and source verification",
    "package": "Local package verification",
    "decky": "Decky Loader connection",
    "dependencies": "OBS dependency setup",
    "output-state": "Output and recovery safety",
    "installation": "Verified installer handoff",
    "plugin": "Decky plugin installation",
    "application": "Desktop application activation",
    "setup": "Local configuration",
}
RESULTS = {
    "completed": ("ok", "completed"),
    "ready": ("ok", "ready"),
    "already-ready": ("ready", "already ready"),
    "skipped": ("skip", "not requested"),
    "declined": ("declined", "not approved"),
    "cancelled": ("cancelled", "cancelled"),
    "interrupted": ("interrupted", "interrupted"),
    "failed": ("failed", "did not finish"),
    "unavailable": ("unavailable", "not available"),
}
EXPLANATIONS = {
    "missing-decky": "Install or start Decky using https://decky.xyz/, keep normal Steam open in Desktop Mode, then retry.",
    "offline": "Check your connection and free home-directory space, then rerun the same complete build.",
    "checksum": "The candidate did not pass integrity verification. Download the complete matching build again before retrying.",
    "dependency-declined": "Dependency setup was not approved. Rerun from a Desktop Mode terminal or use Decky's Setup controls when ready.",
    "interrupted": "Rerun the same complete build to verify or repair. Keep your saved settings, keys and media.",
    "installer-failed": "Inspect the terminal reason and retained candidate, then rerun the same complete build to verify or repair.",
    "setup-failed": "App files were installed, but local setup did not start. Reopen deckystream Setup from Applications > Multimedia.",
    "reporting-unavailable": "The filtered progress log is unavailable. The actual installation outcome is unchanged; use this terminal and retained candidate for recovery.",
}
DIAGNOSTICS = {
    "local-delivery": "Using the complete local delivery; no published release lookup is needed.",
    "public-download": "Using the fixed GitHub publisher and the selected explicit release channel.",
    "verification-only": "Verification does not load runtime package code or contact Decky.",
    "no-broadcast": "Installation and setup do not start a broadcast.",
}
FINAL = {
    "verified-only": ("verified", "Package verified. No runtime package code or Decky operation was executed."),
    "ready-to-install": ("ready", "Package and Decky checks passed. Nothing was installed."),
    "installed": ("installed", "Installation completed. Open gaming mode > ... > Decky > deckystream."),
    "installed-app-only": ("app installed", "App files installed for repair. Decky was not installed or verified; use the retained manual plugin ZIP if needed."),
    "installed-setup-failed": ("setup failed", EXPLANATIONS["setup-failed"]),
    "installer-stopped": ("stopped", "The installer did not finish all requested steps. App/plugin changes may already be applied; inspect the terminal reason and retained candidate before retrying."),
    "declined": ("declined", EXPLANATIONS["dependency-declined"]),
    "cancelled": ("cancelled", EXPLANATIONS["interrupted"]),
    "interrupted": ("interrupted", EXPLANATIONS["interrupted"]),
    "failed": ("failed", EXPLANATIONS["installer-failed"]),
}


class Terminal:
    def __init__(self, plan, *, plain=False, verbose=False, stream=None, environ=None):
        self.plan = tuple(plan)
        if (not self.plan or len(self.plan) > len(STAGES)
                or len(set(self.plan)) != len(self.plan)
                or any(stage not in STAGES for stage in self.plan)):
            raise ValueError("Use a finite plan of known installer stages")
        self.stream = sys.stdout if stream is None else stream
        environment = os.environ if environ is None else environ
        try:
            tty = self.stream.isatty()
        except (AttributeError, OSError, ValueError):
            tty = False
        self.colour = bool(tty and not plain and "NO_COLOR" not in environment
                           and environment.get("TERM") != "dumb")
        self.verbose = bool(verbose)
        self.identifiers = {}
        self.final_outcome = None
        self._active = None
        self._log = None
        self._log_attempted = False
        self.log_path = None
        self.log_available = False
        self._log_bytes = self._log_events = 0
        self._reporting_warned = False

    def _line(self, text, accent=None):
        if self.colour and accent:
            text = ("\033[36m" if accent == "cyan" else "\033[35m") + text + "\033[0m"
        try:
            self.stream.write(text + "\n")
            self.stream.flush()
        except (OSError, ValueError):
            # A progress/output failure cannot change an already completed install.
            pass

    def banner(self):
        self._line("   .----.", "violet")
        self._line(r"  /  ~  \   deckystream", "cyan")
        self._line(r"  \  ~  /   your game. your stream.", "violet")
        self._line("   '----'")
        self._line("")

    def identity(self, version, channel, revision):
        # This only validates safe display fields. SemVer selection remains in releases.py.
        if (not isinstance(version, str) or not re.fullmatch(r"[0-9A-Za-z][0-9A-Za-z.+-]{0,79}", version)
                or channel not in {"stable", "preview", "unknown"}
                or revision is not None and (not isinstance(revision, str) or not re.fullmatch(r"[a-f0-9]{40}", revision))):
            raise ValueError("Use the verified version, channel and full source revision")
        self.identifiers = {"version": version, "channel": channel, "revision": revision}
        self._line("  version " + version + " | " + channel + " | source " + (revision[:12] if revision else "unknown"))

    def _stage(self, stage):
        if stage not in self.plan:
            raise ValueError("Installer stage is not in this run's known plan")
        return STAGES[stage]

    def start(self, stage):
        label = self._stage(stage)
        if self._active == stage:
            return
        self._active = stage
        self._line("  [" + str(self.plan.index(stage) + 1) + "/" + str(len(self.plan)) + "] " + label, "cyan")
        self._record("stage", stage, "started")

    def result(self, stage, outcome="completed"):
        label = self._stage(stage)
        if outcome not in RESULTS:
            raise ValueError("Use a fixed installer result")
        marker, result = RESULTS[outcome]
        self._line("  [" + marker + "] " + label + " - " + result)
        self._record("stage", stage, outcome)
        if self._active == stage:
            self._active = None

    def explain(self, code):
        if code not in EXPLANATIONS:
            raise ValueError("Use a fixed public installer explanation")
        self._line("  next: " + EXPLANATIONS[code])
        self._record("explanation", None, code)

    def diagnostic(self, code):
        if code not in DIAGNOSTICS:
            raise ValueError("Use a fixed public installer diagnostic")
        if self.verbose:
            self._line("  detail: " + DIAGNOSTICS[code])
            self._record("diagnostic", None, code)

    def finish(self, outcome):
        if outcome not in FINAL:
            raise ValueError("Use the actual fixed installation outcome")
        # Record engine truth before attempting fallible reporting.
        self.final_outcome = outcome
        label, message = FINAL[outcome]
        self._line("")
        self._line("  [" + label + "] " + message, "cyan" if outcome in {"installed", "verified-only", "ready-to-install"} else None)
        if self.identifiers:
            self._line("  " + self.identifiers["version"] + " | " + self.identifiers["channel"]
                       + " | source " + (self.identifiers["revision"] or "unknown"))
        self._record("summary", None, outcome)

    def attach_log(self, directory):
        """Use a new file only inside an already validated private attempt directory."""
        if self._log_attempted:
            raise ValueError("A terminal can attach only one event log")
        self._log_attempted = True
        directory = Path(directory)
        try:
            if (not directory.is_absolute() or ".." in directory.parts
                    or any(ord(char) < 32 or ord(char) == 127 for char in str(directory))):
                raise OSError("Unsafe event-log directory")
            for parent in (*reversed(directory.parents), directory):
                info = parent.lstat()
                if (not stat.S_ISDIR(info.st_mode) or info.st_uid not in (0, os.getuid())
                        or info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX):
                    raise OSError("Unsafe event-log ancestry")
            if directory.stat().st_uid != os.getuid() or directory.stat().st_mode & 0o077:
                raise OSError("The event-log directory is not private")
            target = directory / LOG_NAME
            parent_descriptor = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                parent_info = os.fstat(parent_descriptor)
                current = directory.lstat()
                if ((parent_info.st_dev, parent_info.st_ino) != (current.st_dev, current.st_ino)
                        or parent_info.st_uid != os.getuid() or parent_info.st_mode & 0o077):
                    raise OSError("The private event-log directory changed")
                descriptor = os.open(LOG_NAME, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                     0o600, dir_fd=parent_descriptor)
            finally:
                os.close(parent_descriptor)
            info = os.fstat(descriptor)
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid()
                    or info.st_mode & 0o077):
                os.close(descriptor)
                raise OSError("Unsafe event-log file")
            self._log = descriptor
            self.log_path = target
            self.log_available = True
            self._line("  private filtered log: " + str(target))
            self._record("session", None, "started")
            return self.log_available
        except (AttributeError, OSError, ValueError):
            self._reporting_failed()
            return False

    def _reporting_failed(self):
        self.log_available = False
        if self._log is not None:
            try:
                os.close(self._log)
            except OSError:
                pass
            self._log = None
        if not self._reporting_warned:
            self._reporting_warned = True
            self._line("  [note] " + EXPLANATIONS["reporting-unavailable"])

    def _record(self, kind, stage, outcome):
        if self._log is None:
            return
        value = {"schema_version": 1, "kind": kind, "stage": stage, "outcome": outcome,
                 **self.identifiers}
        data = (json.dumps(value, sort_keys=True, ensure_ascii=True) + "\n").encode()
        if self._log_events >= MAX_LOG_EVENTS or self._log_bytes + len(data) > MAX_LOG_BYTES:
            self._reporting_failed()
            return
        try:
            remaining = data
            while remaining:
                count = os.write(self._log, remaining)
                if count <= 0:
                    raise OSError("Incomplete event-log write")
                remaining = remaining[count:]
            self._log_events += 1
            self._log_bytes += len(data)
        except OSError:
            self._reporting_failed()

    def close(self):
        if self._log is not None:
            try:
                os.close(self._log)
            except OSError:
                self._reporting_failed()
            self._log = None
