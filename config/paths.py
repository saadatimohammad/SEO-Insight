"""Central path management for source and portable executable modes."""

import sys
from pathlib import Path


# Determine whether the application is running as a frozen executable.
def is_frozen():
    return bool(getattr(sys, "frozen", False))


# Resolve the application root in both supported execution modes.
def get_project_root():

    if is_frozen():
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent.parent


# Expose the central application root.
PROJECT_ROOT = get_project_root()