from typing import Annotated, Literal

from fastapi import Depends, Request

from ..bootstrap import Container


def resolve(request: Request):
    return request.app.state.services


Services = Annotated[Container, Depends(resolve)]
Language = Literal["en", "zh"]
