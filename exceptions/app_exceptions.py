class AppException(Exception):
    def __init__(
        self, message: str, status_code: int, headers: dict[str, str] | None = None
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.headers = headers


class NotFoundException(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message, 404)


class AccessDeniedException(AppException):
    def __init__(self, message: str = "Access denied") -> None:
        super().__init__(message, 403)


class UnauthorizedException(AppException):
    def __init__(self, message: str, headers: dict[str, str] | None = None) -> None:
        super().__init__(message, 401, headers)


class ConflictException(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message, 409)
