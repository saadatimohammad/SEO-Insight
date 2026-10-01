"""Display-only conversions. Analysis data stays numeric and unmodified."""
import math
from urllib.parse import unquote, urlsplit, urlunsplit


def percent(value):
    try:
        number = float(value)
        return round(number * 100, 1) if math.isfinite(number) else 'No Historical Data'
    except (TypeError, ValueError):
        return 'No Historical Data'


def integer(value):
    return int(math.floor(float(value) + .5))


def readable_url(url):
    """Decode UTF-8 percent escapes only for display; preserve the hyperlink target."""
    if not isinstance(url, str):
        return url
    try:
        parts = urlsplit(url)
        return urlunsplit((parts.scheme, parts.netloc, unquote(parts.path),
                           unquote(parts.query), unquote(parts.fragment)))
    except (ValueError, UnicodeError):
        return url
