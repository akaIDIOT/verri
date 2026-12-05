from subprocess import CalledProcessError
from unittest.mock import patch

import pytest

from tests import identify_repo
from verri.errors import CommandError
from verri.git.backends import command as git_command


@pytest.mark.parametrize(
    ('repo', 'expected_refs'),
    [
        identify_repo('09-new-commit-date.tar.gz', None),
        identify_repo('10-clone-depth-1.tar.gz', {'f5a01947a265449f7da7b6a472a39e2cb1364248'}),
        identify_repo('11-clone-depth-3.tar.gz', {'f586083f8852be4c8bef296bf97c0956f719abbd'}),
    ],
)
def test_shallow_refs(inside_repo, repo, expected_refs):
    with inside_repo(repo):
        assert git_command._shallow_refs() == expected_refs


def test_no_git():
    with patch.object(git_command.subprocess, 'check_output', autospec=True) as check_output:
        check_output.side_effect = FileNotFoundError('/usr/bin/git')
        with pytest.raises(CommandError, match='git'):
            git_command.git('--version')


def test_git_generic_error():
    with patch.object(git_command.subprocess, 'check_output', autospec=True) as check_output:
        error = CalledProcessError(cmd='git --version', returncode=123)
        check_output.side_effect = error
        with pytest.raises(CalledProcessError) as raised:
            git_command.git('--version')

    assert raised.value is error
