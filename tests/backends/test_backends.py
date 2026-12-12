import builtins
import importlib

import pytest

from tests.backends import unavailable_git_backend
from verri.git import backends
from verri.git.backends import python as pure_python_git_backend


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


def test_import_error_fallback(monkeypatch):
    def dulwich_not_importable(name, *args, **kwargs):
        if name == 'dulwich' or name.startswith('dulwich.'):
            raise ImportError(name)
        # don't break any other imports
        return importlib.__import__(name, *args, **kwargs)

    monkeypatch.setattr(builtins, '__import__', dulwich_not_importable)

    with pytest.raises(ImportError):
        import dulwich  # noqa: F401

    try:
        importlib.reload(pure_python_git_backend)

        # module should have marked itself as being available
        assert not pure_python_git_backend.AVAILABLE
        backend = backends.get_backend(force='python')
        assert not backend.AVAILABLE
    finally:
        monkeypatch.undo()
        importlib.reload(pure_python_git_backend)
        # make sure it's back marked as AVAILABLE for any other tests that might use it
        assert pure_python_git_backend.AVAILABLE
