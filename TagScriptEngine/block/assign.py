from __future__ import annotations

from typing import Optional, Tuple

from ..adapter import StringAdapter
from ..interface import verb_required_block
from ..interpreter import Context


__all__: Tuple[str, ...] = ("AssignmentBlock",)


class AssignmentBlock(verb_required_block(False, parameter=True)):  # type: ignore
    """
    Variables are useful for storing a value and referencing it later in a tag.
    Variables can be referenced using brackets as any other block.

    .. note::
        - Variables are not parsed by default. You must use the ``parse`` method to parse a variable.
        - They are one of the most versatile and powerful features of TagScript.
        - By default, a tag cannot store data between invocations. This is where ``variables`` come in.
        - They are the only way to **store** data. And later **retrieve** it within the same invocation.

    **Usage:** ``{=(<name>):<value>}``

    **Aliases:** ``assign, let, var``

    **Payload:** value

    **Parameter:** name

    **Examples:**
    
    .. code-block:: yaml

        {=(message1):Hi there! How are you?}
        {=(message2):It's a beautiful day today!}
        {=(message3):Did you know that TagScript is a powerful tool?}

        Now, call the variables by their names:
        {message1} # Hi there! How are you?
        {message2} # It's a beautiful day today!
        {message3} # Did you know that TagScript is a powerful tool?
        
        More example:
        {=(prefix):!}
        The prefix here is `{prefix}`.
        # The prefix here is `!`.

        {assign(day):Monday}
        {if({day}==Wednesday):It's Wednesday my dudes!|The day is {day}.}
        # The day is Monday.

    .. caution::
        - You can name variables with **anything** ``except`` existing block names or aliases.
        - They will ``not`` reference the value, if the name is the same as an existing block name or alias.
    
    ----
    
    .. important:: How Argument Parsing Works - In Detail

    - A variable is essentially a string that can be treated as a sequence of elements (words, numbers, etc.) when accessed.
      These **elements** are split using ``delimiters`` (spaces by default) and are indexed sequentially starting from ``1``.
    - A delimiter is a sequence of one or more characters that are used to split a string into a sequence of elements.
    - Once a variable is assigned, its value can be referenced and ``parsed`` (split and indexed)
      to extract ``specific`` parts. Let's take a look at **how** it works.
    
    ----
    
    - **Basic Token Access**
      - Example:
        "CoolAid loves pizza. Yesterday he ordered a large Pepperoni Feast with - 
        extra cheese, spicy sausage, mushrooms, olives, and jalapenos"
      - So, our ``argument`` or ``arg`` in short, is:

    .. code-block:: yaml

        {=(arg):CoolAid loves pizza. Yesterday he ordered a large Pepperoni Feast with - 
        extra cheese, spicy sausage, mushrooms, olives, and jalapenos}

    - Since, the default delimiter is ``space``, so you can access the ``each element`` as follows:
    
    a

    +================+=====================+
    |  Name          | Value               |
    +================+=====================+
    | ``arg(1)``     | ``CoolAid``         |
    +----------------+---------------------+
    | ``arg(2)``     | ``loves``           |
    +----------------+---------------------+
    | ``arg(3)``     | ``pizza.``          |
    +----------------+---------------------+
    | ``arg(4)``     | ``Yesterday``       |
    +----------------+---------------------+
    | ``arg(5)``     | ``he``              |
    +----------------+---------------------+
    | ``arg(6)``     | ``ordered``         |
    +----------------+---------------------+
    | ``arg(7)``     | ``a``               |
    +----------------+---------------------+
    | ``arg(8)``     | ``large``           |
    +----------------+---------------------+
    | ``arg(9)``     | ``Pepperoni``       |
    +----------------+---------------------+
    | ``arg(10)``    | ``Feast``           |
    +----------------+---------------------+
    | ``arg(11)``    | ``with``            |
    +----------------+---------------------+
    | ``arg(12)``    | ``-``               |
    +----------------+---------------------+
    | ``arg(13)``    | ``extra``           |
    +----------------+---------------------+
    | ``arg(14)``    | ``cheese,``         |
    +----------------+---------------------+
    | ``arg(15)``    | ``spicy``           |
    +----------------+---------------------+
    | ``arg(16)``    | ``sausage,``        |
    +----------------+---------------------+
    | ``arg(17)``    | ``mushrooms,``      |
    +----------------+---------------------+
    | ``arg(18)``    | ``olives,``         |
    +----------------+---------------------+
    | ``arg(19)``    | ``and``             |
    +----------------+---------------------+
    | ``arg(20)``    | ``jalapenos``       |
    +----------------+---------------------+

    ::

        {=(msg):Hello }
        {msg(1)}  -> Hello
        {msg(2)}  -> world

    ``0`` is special and returns the ``last`` element:

    ::

        {msg(0)}  -> bar

    2. **Negative Indexing, Ranges & Custom Delimiters**

    Negative indices count **backwards** from the end (``-1`` = second-to-last):

    ::

        {msg(-1)}  -> foo
        {msg(-2)}  -> world

    Appending ``+`` to an index gives a **range** — everything from that
    position to the end:

    ::

        {msg(-2+)}  -> world foo bar

    A **custom delimiter** can be passed as the payload to change how
    the value is split. The syntax is ``{variable(index):delimiter}``:

    ::

        {=(data):apple.banana.cherry}
        {data(2):.}  -> banana

    Variables can be **nested** to perform multi-level parsing:

    ::

        {=(raw):A-B,C,D}
        {=(part):{raw(2):-}}
        # part = "B,C,D"
        {part(1):,}  -> B
        {part(2):,}  -> C
    """

    ACCEPTED_NAMES: Tuple[str, ...] = ("=", "assign", "let", "var")

    def process(self, ctx: Context) -> Optional[str]:
        if ctx.verb.parameter is None:
            return None
        ctx.response.variables[ctx.verb.parameter] = StringAdapter(str(ctx.verb.payload))
        return ""
