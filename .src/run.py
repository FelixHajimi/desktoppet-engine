import importlib
import os
import sys
import types

package = types.ModuleType("desktoppet")
package.__path__ = [os.path.dirname(os.path.abspath(__file__))]
package.__package__ = "desktoppet"
sys.modules["desktoppet"] = package

importlib.import_module("desktoppet.app")
