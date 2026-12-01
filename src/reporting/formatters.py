"""Display-only conversions. Analysis data stays numeric and unmodified."""

import math
from urllib.parse import unquote, urlsplit, urlunsplit


# Convert a proportion to percentage points with optional rounding.
def percent(value, precision=1):
    try:
        number = float(value)

        if not math.isfinite(number):
            return 'No Historical Data'

        result = number * 100

        if precision is None:
            return result

        return round(result, precision)

    except (TypeError, ValueError):
        return 'No Historical Data'


# Round a numeric value to the nearest integer.
def integer(value):
    return int(math.floor(float(value) + .5))


# Decode UTF-8 percent escapes while preserving the hyperlink target.
def readable_url(url):
    if not isinstance(url, str):
        return url

    try:
        parts = urlsplit(url)

        return urlunsplit((
            parts.scheme,
            parts.netloc,
            unquote(parts.path),
            unquote(parts.query),
            unquote(parts.fragment),
        ))

    except (ValueError, UnicodeError):
        return url