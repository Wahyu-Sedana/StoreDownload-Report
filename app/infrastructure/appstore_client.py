from __future__ import annotations

import gzip
import io
import time

import jwt
import requests

from app.domain.exceptions import NoDataError, UpstreamError
from app.infrastructure.config import AppStoreConfig

BASE_URL = "https://api.appstoreconnect.apple.com"
AUDIENCE = "appstoreconnect-v1"
TOKEN_TTL = 15 * 60
REQUEST_TIMEOUT = 60


class AppStoreConnectClient:
    def __init__(self, config: AppStoreConfig):
        if not config.key_id:
            raise ValueError("appstore: key_id is required")
        if not config.issuer_id:
            raise ValueError("appstore: issuer_id is required")
        if not config.private_key:
            raise ValueError("appstore: private_key is required")
        self._config = config
        self._session = requests.Session()
        self._token: str | None = None
        self._token_expires_at: float = 0.0

    def _bearer_token(self) -> str:
        now = time.time()
        if self._token and now < self._token_expires_at - 60:
            return self._token

        expires_at = now + TOKEN_TTL
        token = jwt.encode(
            {
                "iss": self._config.issuer_id,
                "iat": int(now),
                "exp": int(expires_at),
                "aud": AUDIENCE,
            },
            self._config.private_key,
            algorithm="ES256",
            headers={"kid": self._config.key_id},
        )
        self._token = token
        self._token_expires_at = expires_at
        return token

    def sales_report(self, report_date: str) -> bytes:
        if not self._config.vendor_number:
            raise ValueError("appstore: vendor_number is required for reports")

        response = self._session.get(
            f"{BASE_URL}/v1/salesReports",
            params={
                "filter[frequency]": "DAILY",
                "filter[reportType]": "SALES",
                "filter[reportSubType]": "SUMMARY",
                "filter[vendorNumber]": self._config.vendor_number,
                "filter[reportDate]": report_date,
            },
            headers={
                "Authorization": f"Bearer {self._bearer_token()}",
                "Accept": "application/a-gzip",
            },
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code == 404:
            raise NoDataError(report_date)
        if response.status_code != 200:
            raise UpstreamError(
                response.status_code,
                response.content[:8192].decode("utf-8", "replace"),
            )

        with gzip.GzipFile(fileobj=io.BytesIO(response.content)) as archive:
            return archive.read()
