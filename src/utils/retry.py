import asyncio
import logging
from functools import wraps

logger = logging.getLogger(__name__)

def retry_async(tries: int = 3, delay: int = 1, backoff: int = 2, logger=logger):
    """
    Decorator for retrying an async function with exponential backoff.
    """
    def deco_retry(f):
        @wraps(f)
        async def f_retry(*args, **kwargs):
            mtries, mdelay = tries, delay
            while mtries > 1:
                try:
                    return await f(*args, **kwargs)
                except Exception as e:
                    logger.warning(f"Exception: {e}, Retrying in {mdelay} seconds...")
                    await asyncio.sleep(mdelay)
                    mtries -= 1
                    mdelay *= backoff
            return await f(*args, **kwargs) # Last attempt
        return f_retry
    return deco_retry
