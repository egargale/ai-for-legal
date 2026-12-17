"""Delegate dependency activation to Zwork's product-owned local DOCX runtime."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from typing import Iterable


def ensure_dependencies(module_names: Iterable[str]) -> None:
    runtime_root = os.environ.get("ZWORK_LOCAL_DOCX_RUNTIME_ROOT")
    if not runtime_root:
        raise RuntimeError("Zwork local DOCX runtime is unavailable")
    loader_path = Path(runtime_root) / "python" / "local_docx_runtime.py"
    spec = importlib.util.spec_from_file_location("_zwork_local_docx_runtime", loader_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Zwork local DOCX runtime module is unavailable: {loader_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    ensure = getattr(module, "ensure_dependencies", None)
    if not callable(ensure):
        raise RuntimeError("Zwork local DOCX runtime contract is invalid")
    ensure(module_names)
