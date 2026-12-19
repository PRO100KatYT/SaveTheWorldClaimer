import httpx

LATEST_RELEASE_URL = (
    "https://github.com/PRO100KatYT/SaveTheWorldClaimer/releases/latest"
)


def is_newer_version(latest: str, current: str) -> bool:
    latest_parts = [int(x) for x in latest.lstrip("v").split(".")]
    current_parts = [int(x) for x in current.lstrip("v").split(".")]
    return latest_parts > current_parts


async def check_for_updates(
    current_version: str, verify_ssl: bool = True
) -> str | None:
    try:
        async with httpx.AsyncClient(verify=verify_ssl) as client:
            res = await client.head(LATEST_RELEASE_URL, follow_redirects=False)

        location = res.headers.get("location", "")
        if "/releases/tag/" not in location:
            return None

        latest_version = location.split("/")[-1].lstrip("v")
        if is_newer_version(latest_version, current_version):
            return latest_version
    except Exception:
        pass

    return None
