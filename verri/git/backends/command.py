import shutil
import subprocess
from pathlib import Path

from verri import dates
from verri.errors import CommandError, NoRepository, RepositoryTooShallow


def commit_ts(ref='HEAD'):
    commit = resolve(ref)
    return dates.from_ts(int(git('show', '--quiet', '--format=%cd', '--date=unix', commit)))


def resolve(ref='HEAD'):
    return git('rev-parse', ref)


def git(*args):  # noqa: SMP403 (not part of the public api, name kept to make call sites more readable)
    """
    Runs the `git` command line, returning its output.

    :param args: The arguments to pass on to the `git` command line.
    :return: The output of the `git` command line.
    :raise NoRepository: The working directory is not a git repository.
    :raise CommandError: The `git` command has failed with a fatal git error.
    :raise subprocess.CalledProcessError: The `git` command failed for another reason.
    """
    try:
        return subprocess.check_output(('git', *args), stderr=subprocess.PIPE, text=True).strip()
    except FileNotFoundError as error:
        raise CommandError('git') from error
    except subprocess.CalledProcessError as error:
        message = error.stderr.strip() if error.stderr else None
        if error.returncode == 128 and message:
            # 128 signals a fatal error from git
            if 'not a git repository' in message:
                raise NoRepository(message) from error
            raise CommandError(message) from error
        # git might have failed for another reason, continue original error
        raise


def num_commits_since(ts):
    commits = git('log', '--first-parent', f'--since={int(ts.timestamp())}', '--format=%H', '--date=unix').splitlines(
        keepends=False
    )

    if commits and (shallow := _shallow_refs()) and commits[-1] in shallow:
        # oldest commit that is included with the --since filter is shallow, unable to check whether there *should* be
        # more commits that would match the --since filter, refuse an unclear commit count
        raise RepositoryTooShallow(commits[-1])

    return len(commits)


def _shallow_refs():
    """
    The commit hashes at which the repository is shallow.

    :return: The commit hashes at which the repository is shallow, `None` if the repository is not shallow.
    """
    git_dir = git('rev-parse', '--git-dir')
    if (shallow := Path(git_dir) / 'shallow').exists():
        # .git/shallow exists, listing refs that are treated as shallow
        return set(shallow.read_text().splitlines(keepends=False))
    else:
        return None


def clean():
    return not git('status', '--porcelain', '--untracked-files=no')


def branch():
    return git('branch', '--show-current') or None


def short(ref='HEAD'):
    if _is_commit(ref):
        return ref[:7]
    else:
        return short(resolve(ref))


def _is_commit(ref):
    """
    Whether *ref* is a full commit hash.
    """
    try:
        return len(bytes.fromhex(ref)) in {20, 32}
    except ValueError:
        return False


AVAILABLE = bool(shutil.which('git'))
"""
Value indicating whether this git backend is available (i.e.: the Python runtime indicates that a `git` command is 
available).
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
