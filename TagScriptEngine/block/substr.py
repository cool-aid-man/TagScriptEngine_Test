from __future__ import annotations

from typing import Optional, Tuple, cast

from ..interface import verb_required_block
from ..interpreter import Context


__all__: Tuple[str, ...] = ("SubstringBlock",)


class SubstringBlock(verb_required_block(True, parameter=True)):  # type: ignore
    """
    The substring block extracts a specific portion of the payload text using ``0``-based indexing.
    It supports both a single starting index and a specific range of characters.

    .. important::
    
        **Behavior:**
        
        - If a single ``index`` is provided, it returns all characters from that position to the end 
          (counting from the start).
        - From ``nth`` -> end.

        - If a range is provided using ``-`` (e.g., ``0-5``), it returns the characters from 
          the ``start`` index to the ``end`` index but **without** including the ``end``th index.

    **Usage:** ``{substr(<start[-end]>):<text>}``

    **Aliases:** ``substring``

    **Payload:** text (to extract from)

    **Parameter:** A single integer for start, or a hyphenated range (``start-end``).

    **Examples:**

    .. code-block:: yaml

        {substr(7):Hello, World!}
        # World!

        {substr(1-4):Hello}
        # ell
        Explanation: 
        # - Skips the first 1 character ("H") and starts at "e".
        # - Stops at index 4 (exclusive), so it doesn't include "o".

        {substr(7-12):Hello, World!}
        # World

        {substr(7):TagScript is powerful}
        # pt is powerful
        
        Explanation:
        # - Skips the first 7 characters ("TagScri") and starts at "pt". 
        # - Indexing: T(0)a(1)g(2)S(3)c(4)r(5)i(6)p(7). So at 7 it starts at pt.

    .. note::
        - The substring block is ``0``-indexed.
        - Negative indices are not supported.

    """

    ACCEPTED_NAMES: Tuple[str, ...] = ("substr", "substring")

    def process(self, ctx: Context) -> Optional[str]:
        try:
            if "-" not in cast(str, ctx.verb.parameter):
                return cast(str, ctx.verb.payload)[int(float(cast(str, ctx.verb.parameter))) :]

            spl = cast(str, ctx.verb.parameter).split("-")
            start = int(float(spl[0]))
            end = int(float(spl[1]))
            return cast(str, ctx.verb.payload)[start:end]
        except Exception:
            return
