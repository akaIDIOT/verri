"""
Utility functions related to git repositories.
"""

import datetime as dt
import importlib
import os


if backend := os.environ.get('VERRI_FORCE_GIT_BACKEND', None):
    _BACKEND = importlib.import_module(f'verri.git.backends.{backend}')
else:
    from verri.git.backends import command

    _BACKEND = command


if not _BACKEND:
    raise ImportError


def branch() -> str | None:
    """
    The name of the current branch, if available.

    :return: The name of the current branch, `None` if there is none.
    """
    return _BACKEND.branch()


def clean() -> bool:
    """
    Whether the working directory is clean, i.e., no tracked files have been changed.

    :return: `True` if the repository is clean, `False` otherwise.
    """
    return _BACKEND.clean()


def commit_ts(ref: str = 'HEAD') -> dt.datetime:
    """
    The commit date of *ref*, in UTC.

    :param ref: The ref to get the commit date of (defaults to `HEAD`).
    :return: The commit date in UTC, timezone-aware.
    """
    return _BACKEND.commit_ts(ref)


def num_commits_since(ts: dt.datetime) -> int:
    """
    The number of first parent commits since *ts*.

    :param ts: The point in time to count the number of commits since.
    :return: The number of first parent commits since *ts*.
    :raise RepositoryTooShallow: If the repository is a shallow clone and the commit count is uncertain.
    """
    return _BACKEND.num_commits_since(ts)


def short(ref: str = 'HEAD') -> str:
    """
    A short commit hash of *ref*, truncated to 7 characters.

    :param ref: The ref to shorten (defaults to `HEAD`).
    :return: A 7 character commit hash of *ref*.
    """
    return _BACKEND.short(ref)


def resolve(ref: str = 'HEAD') -> str:
    """
    Resolves *ref* to the commit it points to.

    :param ref: The ref to resolve (defaults to `HEAD`).
    :return: The full commit hash that *ref* points to.
    """
    return _BACKEND.resolve(ref)


__all__ = [
    'branch',
    'clean',
    'commit_ts',
    'num_commits_since',
    'short',
    'resolve',
]
