class AppError(Exception):
    """Only explicitly safe messages may cross the HTTP boundary."""

    def __init__(self, status: int, code: str, message: str):
        self.status, self.code, self.message = status, code, message
        super().__init__(code)
