import asyncio
from services.db import check_db


async def check_dependencies():
    results = await asyncio.gather(
        check_db(),
        return_exceptions=True
    )

    for result in results:
        if isinstance(result, Exception):
            raise result