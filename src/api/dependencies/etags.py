from functools import partial
from typing import Annotated, Callable
import base64
import hashlib
import pickle

from fastapi import Header, Depends, HTTPException
from fastapi.responses import HTMLResponse


# TODO: MOVE TO UTIL
def html_to_etag(body: bytes) -> str:
    """
    Calculate etag using hash on a string
    """
    h = hashlib.new("sha256")
    h.update(body)
    digest = h.digest()
    return base64.b64encode(digest).decode()


def etag_cache_control(body: str, etag: str | None = None) -> HTMLResponse:
    """
    Cache control for etag-get operations

    In case no etag is provided a 200
    If etags match 304-Not modified is
    Otherwise 200
    """
    calc_etag = html_to_etag(body.encode())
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


# TODO: MOVE TO UTIL
def calc_obj_etag(shares_table: object) -> str:
    "Calc etag of any object by pickling it"
    shares_pickle = pickle.dumps(shares_table)
    return html_to_etag(shares_pickle)


def check_mid_air_collision(
    calc_etag: str, recieved_etag: str | None = None
) -> HTTPException | None:
    "Use if_match header to detect potential mid air collision"

    if recieved_etag is None:
        return HTTPException(
            status_code=428, detail="If-Match header required but not present"
        )

    if recieved_etag == calc_etag:
        return

    return HTTPException(
        status_code=412, detail=f"Mid air collision {recieved_etag=}, {calc_etag=}"
    )


HttpErrorChecker = Callable[[str], HTTPException | None]


def mid_air_collision(
    if_match: Annotated[str | None, Header()] = None,
) -> HttpErrorChecker:
    return partial(check_mid_air_collision, recieved_etag=if_match)


CheckMidAirCollision = Annotated[HttpErrorChecker, Depends(mid_air_collision)]
