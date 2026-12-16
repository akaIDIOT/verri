import pytest
import tomlkit
from hatchling.cli.version import version_impl

from verri import tasty


def test_known_flavour(monkeypatch, tmp_path_factory, capsys):
    repo_dir = tmp_path_factory.mktemp('hatchling-project')
    (repo_dir / 'example.py').write_text('# example python file')
    (repo_dir / 'pyproject.toml').write_text(_pyproject_toml())
    monkeypatch.chdir(repo_dir)
    monkeypatch.setattr(tasty, 'pineapple', lambda: '1234.56.78+dev0')

    # NB: this is equivalent to calling `hatchling version` in the temporary project, though calling it from python
    #     allows this test to patch the actual version returned (temporary project has no git) and also trigger code
    #     coverage for the plugin implementation
    version_impl(called_by_app=False, force=False, desired_version=None)

    # version_impl will have printed the 'current' version for the project to stdout
    captured = capsys.readouterr()
    assert captured.out.startswith('1234.56.78+dev0')


def _pyproject_toml(flavour='pineapple', flavor=None):
    version_spec = {'source': 'verri', 'flavour': flavour}
    if flavor:
        version_spec = {'source': 'verri', 'flavor': flavor}

    return tomlkit.dumps(
        {
            'project': {'name': 'example', 'dynamic': ['version']},
            'tool': {'hatch': {'version': version_spec}},
        }
    )


def test_flavor_fallback(monkeypatch, tmp_path_factory, capsys):
    repo_dir = tmp_path_factory.mktemp('hatchling-project')
    (repo_dir / 'example.py').write_text('# example python file')
    (repo_dir / 'pyproject.toml').write_text(_pyproject_toml(flavor='strawberry'))
    monkeypatch.chdir(repo_dir)
    monkeypatch.setattr(tasty, 'strawberry', lambda: '1002.34.56')

    version_impl(called_by_app=False, force=False, desired_version=None)

    captured = capsys.readouterr()
    assert captured.out.startswith('1002.34.56')


def test_no_flavour(monkeypatch, tmp_path_factory):
    repo_dir = tmp_path_factory.mktemp('hatchling-project')
    (repo_dir / 'example.py').write_text('# example python file')
    (repo_dir / 'pyproject.toml').write_text(_pyproject_toml(flavour='nectarine'))
    monkeypatch.chdir(repo_dir)

    with pytest.raises(ValueError, match='no such verri flavour: nectarine'):
        version_impl(called_by_app=False, force=False, desired_version=None)
