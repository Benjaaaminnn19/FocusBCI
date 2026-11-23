"""Local session logging (Phase 2): JSON Lines files under data/sessions/, never committed.

Session files hold timestamps, frame indices, F-key events, reticle geometry and software/OS
versions. They never hold images, pixel values, device names, hostnames, usernames or paths.
Standard library only. The validator and summary command live in ``src.session.summary``
(run it with ``python -m src.session.summary <file>``); it is not imported here so that running
it as a module does not import it twice.
"""

from src.session.event_log import NullSessionLog, SessionLog, SessionLogError

__all__ = ["NullSessionLog", "SessionLog", "SessionLogError"]
