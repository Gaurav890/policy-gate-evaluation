"""Load a verified native simulator subset without model-running entry points."""
import hashlib
import importlib.machinery
import json
import os
from pathlib import Path
import socket
import sys
import types


def initialize(repo):
    repo = Path(repo).resolve()
    directory = repo / "validation"
    vendor = directory / "vendor"
    manifest = json.loads((directory / "vendor_manifest.json").read_text())
    for source, expected in manifest["sha256"].items():
        path = vendor / Path(source).relative_to("src")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError("Vendored source checksum mismatch: " + source)
    if hashlib.sha256((vendor / "LICENSE-tau2").read_bytes()).hexdigest() != manifest["license_sha256"]:
        raise ValueError("Vendored license checksum mismatch")

    def disabled(*args, **kwargs):
        raise RuntimeError("Network access is disabled during native replay")

    socket.socket.connect = disabled
    socket.socket.connect_ex = disabled
    socket.create_connection = disabled
    socket.getaddrinfo = disabled
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"
    os.environ["TAU2_DATA_DIR"] = str(repo / "groundwork/benchmark-source/data")
    sys.dont_write_bytecode = True
    # The upstream initializer imports runners and remote model clients. A
    # namespace limits imports to the unmodified native modules in the manifest.
    if any(name == "tau2" or name.startswith("tau2.") for name in sys.modules):
        raise RuntimeError("Initialize native replay before importing any tau2 module")
    package = types.ModuleType("tau2")
    package.__path__ = [str(vendor / "tau2")]
    package.__package__ = "tau2"
    package.__spec__ = importlib.machinery.ModuleSpec("tau2", loader=None, is_package=True)
    package.__spec__.submodule_search_locations = package.__path__
    sys.modules["tau2"] = package
    from loguru import logger
    logger.remove()

