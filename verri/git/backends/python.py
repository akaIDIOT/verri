try:
    import dulwich
except ImportError:
    dulwich = None


def branch(): ...


def clean(): ...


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
