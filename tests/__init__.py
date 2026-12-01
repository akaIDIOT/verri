import pytest


def identify_repo(repo, *values):
    # a regular pytest param, identified by its first argument
    return pytest.param(repo, *values, id=repo)
