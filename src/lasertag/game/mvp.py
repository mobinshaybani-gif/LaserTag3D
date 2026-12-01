"""Transparent MVP scoring helper based on match statistics."""


def calculate_mvp_score(
    *,
    shots_hit: int,
    shots_fired: int,
    deaths: int,
    assists: int = 0,
    rescues: int = 0,
) -> float:
    """Return a provisional score; gameplay weights can be tuned in settings.

    Enemy hits are rewarded, deaths penalized, and assists/rescues rewarded.
    Accuracy is not separately multiplied because hits already represent it.
    """
    values = (shots_hit, shots_fired, deaths, assists, rescues)
    if any(value < 0 for value in values):
        raise ValueError("MVP statistics cannot be negative")
    if shots_hit > shots_fired:
        raise ValueError("shots_hit cannot exceed shots_fired")
    return shots_hit * 10.0 - deaths * 5.0 + assists * 4.0 + rescues * 6.0
