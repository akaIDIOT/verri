import datetime as dt
from contextlib import nullcontext

import pytest

from tests import identify_repo
from verri import dates, git
from verri.errors import CommandError, NoRepository, RepositoryTooShallow


def test_commit_ts(inside_repo):
    with inside_repo('06-merge-feature-branch.tar.gz'):
        ts = dt.datetime(2026, 4, 27, 16, 45, 56, tzinfo=dt.UTC)
        assert git.commit_ts('HEAD') == git.commit_ts('main') == git.commit_ts('f586083') == ts


@pytest.mark.parametrize(
    ('repo', 'expected_feedback', 'num_commits'),
    [
        identify_repo('02-initial-commit.tar.gz', nullcontext(), 1),
        identify_repo('03-two-commits.tar.gz', nullcontext(), 2),
        # commits on the current branch count as normal
        identify_repo('04-feature-branch.tar.gz', nullcontext(), 3),
        identify_repo('05-feature-branch-two-commits.tar.gz', nullcontext(), 4),
        # commits are counted along the 'first-parent' path; commits on main in this case
        identify_repo('06-merge-feature-branch.tar.gz', nullcontext(), 3),
        # whether the repository is clean does not matter when counting commits
        identify_repo('07-dirty.tar.gz', nullcontext(), 3),
        # author date should not matter, commit was made on the same day
        identify_repo('08-authored-2001.tar.gz', nullcontext(), 4),
        identify_repo('09-new-commit-date.tar.gz', nullcontext(), 1),
        # clone depth 1 will report the single commit on that day as shallow, should raise
        identify_repo('10-clone-depth-1.tar.gz', pytest.raises(RepositoryTooShallow, match='f5a0194'), None),
        # still shallow, but the only commit on the commit date is not shallow, should be fine
        identify_repo('11-clone-depth-3.tar.gz', nullcontext(), 1),
        # detached head state, but the same HEAD as state for 08
        identify_repo('12-detached-head.tar.gz', nullcontext(), 4),
    ],
)
def test_num_commits_since(inside_repo, repo, expected_feedback, num_commits):
    with inside_repo(repo), expected_feedback:
        commit_day = dates.midnight(git.commit_ts())
        assert git.num_commits_since(commit_day) == num_commits


def test_clean(inside_repo):
    with inside_repo('06-merge-feature-branch.tar.gz'):
        assert git.clean()
    with inside_repo('07-dirty.tar.gz'):
        assert not git.clean()


@pytest.mark.parametrize(
    ('repo', 'branch'),
    [
        identify_repo('02-initial-commit.tar.gz', 'main'),
        identify_repo('04-feature-branch.tar.gz', 'feature/branch'),
        identify_repo('06-merge-feature-branch.tar.gz', 'main'),
        identify_repo('07-dirty.tar.gz', 'main'),
        identify_repo('12-detached-head.tar.gz', None),
    ],
)
def test_branch(inside_repo, repo, branch):
    with inside_repo(repo):
        assert git.branch() == branch


@pytest.mark.parametrize(
    ('repo', 'expected_feedback', 'commit'),
    [
        identify_repo('00-no-repository.tar.gz', pytest.raises(NoRepository, match='not a git repository'), None),
        identify_repo('01-init-no-commits.tar.gz', pytest.raises(CommandError), None),  # TODO: should match a message
        identify_repo('02-initial-commit.tar.gz', nullcontext(), '2de5e2d'),
        identify_repo('04-feature-branch.tar.gz', nullcontext(), 'd1a9df9'),
        identify_repo('07-dirty.tar.gz', nullcontext(), 'f586083'),
        identify_repo('12-detached-head.tar.gz', nullcontext(), '8ffcba0'),
    ],
)
def test_resolve_short(inside_repo, repo, expected_feedback, commit):
    with inside_repo(repo), expected_feedback:
        assert git.resolve('HEAD').startswith(commit)
        assert git.short() == commit
