import importlib
import os
from contextlib import suppress


_KNOWN_BACKENDS = {
    # NB: ordering implies precedence here
    'command': 'verri.git.backends.command',
}


def get_backend(force=None):
    """
    Loads a forced or available git backend for `verri.git` to use.

    :return: a module that's usable as a verri git backend.
    :raise ImportError: when forced to load an unknown backend, or no known backend is available.
    """
    if force or (force := os.environ.get('VERRI_FORCE_GIT_BACKEND', None)):
        if backend := _KNOWN_BACKENDS.get(force):
            # omit availability check when forced to use a particular backend
            return importlib.import_module(backend)
        else:
            raise ImportError  # TODO: error / error message

    for backend in _KNOWN_BACKENDS.values():
        with suppress(ImportError):
            # treat loadable and available as the same
            if (backend := importlib.import_module(backend)) and getattr(backend, 'AVAILABLE', False):
                return backend

    raise ImportError  # TODO: error / error message
