import math

# Published SISTRIX mobile organic CTR study; position 1 through 10 (2020 study).
SISTRIX_MOBILE_CTR = (0.285, 0.157, 0.110, 0.080, 0.072, 0.051, 0.040, 0.032, 0.028, 0.025)
SOURCE_URL = "https://www.sistrix.com/blog/why-almost-everything-you-knew-about-google-ctr-is-no-longer-valid/"


# Interpolate published rank-level CTR for an average position within positions 1 to 10.
def seo_benchmark_ctr(position):
    try:
        value = float(position)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(value) or not 1 <= value <= 10:
        return None
    lower = int(math.floor(value))
    if lower == 10:
        return SISTRIX_MOBILE_CTR[9]
    fraction = value - lower
    return SISTRIX_MOBILE_CTR[lower - 1] * (1 - fraction) + SISTRIX_MOBILE_CTR[lower] * fraction
