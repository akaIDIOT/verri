from contextlib import contextmanager, suppress

from verri import dates
from verri.errors import CommandError, NoRepository, RepositoryTooShallow


try:
    from dulwich import porcelain
    from dulwich.errors import NotGitRepository
    from dulwich.repo import Repo

    AVAILABLE = True
except ImportError:
    AVAILABLE = False

@contextmanager
def _repo():
    try:
        yield Repo.discover()
    except NotGitRepository as error:
        raise NoRepository('fatal: not a git repository') from error



def branch(): ...


def clean(): ...

def _rev_parse(repo, ref):
    try:
        # TODO: does not seem to support short refs, though it claims to?
        return porcelain.rev_parse(repo, ref)
    except KeyError as error:
        # TODO: error message
        # TODO: "CommandError" is odd when this was reached without calling a command
        raise CommandError from error

def commit_ts(ref='HEAD'): ...


def num_commits_since(ts): ...


def short(ref='HEAD'): ...


def resolve(ref='HEAD'): ...


AVAILABLE = bool(dulwich)
"""
Value indicating whether this git backend is available (i.e.: dulwich is importable).
"""


__all__ = [
    'AVAILABLE',
    'branch',
    'clean',
    'commit_ts',
    'num_commits_since',
    'short',
    'resolve',
]
