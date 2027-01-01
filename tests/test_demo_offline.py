import asyncio
import importlib.util
from pathlib import Path

from freefall.providers.fake import DEMO_SCRIPT


def test_offline_demo_previews_script():
    path = Path(__file__).resolve().parents[1] / "scripts" / "demo_offline.py"
    spec = importlib.util.spec_from_file_location("demo_offline", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    async def collect():
        return "".join([chunk async for chunk in module.demo_lines()])

    assert asyncio.run(collect()) == DEMO_SCRIPT
