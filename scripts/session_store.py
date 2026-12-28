"""Local opt-in ACP bindings. No transcript storage or client history management."""
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import tempfile


class BindingError(Exception):
    pass


def check_path(path, directory=True):
    attrs = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if (not kind(attrs.st_mode) or path.resolve(strict=True) != path
            or (os.name == "nt" and attrs.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
            or (not directory and attrs.st_nlink != 1)):
        raise BindingError("session_path_invalid")
    return attrs


class Binding:
    def __init__(self, root, key, host, worker, cmd, model, env):
        if key is not None and not re.fullmatch("[a-f0-9]{32}", key):
            raise BindingError("session_key_invalid")
        self.resume = key is not None
        self.key = key or secrets.token_hex(16)
        self.root = root
        self.folder = root / "work" / "sessions" / self.key
        self.cwd = self.folder / "workspace"
        self.record = self.folder / "binding.json"
        self.lock = self.folder / "active"
        self.sid = None
        self.worker = worker
        # Compare relevant profile locations without recording their contents or paths.
        profile = [env.get(k) for k in ("HOME", "USERPROFILE", "HERMES_HOME",
                   "OPENCODE_CONFIG", "OPENCODE_CONFIG_DIR", "XDG_CONFIG_HOME", "XDG_DATA_HOME")]
        self.scope = [host, worker, list(map(str, cmd)), str(Path(cmd[0]).resolve()),
                      model, profile, self.key, str(self.cwd)]

    def fingerprint(self):
        check_path(self.folder)
        info = check_path(self.cwd)
        if self.identity != (info.st_dev, info.st_ino):
            raise BindingError("session_binding_mismatch")
        values = [self.scope, self.identity, self.sid]
        return hashlib.sha256(json.dumps(values).encode()).hexdigest()

    def acquire(self):
        for parent in (self.root / "work", self.folder.parent):
            if not self.resume:
                parent.mkdir(mode=0o700, exist_ok=True)
            check_path(parent)
        if not self.resume:
            self.folder.mkdir(mode=0o700)
            self.cwd.mkdir(mode=0o700)
        check_path(self.folder)
        try:
            self.lock.mkdir(mode=0o700)
        except FileExistsError as exc:
            raise BindingError("session_busy") from exc
        try:
            info = check_path(self.cwd)
            self.identity = (info.st_dev, info.st_ino)
            if self.resume:
                check_path(self.record, False)
                data = json.loads(self.record.read_text(encoding="utf8"))
                if not isinstance(data, dict) or data.get("status") != "ready":
                    raise BindingError("session_not_ready")
                self.sid = data.get("session_id")
                if (not isinstance(self.sid, str) or not self.sid.strip()
                        or data.get("worker") != self.worker or data.get("v") != 1
                        or data.get("binding") != self.fingerprint()):
                    raise BindingError("session_binding_mismatch")
        except BaseException:
            self.release()
            raise

    def save(self, status):
        try:
            self._save(status)
        except (OSError, ValueError, RuntimeError) as exc:
            raise BindingError("session_storage_invalid") from exc

    def _save(self, status):
        # Write before prompting so interrupted/ambiguous turns cannot be silently retried.
        data = dict(v=1, worker=self.worker, session_id=self.sid,
                    binding=self.fingerprint(), status=status)
        with tempfile.NamedTemporaryFile(mode="w", dir=self.folder, encoding="utf8",
                                         delete=False) as f:
            json.dump(data, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(f.name, self.record)

    def release(self):
        self.lock.rmdir()
