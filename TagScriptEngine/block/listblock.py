from __future__ import annotations

from typing import Optional, Tuple, cast

from ..interface import verb_required_block
from ..interpreter import Context


__all__: Tuple[str, ...] = ("ListBlock", "CycleBlock")


class ListBlock(verb_required_block(True, payload=True)):  # type: ignore
    """
    Returns the element at the given index from a list in the payload.
    The list is split by ``~`` if tildes are present, otherwise by ``,``.
    Uses zero-based indexing. Negative indices count from the end.
    Returns null (empty string) if the index is out of bounds.
    Returns an error message if the parameter is not a valid integer.
    These blocks only function in Tags.

    **Usage:** ``{list(<index>):<list>}``

    **Aliases:** ``None``

    **Payload:** list

    **Parameter:** index (required, integer; negative values supported)

    **Examples:** ::

        {list(3):Pizza~Burger~Pie~Chips~Lasagna}
        # Chips

        {list(0):Apple,Banana,Cherry}
        # Apple

        {list(-1):One,Two,Three}
        # Three

        {list(99):Cake,Pie}
        # (null — index out of bounds)
    """

    ACCEPTED_NAMES: Tuple[str, ...] = ("list",)

    def process(self, ctx: Context) -> Optional[str]:
        try:
            index: int = int(cast(str, ctx.verb.parameter))
        except (TypeError, ValueError):
            return "Error: list index must be an integer."

        payload: str = cast(str, ctx.verb.payload)
        if "~" in payload:
            items = payload.split("~")
        else:
            items = payload.split(",")

        try:
            return items[index]
        except IndexError:
            return None


class CycleBlock(verb_required_block(True, payload=True)):  # type: ignore
    """
    Returns the element at the given index from a list in the payload,
    cycling (wrapping) if the index is out of bounds via modulo arithmetic.
    The list is split by ``~`` if tildes are present, otherwise by ``,``.
    Uses zero-based indexing. Negative indices are also supported.
    Returns an error message if the parameter is not a valid integer.
    These blocks only function in Tags.

    **Usage:** ``{cycle(<index>):<list>}``

    **Aliases:** ``None``

    **Payload:** list

    **Parameter:** index (required, integer; negative values supported)

    **Examples:** ::

        {cycle(13):Cake,Candy,Chips,Cookies,Donut}
        # Cookies  (13 % 5 = 3, zero-based → index 3)

        {cycle(3):0,1,2}
        # 0  (3 % 3 = 0 → first item)

        {cycle(-1):Red,Green,Blue}
        # Blue  (wraps backward)
    """

    ACCEPTED_NAMES: Tuple[str, ...] = ("cycle",)

    def process(self, ctx: Context) -> Optional[str]:
        try:
            index: int = int(cast(str, ctx.verb.parameter))
        except (TypeError, ValueError):
            return "Error: cycle index must be an integer."

        payload: str = cast(str, ctx.verb.payload)
        if "~" in payload:
            items = payload.split("~")
        else:
            items = payload.split(",")

        return items[index % len(items)]
