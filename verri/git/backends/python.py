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


def branch():
    with _repo() as repo, suppress(LookupError):
        return porcelain.active_branch(repo).decode('utf-8')

    return None


@contextmanager
def _repo():
    try:
        yield Repo.discover()
    except NotGitRepository as error:
        raise NoRepository('fatal: not a git repository') from error


def clean():
    with _repo() as repo:
        status = porcelain.status(repo, untracked_files='no')
        return not any(status.staged.values()) and not status.unstaged


def commit_ts(ref='HEAD'):
    with _repo() as repo:
        commit = repo[_rev_parse(repo, ref)]
        return dates.from_ts(commit.commit_time)


def _rev_parse(repo, ref):
    try:
        # TODO: does not seem to support short refs, though it claims to?
        return porcelain.rev_parse(repo, ref)
    except KeyError as error:
        # TODO: "CommandError" is odd when this was reached without calling a command
        raise CommandError(ref) from error


def num_commits_since(ts):
    with _repo() as repo:
        commits = list(_follow_first_parent(repo, oldest=ts))

    return len(commits)


def _follow_first_parent(repo, oldest):
    oldest = int(oldest.timestamp())
    shallow = repo.get_shallow()
    sha = repo.head()
    while sha and (commit := repo[sha]) and commit.commit_time >= oldest:
        yield sha

        if sha in shallow:
            # reached a shallow ref before reaching the cutoff point (oldest)
            raise RepositoryTooShallow(sha)
        # follow the first parent for the next iteration, if available
        sha = commit.parents[0] if commit.parents else None


def short(ref='HEAD'):
    if _is_commit(ref):
        return ref[:7]
    else:
        return short(resolve(ref))


# TODO: function is duplicated
def _is_commit(ref):
    try:
        return len(bytes.fromhex(ref)) in {20, 32}
    except ValueError:
        return False


def resolve(ref='HEAD'):
    with _repo() as repo:
        return _rev_parse(repo, ref).decode('utf-8')


__all__ = [
    'AVAILABLE',
    'branch',
    'clean',
    'commit_ts',
    'num_commits_since',
    'short',
    'resolve',
]
