import pytest

from tests.backends import unavailable_git_backend
from verri.git import backends


def test_load_backend():
    backend = backends.get_backend()
    forced = backends.get_backend(force='command')

    assert backend.__name__ == forced.__name__ == 'verri.git.backends.command'
    assert backend.AVAILABLE and forced.AVAILABLE


def test_load_no_known_backends(monkeypatch):
    monkeypatch.setattr(backends, '_KNOWN_BACKENDS', {})

    with pytest.warns(RuntimeWarning, match='none of the following git backends are available'):
        backend = backends.get_backend()

    assert backend.__name__ == 'verri.git.backends.command'


def test_load_known_backends_unavailable(monkeypatch):
    monkeypatch.setattr(backends, '_KNOWN_BACKENDS', {'none': '_existent', 'test': unavailable_git_backend.__name__})

    with pytest.warns(RuntimeWarning, match=f'available: _existent, {unavailable_git_backend.__name__}'):
        backend = backends.get_backend()

    assert backend.__name__ == 'verri.git.backends.command'


def test_force_load_unavailable_backend(monkeypatch):
    monkeypatch.setattr(backends, '_KNOWN_BACKENDS', {'test': unavailable_git_backend.__name__})

    backend = backends.get_backend(force='test')

    assert backend.__name__ == unavailable_git_backend.__name__
    assert not backend.AVAILABLE


def test_force_load_unknown_backend(monkeypatch):
    with pytest.warns(UserWarning, match='forced use of unknown git backend'):
        backend = backends.get_backend(force='unknown')

    assert backend and backend.__name__ == 'verri.git.backends.command'
