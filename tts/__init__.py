import sys
import warnings
import importlib.abc
import importlib.util

warnings.warn("The 'tts' package is deprecated. Please import from 'nexus_tts' instead.", DeprecationWarning, stacklevel=2)

class TTSDeprecationImporter(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname == "tts" or fullname.startswith("tts."):
            nexus_name = fullname.replace("tts", "nexus_tts", 1)
            
            # Find the actual spec for nexus_tts
            try:
                spec = importlib.util.find_spec(nexus_name)
                if spec is None:
                    return None
                
                # We need a custom loader that registers under the old name
                class RedirectLoader(importlib.abc.Loader):
                    def exec_module(self, module):
                        # The actual module execution is handled by importing the real one
                        pass
                        
                    def create_module(self, spec):
                        # Import the real module and return it
                        real_module = importlib.import_module(nexus_name)
                        sys.modules[fullname] = real_module
                        return real_module
                
                spec.loader = RedirectLoader()
                spec.name = fullname
                return spec
            except ImportError:
                return None
        return None

# Install the hook
if not any(isinstance(finder, TTSDeprecationImporter) for finder in sys.meta_path):
    sys.meta_path.insert(0, TTSDeprecationImporter())

from nexus_tts import *
