class ApplicationError(Exception):
    status_code = 500
    error_code = "application_error"

    def __init__(self, message: str = "An application error occurred") -> None:
        self.message = message
        super().__init__(message)


class ValidationApplicationError(ApplicationError):
    status_code = 422
    error_code = "validation_error"
