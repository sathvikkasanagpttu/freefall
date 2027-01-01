"""Preview the scripted demo without a display, microphone or model credentials."""

from __future__ import annotations

import asyncio
from io import BytesIO

from PIL import Image

from freefall.providers.fake import DEMO_SCRIPT, FakeProvider
from freefall.types import Frame


async def demo_lines():
    """Yield the demo plan against a synthetic frame. Nothing is executed."""
    image = BytesIO()
    Image.new("RGB", (1280, 720), "white").save(image, format="JPEG")
    frame = Frame(image.getvalue(), 1280, 720, 0.0)
    provider = FakeProvider("demo", script=DEMO_SCRIPT)
    async for chunk in provider.stream([], images=[frame]):
        yield chunk


async def main() -> None:
    print("Offline demo preview. Commands are printed only.")
    async for chunk in demo_lines():
        print(chunk, end="", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
