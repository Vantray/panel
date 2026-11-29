import glob
import importlib.util
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec
from os.path import basename, dirname, join

modules = glob.glob(join(dirname(__file__), "*.py"))

for file in modules:
    name = basename(file).replace(".py", "")
    if name.startswith("_"):
        continue

    spec = importlib.util.spec_from_file_location(name, file)
    assert spec and spec.loader  # file-based specs always have both
    spec.loader.exec_module(module_from_spec(spec))
