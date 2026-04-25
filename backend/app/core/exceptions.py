from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette import status


class PharmaflowError(Exception):
    def __init__(self, message: str, code: str = "application_error") -> None:
        self.message = message
        self.code = code
        super().__init__(message)


class UploadValidationError(PharmaflowError):
    pass


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(PharmaflowError)
    async def pharmaflow_exception_handler(
        request: Request, exc: PharmaflowError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": exc.message, "code": exc.code},
        )

    @app.exception_handler(ValidationError)
    async def pydantic_exception_handler(
        request: Request, exc: ValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": exc.errors(), "code": "validation_error"},
        )
