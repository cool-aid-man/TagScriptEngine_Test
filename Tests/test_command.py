import unittest
from typing import Any, Dict

import TagScriptEngine as tse
from TagScriptEngine import Interpreter, block


class TestCommandBlock(unittest.TestCase):
    def setUp(self):
        self.engine: Interpreter = Interpreter(
            [
                block.CommandBlock(limit=3),
                block.ShortCutRedirectBlock("args"),
                block.StrictVariableGetterBlock(),
                block.AssignmentBlock(),
                block.IfBlock(),
            ]
        )

    def actions(self, script: str, args: str = "", **kwargs: Any) -> Dict[str, Any]:
        seed = {"args": tse.StringAdapter(args)}
        return self.engine.process(script, seed, **kwargs).actions

    def test_plain_command_has_no_target(self):
        actions = self.actions("{c:ping}")
        self.assertEqual(actions["commands"], ["ping"])
        self.assertNotIn("command_targets", actions)

    def test_channel_parameter(self):
        actions = self.actions("{c(#logs):botutils elog}{c:ping}{com(123456789012345678): info }")
        self.assertEqual(actions["commands"], ["botutils elog", "ping", "info"])
        self.assertEqual(actions["command_targets"], {0: "#logs", 2: "123456789012345678"})

    def test_dot_parameter(self):
        actions = self.actions("{command.#logs:botutils elog}", dot_parameter=True)
        self.assertEqual(actions["command_targets"], {0: "#logs"})

    def test_channel_from_blocks(self):
        self.assertEqual(self.actions("{c({args(1)}):say hi}", "#staff")["command_targets"], {0: "#staff"})
        script = "{=(ch):#a}{c({if({args(1)}==x):#x|{ch}}):say}"
        self.assertEqual(self.actions(script, "y")["command_targets"], {0: "#a"})

    def test_blank_parameter_is_no_target(self):
        actions = self.actions("{c():ping}{c( ):ping}")
        self.assertEqual(actions["commands"], ["ping", "ping"])
        self.assertNotIn("command_targets", actions)

    def test_limit_keeps_targets_in_step(self):
        response = self.engine.process("{c(#a):1}{c(#b):2}{c(#c):3}{c(#d):4}")
        self.assertEqual(response.body, "`COMMAND LIMIT REACHED (3)`")
        self.assertEqual(response.actions["commands"], ["1", "2", "3"])
        self.assertEqual(response.actions["command_targets"], {0: "#a", 1: "#b", 2: "#c"})


if __name__ == "__main__":
    unittest.main()
