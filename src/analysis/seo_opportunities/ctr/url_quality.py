"""Independent, conservative URL validation and canonical-key preparation.

Canonical keys are *diagnostic only*: never sum metrics across URL variants
without site-specific verification that the exports are disjoint.
"""
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
import pandas as pd

TRACKING_KEYS = frozenset({'gclid', 'fbclid', 'msclkid', 'yclid', 'gbraid', 'wbraid'})

@dataclass(frozen=True)
class URLPolicy:
    preserve_hash_routes: bool = False
    canonical_host: str | None = None
    normalize_www: bool = False
    normalize_scheme: bool = False
    normalize_trailing_slash: bool = False
    lowercase_path: bool = False  # Unsafe for case-sensitive servers by default.
    strip_tracking_params: bool = False


def inspect_url(value, policy=URLPolicy()):
    """Return (canonical_key, rejection_reason). Never alter source metrics."""
    if not isinstance(value, str) or not value.strip():
        return None, 'missing_url'
    value = value.strip()
    try:
        parsed = urlsplit(value)
        if parsed.scheme.lower() not in ('http', 'https') or not parsed.hostname:
            return None, 'invalid_url'
        if parsed.username or parsed.password:
            return None, 'invalid_url'
        hostname = parsed.hostname.lower().rstrip('.')
        if policy.canonical_host and hostname not in {
            policy.canonical_host.lower().removeprefix('www.'),
            'www.' + policy.canonical_host.lower().removeprefix('www.')
        }:
            return None, 'outside_site'
        if parsed.fragment and not (policy.preserve_hash_routes and parsed.fragment.startswith('/')):
            return None, 'fragment_url'
        if policy.normalize_www:
            hostname = hostname.removeprefix('www.')
        scheme = 'https' if policy.normalize_scheme else parsed.scheme.lower()
        port = parsed.port
        if port and not ((scheme == 'https' and port == 443) or (scheme == 'http' and port == 80)):
            hostname += ':' + str(port)
        path = parsed.path or '/'
        if policy.lowercase_path:
            path = path.lower()
        if policy.normalize_trailing_slash and path != '/':
            path = path.rstrip('/')
        query = parsed.query
        if policy.strip_tracking_params:
            query = urlencode([(k, v) for k, v in parse_qsl(query, keep_blank_values=True)
                               if not k.lower().startswith('utm_') and k.lower() not in TRACKING_KEYS])
        fragment = parsed.fragment if policy.preserve_hash_routes else ''
        return urlunsplit((scheme, hostname, path, query, fragment)), None
    except (ValueError, TypeError):
        return None, 'invalid_url'


def filter_urls(frame, url_column='landing_page', policy=URLPolicy()):
    """Filter bad URLs without changing or aggregating any retained rows.

    Returns (clean_frame, audit_dict). Canonical collisions are reported only.
    """
    inspected = frame[url_column].map(lambda u: inspect_url(u, policy))
    reasons = inspected.map(lambda item: item[1])
    keys = inspected.map(lambda item: item[0])
    kept = frame.loc[reasons.isna()].copy()
    audit = {'input_rows': int(len(frame)), 'retained_rows': int(len(kept)),
             'excluded_by_reason': reasons.dropna().value_counts().to_dict(),
             'canonical_key_collisions': int(pd.DataFrame({'key': keys, 'raw': frame[url_column]})
                .loc[reasons.isna()].drop_duplicates().duplicated('key').sum())}
    return kept, audit
