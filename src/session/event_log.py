"""JSON Lines session writer with exclusive file creation and fixed failure semantics.

Each record is written with one unbuffered ``os.write`` loop, so a record is handed to the OS as
soon as ``write()`` returns (it then survives an app crash, not a power loss). The file is synced
with ``F_FULLFSYNC`` (falling back to ``fsync``) once, at close. After the first I/O error the log
is marked broken and refuses further writes. Error messages never contain absolute paths.
"""

from __future__ import annotations

import errno
import json
import os
import uuid
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path

from src.session.schema import RESERVED_KEYS, SCHEMA_ID

SESSIONS_DISPLAY_DIR = "data/sessions"
PROBE_FILE_NAME = "session_00000000T000000Z_000000.jsonl"
"""A representative session filename used to ask git whether session files are ignored."""


class SessionLogError(RuntimeError):
    """The session folder or file could not be prepared, written, synced or closed."""

    def __init__(self, message: str, *, errno_name: str | None = None, display_path: str | None = None) -> None:
        super().__init__(message)
        self.errno_name = errno_name
        self.display_path = display_path


def _errno_name(exc: OSError) -> str:
    return errno.errorcode.get(exc.errno or 0, "OSError")


def utc_now() -> datetime:
    """Current UTC time at second precision (the only wall-clock values written to a session)."""
    return datetime.now(timezone.utc).replace(microsecond=0)


def format_utc(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def session_file_name(moment: datetime, session_id: str) -> str:
    return f"session_{moment.astimezone(timezone.utc):%Y%m%dT%H%M%SZ}_{session_id[:6]}.jsonl"


def full_fsync(fd: int) -> None:
    """Flush the file to stable storage: ``F_FULLFSYNC`` on macOS, else ``fsync``."""
    try:
        import fcntl

        fcntl.fcntl(fd, fcntl.F_FULLFSYNC)
        return
    except (ImportError, AttributeError, OSError):
        pass
    os.fsync(fd)


def prepare_sessions_dir(repo_root: Path, *, check_ignored: Callable[[str], bool | None]) -> Path:
    """Return ``<repo_root>/data/sessions``, creating it (mode 0700) only if it is missing.

    Refuses (raises :class:`SessionLogError`) if ``data`` or ``data/sessions`` is a symbolic link
    or not a directory, if the folder resolves outside the repository, if it is not writable, or,
    inside a git work tree, unless ``check_ignored`` confirms that session files are git-ignored
    (fail-closed: an unknown answer also refuses).
    """
    root = repo_root.resolve()
    data_dir = root / "data"
    sessions = data_dir / "sessions"
    for path, shown in ((data_dir, "data"), (sessions, SESSIONS_DISPLAY_DIR)):
        if path.is_symlink():
            raise SessionLogError(f"{shown} is a symbolic link; refusing to log there (use --no-log).")
        if path.exists() and not path.is_dir():
            raise SessionLogError(f"{shown} exists but is not a folder; refusing to log there (use --no-log).")
    if (root / ".git").exists():
        ignored = check_ignored(f"{SESSIONS_DISPLAY_DIR}/{PROBE_FILE_NAME}")
        if ignored is False:
            raise SessionLogError(f"{SESSIONS_DISPLAY_DIR} is not git-ignored; restore .gitignore or use --no-log.")
        if ignored is None:
            raise SessionLogError(f"Could not verify with git that {SESSIONS_DISPLAY_DIR} is git-ignored; use --no-log.")
    if not sessions.exists():
        try:
            os.makedirs(sessions, mode=0o700)
        except OSError as exc:
            raise SessionLogError(
                f"Could not create {SESSIONS_DISPLAY_DIR} ({_errno_name(exc)}).", errno_name=_errno_name(exc)
            ) from exc
    if not sessions.resolve().is_relative_to(root):
        raise SessionLogError(f"{SESSIONS_DISPLAY_DIR} resolves outside the repository; refusing to log there.")
    if not os.access(sessions, os.W_OK):
        raise SessionLogError(f"{SESSIONS_DISPLAY_DIR} is not writable.")
    return sessions


def _new_id() -> str:
    return uuid.uuid4().hex


class SessionLog:
    """Append-only writer for one session file. Create it with :meth:`create`."""

    def __init__(
        self,
        fd: int,
        display_path: str,
        session_id: str,
        *,
        clock: Callable[[], float],
        wall_clock: Callable[[], datetime],
        writer: Callable[[int, memoryview], int],
        fsync: Callable[[int], None],
    ) -> None:
        self._fd: int | None = fd
        self.display_path = display_path
        self.session_id = session_id
        self._clock = clock
        self._wall_clock = wall_clock
        self._writer = writer
        self._fsync = fsync
        self._t0 = clock()
        self._seq = 0
        self.broken = False

    @classmethod
    def create(
        cls,
        directory: Path,
        *,
        start_fields: dict,
        clock: Callable[[], float],
        wall_clock: Callable[[], datetime] = utc_now,
        new_id: Callable[[], str] = _new_id,
        writer: Callable[[int, memoryview], int] = os.write,
        fsync: Callable[[int], None] = full_fsync,
        max_attempts: int = 3,
    ) -> SessionLog:
        """Create a new session file exclusively (mode 0600) and write its ``session_start`` record."""
        moment = wall_clock()
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0)
        for _ in range(max_attempts):
            session_id = new_id()
            name = session_file_name(moment, session_id)
            try:
                fd = os.open(directory / name, flags, 0o600)
            except FileExistsError:
                continue
            except OSError as exc:
                raise SessionLogError(
                    f"Could not create a session file in {SESSIONS_DISPLAY_DIR} ({_errno_name(exc)}).",
                    errno_name=_errno_name(exc),
                ) from exc
            break
        else:
            raise SessionLogError(f"Could not create a unique session file name in {SESSIONS_DISPLAY_DIR}.")

        display_path = f"{SESSIONS_DISPLAY_DIR}/{name}"
        log = cls(fd, display_path, session_id, clock=clock, wall_clock=wall_clock, writer=writer, fsync=fsync)
        try:
            os.fchmod(fd, 0o600)  # independent of the umask
            log.write("session_start", schema=SCHEMA_ID, session_id=session_id, wall_clock_utc=format_utc(moment), **start_fields)
        except BaseException as exc:
            log.close()
            if isinstance(exc, OSError):
                raise SessionLogError(
                    f"Could not prepare {display_path} ({_errno_name(exc)}).",
                    errno_name=_errno_name(exc),
                    display_path=display_path,
                ) from exc
            raise
        return log

    def rel(self, t_abs: float) -> float:
        """Convert a raw clock reading (same clock) to seconds since t0."""
        return t_abs - self._t0

    def write(self, record_type: str, /, **fields: object) -> None:
        """Serialize one record and hand it to the OS before returning.

        Raises:
            ValueError / TypeError: the record is not strict JSON (programming error; the log
                stays usable).
            SessionLogError: an I/O error now or earlier; the log is broken.
        """
        if self.broken or self._fd is None:
            raise SessionLogError(
                f"The session file {self.display_path} is no longer writable.", display_path=self.display_path
            )
        reserved = RESERVED_KEYS & fields.keys()
        if reserved:
            raise ValueError(f"reserved field names: {sorted(reserved)}")
        record = {"seq": self._seq, "type": record_type, "t_s": self.rel(self._clock()), **fields}
        line = (json.dumps(record, separators=(",", ":"), ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")
        self._seq += 1
        view = memoryview(line)
        try:
            while view:
                written = self._writer(self._fd, view)
                if written <= 0:
                    raise OSError(errno.EIO, "write returned no progress")
                view = view[written:]
        except OSError as exc:
            self.broken = True
            raise SessionLogError(
                f"Writing {self.display_path} failed ({_errno_name(exc)}).",
                errno_name=_errno_name(exc),
                display_path=self.display_path,
            ) from exc

    def end(self, **fields: object) -> None:
        """Write the ``session_end`` record (adds the end wall-clock time, second precision)."""
        self.write("session_end", **fields, wall_clock_utc_end=format_utc(self._wall_clock()))

    def close(self) -> SessionLogError | None:
        """Sync (unless broken) and close the file. Idempotent; returns an error instead of raising."""
        fd, self._fd = self._fd, None
        if fd is None:
            return None
        error: SessionLogError | None = None
        if not self.broken:
            try:
                self._fsync(fd)
            except OSError as exc:
                error = SessionLogError(
                    f"Syncing {self.display_path} failed ({_errno_name(exc)}).",
                    errno_name=_errno_name(exc),
                    display_path=self.display_path,
                )
        try:
            os.close(fd)
        except OSError as exc:
            error = error or SessionLogError(
                f"Closing {self.display_path} failed ({_errno_name(exc)}).",
                errno_name=_errno_name(exc),
                display_path=self.display_path,
            )
        return error


class NullSessionLog:
    """Used with --no-log: same interface, writes and creates nothing."""

    display_path = None
    session_id = None
    broken = False

    def __init__(self, clock: Callable[[], float]) -> None:
        self._t0 = clock()

    def rel(self, t_abs: float) -> float:
        return t_abs - self._t0

    def write(self, record_type: str, /, **fields: object) -> None:
        pass

    def end(self, **fields: object) -> None:
        pass

    def close(self) -> None:
        return None
