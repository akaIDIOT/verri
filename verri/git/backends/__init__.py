import importlib
import os
import warnings
from contextlib import suppress


_KNOWN_BACKENDS = {
    # NB: ordering implies precedence here
    'command': 'verri.git.backends.command',
    'python': 'verri.git.backends.python',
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
            warnings.warn(
                f'WARNING: forced use of unknown git backend "{force}" impossible, falling back to using known backend',
                UserWarning,
                stacklevel=2,
            )

    unavailable = []
    for backend_module in _KNOWN_BACKENDS.values():
        with suppress(ImportError):
            # treat loadable and available as the same
            if (backend := importlib.import_module(backend_module)) and getattr(backend, 'AVAILABLE', False):
                return backend
        unavailable.append(backend_module)

    warnings.warn(
        f'WARNING: none of the following git backends are available: {", ".join(unavailable)}; '
        f'versions requiring git will be unreliable or wrong.',
        RuntimeWarning,
        stacklevel=2,
    )

    # avoid further machinery, import a module that *should* be importable, regardless of availability
    return importlib.import_module('verri.git.backends.command')
