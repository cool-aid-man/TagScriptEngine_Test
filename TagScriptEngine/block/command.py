from __future__ import annotations

import asyncio
from types import TracebackType
from typing import Any, Awaitable, Generator, Iterator, List, Optional, Tuple, Type, TypeVar

from ..interface import Block, verb_required_block
from ..interpreter import Context

T = TypeVar("T")


__all__: Tuple[str, ...] = ("CommandBlock", "OverrideBlock", "SequentialGather")


class CommandBlock(verb_required_block(True, payload=True)):  # type: ignore
    """
    Run a command as if the tag invoker had ran it. Only 3 command
    blocks can be used in a tag.

    Pass a channel as the parameter to run the command there instead of the
    channel the tag was used in. The channel is only stored as written: the
    program running the tag finds it and decides whether the command may run
    there.

    **Usage:** ``{command([channel]):<command>}``

    **Aliases:** ``c, com, command``

    **Payload:** command

    **Parameter:** channel (optional)

    **Examples:** ::

        {c:ping}
        # invokes ping command

        {c:ban {target(id)} Chatflood/spam}
        # invokes ban command on the pinged user with the reason as "Chatflood/spam"

        {c(#mod-log):warnings {target(id)}}
        # invokes the warnings command on the pinged user in #mod-log
    """

    ACCEPTED_NAMES: Tuple[str, ...] = ("c", "com", "command")

    def __init__(self, limit: int = 3):
        self.limit = limit
        super().__init__()

    def process(self, ctx: Context) -> Optional[str]:
        command = ctx.verb.payload.strip()  # type: ignore
        actions = ctx.response.actions.get("commands")
        if actions:
            if len(actions) >= self.limit:
                return f"`COMMAND LIMIT REACHED ({self.limit})`"
        else:
            ctx.response.actions["commands"] = []
        ctx.response.actions["commands"].append(command)
        channel = (ctx.verb.parameter or "").strip()
        if channel:
            # Kept apart from "commands" so code reading that list of strings keeps working.
            targets = ctx.response.actions.setdefault("command_targets", {})
            targets[len(ctx.response.actions["commands"]) - 1] = channel
        return ""


class OverrideBlock(Block):
    """
    Override a command's permission requirements. This can override
    mod, admin, or general user permission requirements when running commands
    with the :ref:`Command Block`. Passing no parameter will default to overriding
    all permissions.

    In order to add a tag with the override block, the tag author must have ``Manage
    Server`` permissions.

    This will not override bot owner commands or command checks.

    **Usage:** ``{override(["admin"|"mod"|"permissions"]):[command]}``

    **Payload:** command

    **Parameter:** "admin", "mod", "permissions"

    **Examples:** ::

        {override}
        # overrides all commands and permissions

        {override(admin)}
        # overrides commands that require the admin role

        {override(permissions)}
        {override(mod)}
        # overrides commands that require the mod role or have user permission requirements
    """

    ACCEPTED_NAMES: Tuple[str, ...] = ("override",)

    def process(self, ctx: Context) -> Optional[str]:
        param = ctx.verb.parameter
        if not param:
            ctx.response.actions["overrides"] = {"admin": True, "mod": True, "permissions": True}
            return ""

        param = param.strip().lower()
        if param not in ("admin", "mod", "permissions"):
            # Consume it - None would echo the raw block into the message.
            return ""
        overrides = ctx.response.actions.get(
            "overrides", {"admin": False, "mod": False, "permissions": False}
        )
        overrides[param] = True
        ctx.response.actions["overrides"] = overrides
        return ""


class SequentialGather(Awaitable[T]):
    """
    Use this to run commands sequentially.

    Parameters
    ----------
    awaitables : Tuple[Awaitable[T]]
        the awaitables to be run sequentially.

    Returns
    -------
    ``List[T]``
        the result object.
    """

    def __init__(self, *awaitables: Awaitable[T]) -> None:
        self.__awaitables: Tuple[Awaitable[T], ...] = awaitables
        self.__iterator: Iterator[Awaitable[T]] = iter(self.__awaitables)
        self.__results: List[T] = []
        self.__lock: asyncio.Lock = asyncio.Lock()

    def __await__(self) -> Generator[Any, None, List[T]]:
        return self.__aenter__().__await__()

    async def __aenter__(self) -> List[T]:
        async with self.__lock:
            for index, coro in enumerate(self.__iterator):
                if index:
                    # Space out consecutive awaitables to avoid rate-limit bursts.
                    await asyncio.sleep(0.10)
                result: T = await coro
                self.__results.append(result)
        return self.__results

    async def __aexit__(
        self, exc_type: Type[BaseException], exc_value: BaseException, traceback: TracebackType
    ) -> None:
        pass
