"""
Utility functions related to git repositories.
"""

import importlib
import os


_BACKEND = None

if backend := os.environ.get('VERRI_FORCE_GIT_BACKEND', None):
    _BACKEND = importlib.import_module(f'verri.git.backends.{backend}')
else:
    from verri.git.backends import command

    _BACKEND = command


if not _BACKEND:
    raise RuntimeError


def __getattr__(name):
    return getattr(_BACKEND, name)


__all__ = [
    'branch',
    'clean',
    'commit_ts',
    'num_commits_since',
    'short',
    'resolve',
]
