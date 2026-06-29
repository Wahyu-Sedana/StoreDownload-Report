from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppStoreConfig:
    key_id: str
    issuer_id: str
    vendor_number: str
    private_key: str


def load_config() -> AppStoreConfig:
    key_path = os.getenv("ASC_KEY_PATH") or "AuthKey_Z4N5YXP25D.p8"
    with open(key_path, "r", encoding="utf-8") as handle:
        private_key = handle.read()

    return AppStoreConfig(
        key_id=os.getenv("ASC_KEY_ID") or "Z4N5YXP25D",
        issuer_id=os.getenv("ASC_ISSUER_ID", ""),
        vendor_number=os.getenv("ASC_VENDOR_NUMBER", ""),
        private_key=private_key,
    )
