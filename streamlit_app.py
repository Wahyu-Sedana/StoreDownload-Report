from __future__ import annotations

from dotenv import load_dotenv

from app.application.trends_service import TrendsService
from app.infrastructure.appstore_client import AppStoreConnectClient
from app.infrastructure.config import load_config
from app.infrastructure.sales_repository import AppStoreSalesRepository
from app.presentation.dashboard import render

load_dotenv()


def build_service() -> TrendsService:
    client = AppStoreConnectClient(load_config())
    repository = AppStoreSalesRepository(client)
    return TrendsService(repository)


def main() -> None:
    render(build_service())


main()
