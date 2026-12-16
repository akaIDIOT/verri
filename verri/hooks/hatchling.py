from hatchling.plugin import hookimpl
from hatchling.version.source.plugin.interface import VersionSourceInterface

from verri import tasty


@hookimpl
def hatch_register_version_source():
    return VerriTasty


class VerriTasty(VersionSourceInterface):
    # value to match "tool.hatch.version.source"
    PLUGIN_NAME = 'verri'

    def get_version_data(self):
        # retrieve the configured flavour under "tool.hatch.version.flavour"
        # (allow falling back to English (Simplified))
        flavour = self.config.get('flavour') or self.config.get('flavor')
        if flavour not in tasty.__all__:
            raise ValueError(f'no such verri flavour: {flavour}')

        flavour = getattr(tasty, flavour)
        # hand the actual version flavour to hatchling
        return {'version': flavour()}
