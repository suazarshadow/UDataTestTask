from urllib.parse import urlsplit, urlunsplit


def normalize_vehicle_url(url: str) -> str:
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))