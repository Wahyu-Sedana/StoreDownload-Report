from __future__ import annotations


class DomainError(Exception):
    pass


class DateRangeError(DomainError):
    pass


class NoDataError(DomainError):
    pass


class UpstreamError(DomainError):
    def __init__(self, status_code: int, body: str):
        self.status_code = status_code
        self.body = body
        super().__init__(f"upstream returned {status_code}: {body}")
