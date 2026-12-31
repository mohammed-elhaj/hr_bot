"""Load the tool modules straight from their files.

tools/__init__.py imports the RAG tool, which pulls in LangChain and needs API
keys. The vacation and ticket tools only need pandas, so the tests load those
modules directly and run without any keys or LLM packages.
"""
import importlib.util
from pathlib import Path

import pytest

TOOLS_DIR = Path(__file__).resolve().parent.parent / "tools"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS_DIR / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def ticket_tool_module():
    return _load("ticket_tool")


@pytest.fixture
def vacation_tool_module():
    return _load("vacation_tool")


@pytest.fixture
def support_ticket_tool_module():
    return _load("support_ticket_tool")
