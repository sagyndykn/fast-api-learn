from fastapi import Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from fastapi.responses import JSONResponse
import logging

from exceptions.app_exceptions import AppException

logger = logging.getLogger(__name__)

async def global_exception_handler(request: Request,exc:Exception) -> JSONResponse:
    logger.error(
        "Unhandled exception on %s %s",
        request.method,
        request.url.path,
        exc_info=exc
    )
    return JSONResponse(
        status_code=500,
        content={
            "status":500,
            "message":"Internal server error",
            "path": request.url.path
        }
    )

async def http_exception_handler(request: Request,exc:HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status":exc.status_code,
            "message":exc.detail,
            "path":request.url.path
        },
        headers=exc.headers
    )

async def validation_exception_handler(request: Request, exc:RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "status":422,
            "message":"Validation failed!",
            "path":request.url.path,
            "errors":[
                {
                    "loc":error["loc"],
                    "msg":error["msg"],
                    "type":error["type"]
                }
                for error in exc.errors()
            ]
        }
    )

async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status":exc.status_code,
            "message":exc.message,
            "path":request.url.path
        },
        headers=exc.headers
    )