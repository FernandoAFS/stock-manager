from functools import partial
from typing import Annotated, Callable
import base64
import hashlib

from fastapi import Header, Depends
from fastapi.responses import HTMLResponse


def html_to_etag(body: str) -> str:
    """
    Calculate etag using hash on a string
    """
    h = hashlib.new("sha256")
    h.update(body.encode())
    digest = h.digest()
    return base64.b64encode(digest).decode()


def etag_cache_control(body: str, etag: str | None = None) -> HTMLResponse:
    """
    Cache control for etag-get operations

    In case no etag is provided a 200
    If etags match 304-Not modified is
    Otherwise 200
    """
    calc_etag = html_to_etag(body)
    calc_response = HTMLResponse(body, status_code=200, headers={"ETag": calc_etag})
    if etag is None:
        return calc_response
    if calc_etag == etag:
        return HTMLResponse(status_code=304)
    return calc_response


ResponseWrapper = Callable[[str], HTMLResponse]


def if_modified_response(
    if_none_match: Annotated[str | None, Header()] = None,
) -> ResponseWrapper:
    return partial(etag_cache_control, etag=if_none_match)


IfModifiedResponse = Annotated[ResponseWrapper, Depends(if_modified_response)]
