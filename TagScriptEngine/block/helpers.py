from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple, cast

from ..utils import unescape_content

__all__: Tuple[str, ...] = (
    "implicit_bool",
    "helper_parse_if",
    "helper_split",
    "helper_parse_list_if",
)

SPLIT_REGEX: re.Pattern[str] = re.compile(r"(?<!\\)\|")
BOOL_LOOKUP: Dict[str, bool] = {
    "true": True,
    "false": False,
    "enable": True,
    "disable": False,
    "yes": True,
    "no": False,
    "on": True,
    "off": False,
    "y": True,
    "n": False,
    "t": True,
    "f": False,
    "1": True,
    "0": False,
}


def implicit_bool(string: str) -> Optional[bool]:
    """
    Parse a string to a boolean.

    >>> implicit_bool("true")
    True
    >>> implicit_bool("FALSE")
    False
    >>> implicit_bool("abc")
    None

    Parameters
    ----------
    string: str
        The string to convert.

    Returns
    -------
    bool
        The boolean value of the string.
    None
        The string failed to parse.
    """
    return BOOL_LOOKUP.get(string.lower())


def helper_parse_if(string: str) -> Optional[bool]:
    """
    Parse an expression string to a boolean.

    >>> helper_parse_if("this == this")
    True
    >>> helper_parse_if("2>3")
    False
    >>> helper_parse_if("40 >= 40")
    True
    >>> helper_parse_if("False")
    False
    >>> helper_parse_if("1")
    None

    Parameters
    ----------
    string: str
        The string to convert.

    Returns
    -------
    bool
        The boolean value of the expression.
    None
        The expression failed to parse.
    """
    value = implicit_bool(string)
    if value is not None:
        return value
    # Both sides are compared as values, so the parser's escape marks have to go
    # first - otherwise `{if({args}==a|b)}` can never be true for the invoker who
    # typed `a|b`, because their side arrives as `a\|b`.
    string = cast(str, unescape_content(string))
    try:
        if "!=" in string:
            spl = string.split("!=", 1)
            return spl[0].strip() != spl[1].strip()
        if "==" in string:
            spl = string.split("==", 1)
            return spl[0].strip() == spl[1].strip()
        if ">=" in string:
            spl = string.split(">=", 1)
            return float(spl[0].strip()) >= float(spl[1].strip())
        if "<=" in string:
            spl = string.split("<=", 1)
            return float(spl[0].strip()) <= float(spl[1].strip())
        if ">" in string:
            spl = string.split(">", 1)
            return float(spl[0].strip()) > float(spl[1].strip())
        if "<" in string:
            spl = string.split("<", 1)
            return float(spl[0].strip()) < float(spl[1].strip())
    except Exception:
        pass


def helper_split(
    split_string: str,
    easy: bool = True,
    *,
    maxsplit: Optional[int] = None,
    double_semicolon: bool = False,
) -> Optional[List[str]]:
    """
    A helper method to universalize the splitting logic used in multiple
    blocks and adapters. Please use this wherever a verb needs content to
    be chopped at ``|`` or ``~``. Embed parsing can also opt into ``;;``
    taking priority over the other delimiters.

    >>> helper_split("this, should|work")
    ["this, should", "work"]
    """
    args = (maxsplit,) if maxsplit is not None else ()
    if double_semicolon and ";;" in split_string:
        return split_string.split(";;", *args)
    if "|" in split_string:
        return SPLIT_REGEX.split(split_string, *args)
    if easy:
        if "~" in split_string:
            return split_string.split("~", *args)
    return


def helper_parse_list_if(if_string):
    split = helper_split(if_string, False)
    if split is None:
        return [helper_parse_if(if_string)]
    return [helper_parse_if(item) for item in split]
