from __future__ import annotations

from typing import Optional, Tuple

from ..adapter import StringAdapter
from ..interface import verb_required_block
from ..interpreter import Context


__all__: Tuple[str, ...] = ("AssignmentBlock",)


class AssignmentBlock(verb_required_block(False, parameter=True)):  # type: ignore
    """
    Variables store values for reuse later in a tag.

    **Usage:** ``{=(<name>):<value>}``  
    **Aliases:** ``assign, let, var``  
    **Payload:** value  
    **Parameter:** name  

    **Example:**

    .. code-block:: text

        {=(prefix):!}
        The prefix is `{prefix}`.
        # Output: The prefix is `!`

    .. rubric:: How Argument Parsing Works

    Once assigned, a variable can be **parsed and indexed**.

    .. code-block:: text

        {=(ok):CoolAid loves pizza. Yesterday he ordered a large Pepperoni Feast with - extra cheese, spicy sausage, mushrooms, olives, and jalapenos}

    This stores the entire string as-is.

    --------------------------------------------------

    **Basic Access — `{variable(n)}`**

    - Splits value by **spaces**
    - Uses **1-based indexing**

    .. code-block:: text

        {ok(1)} -> CoolAid
        {ok(2)} -> loves
        {ok(3)} -> pizza.

    --------------------------------------------------

    **Special Index — `{variable(0)}`**

    Returns the **last element**

    .. code-block:: text

        {ok(0)} -> jalapenos

    --------------------------------------------------

    **Negative Indexing**

    Counts from the end:

    .. code-block:: text

        {ok(-1)} -> and
        {ok(-2)} -> olives,
        {ok(-3)} -> mushrooms,

    --------------------------------------------------

    **Range Syntax — `{variable(n+)}`**

    Returns everything from position → end:

    .. code-block:: text

        {ok(-3+)} -> mushrooms, olives, and jalapenos
        {ok(-4+)} -> sausage mushrooms, olives, and jalapenos

    --------------------------------------------------

    **Custom Delimiter — `{variable(index):delimiter}`**

    Changes how the value is split:

    .. code-block:: text

        {ok(2):.} -> splits by '.'
        {ok(2):-} -> splits by '-'

    Example:

    .. code-block:: text

        {ok(2):-}
        -> extra cheese, spicy sausage, mushrooms, olives, and jalapenos

    --------------------------------------------------

    **Nested Parsing**

    Variables can be chained:

    .. code-block:: text

        {=(aa):{ok(2):-}}

    This stores:

        extra cheese, spicy sausage, mushrooms, olives, and jalapenos

    Second-level parsing:

    .. code-block:: text

        {aa(1):,} -> extra cheese
        {aa(2):,} -> spicy sausage
        {aa(4):,} -> olives
        {aa(5):,} -> and jalapenos
    """

    ACCEPTED_NAMES: Tuple[str, ...] = ("=", "assign", "let", "var")

    def process(self, ctx: Context) -> Optional[str]:
        if ctx.verb.parameter is None:
            return None
        ctx.response.variables[ctx.verb.parameter] = StringAdapter(str(ctx.verb.payload))
        return ""
