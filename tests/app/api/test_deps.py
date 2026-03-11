import pytest

from app.api.deps import get_db


@pytest.mark.asyncio
async def test_get_db():
    gen = get_db()
    db = await gen.__anext__()

    assert db is not None
    await gen.aclose()
