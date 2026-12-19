import httpx
from datetime import datetime, timezone
from json import JSONDecodeError
import utils

EPIC_OAUTH_BASIC_TOKEN = "basic M2Y2OWU1NmM3NjQ5NDkyYzhjYzI5ZjFhZjA4YThhMTI6YjUxZWU5Y2IxMjIzNGY1MGE2OWVmYTY3ZWY1MzgxMmU="


class EpicAPI:
    def __init__(self, verify_ssl: bool = True):
        self.session = httpx.AsyncClient(verify=verify_ssl)
        self._catalog = {"expiration": "2021-11-08T19:34:00.000Z"}

    def reset_headers(self) -> None:
        self.session.headers.pop("Authorization", None)
        self.session.headers.pop("X-EpicGames-ProfileRevisions", None)

    def set_access_token(self, access_token: str) -> None:
        self.session.headers.update({"Authorization": f"bearer {access_token}"})

    async def request(self, method: str, *args, **kwargs):
        try:
            req = await self.session.request(method, *args, **kwargs)
            res = req.json()
            if "errorMessage" in res:
                raise ValueError(res["errorMessage"])
            return res
        except JSONDecodeError:
            raise ValueError("Failed to decode json from response.")
        except httpx.RequestError:
            raise ValueError("Failed to communicate with Epic Games servers.")

    async def post(self, *args, **kwargs) -> dict:
        return await self.request("post", *args, **kwargs)

    async def get(self, *args, **kwargs) -> dict:
        return await self.request("get", *args, **kwargs)

    async def get_catalog(self) -> dict:
        if utils.is_past_iso_date(self._catalog["expiration"]):
            self._catalog = await self.get(
                "https://fngw-mcp-gc-livefn.ol.epicgames.com/fortnite/api/storefront/v2/catalog"
            )

        return self._catalog


class AuthAPI:
    def __init__(self, epic_api: EpicAPI):
        self.epic = epic_api

    async def get_token_by_code(self, auth_code: str) -> dict:
        req_headers = {"Authorization": EPIC_OAUTH_BASIC_TOKEN}

        json_body = {
            "grant_type": "authorization_code",
            "code": auth_code,
        }

        response = await self.epic.post(
            "https://account-public-service-prod.ol.epicgames.com/account/api/oauth/token",
            headers=req_headers,
            data=json_body,
        )
        return response

    async def get_token_by_device(
        self, account_id: str, device_id: str, secret: str
    ) -> dict:
        req_headers = {"Authorization": EPIC_OAUTH_BASIC_TOKEN}

        json_body = {
            "grant_type": "device_auth",
            "device_id": device_id,
            "account_id": account_id,
            "secret": secret,
            "token_type": "eg1",
        }

        response = await self.epic.post(
            "https://account-public-service-prod.ol.epicgames.com/account/api/oauth/token",
            headers=req_headers,
            data=json_body,
        )
        return response

    async def get_device_auth(self, account_id: str) -> dict:
        response = await self.epic.post(
            f"https://account-public-service-prod.ol.epicgames.com/account/api/public/account/{account_id}/deviceAuth",
            data={},
        )
        return response


class McpAPI:
    def __init__(self, account_id: str, epic_api: EpicAPI):
        self.account_id = account_id
        self.epic = epic_api

    async def client_request(
        self,
        operation: str,
        profile_id: str,
        rvn: int = -1,
        json_body: dict | None = None,
    ) -> dict:
        if profile_id not in (
            "athena",
            "campaign",
            "collection_book_people0",
            "collection_book_schematics0",
            "collections",
            "common_core",
            "common_public",
            "creative",
            "metadata",
            "outpost0",
            "recycle_bin",
            "theater0",
            "theater1",
            "theater2",
        ):
            raise ValueError(f"{profile_id} is not a valid profile.")

        if json_body is None:
            json_body = {}

        return await self.epic.post(
            f"https://mcp-gc.live.fngw.ol.epicgames.com/fortnite/api/game/v2/profile/{self.account_id}/client/{operation}",
            json=json_body,
            params={"profileId": profile_id, "rvn": rvn},
        )

    async def public_request(self, account_id: str, profile_id: str) -> dict:
        if profile_id not in ("campaign", "common_public"):
            raise ValueError(
                f"{profile_id} profile is not allowed for public profile requests."
            )

        return await self.epic.post(
            f"https://mcp-gc.live.fngw.ol.epicgames.com/fortnite/api/game/v2/profile/{account_id}/public/QueryPublicProfile",
            json={},
            params={"profileId": profile_id},
        )
