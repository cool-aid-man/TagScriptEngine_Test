from __future__ import annotations

from typing import Optional, Tuple, cast

from ..interface import verb_required_block
from ..interpreter import Context


__all__: Tuple[str, ...] = ("OrdinalBlock",)


class OrdinalBlock(verb_required_block(True, parameter=True)):  # type: ignore
    """
    Returns the given number with its correct English ordinal suffix
    (``st``, ``nd``, ``rd``, or ``th``).

    **Usage:** ``{ord:<number>}``

    **Aliases:** ``ordinal``

    **Payload:** ``None``

    **Parameter:** number (required, integer)

    **Examples:** ::

        {ord:101}
        # 101st

        {ord:22}
        # 22nd

        {ord:3}
        # 3rd

        {ord:456}
        # 456th
    """

    ACCEPTED_NAMES: Tuple[str, ...] = ("ord", "ordinal")

    def process(self, ctx: Context) -> Optional[str]:
        try:
            n: int = int(cast(str, ctx.verb.parameter))
        except (TypeError, ValueError):
            return None

        abs_n: int = abs(n)
        if 11 <= (abs_n % 100) <= 13:
            suffix = "th"
        else:
            suffix = {1: "st", 2: "nd", 3: "rd"}.get(abs_n % 10, "th")

        return f"{n}{suffix}"
