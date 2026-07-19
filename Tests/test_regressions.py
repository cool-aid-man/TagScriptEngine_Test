"""Regression tests for the 3.3.4 audit fixes."""

import random
import unittest

from TagScriptEngine import Interpreter, Verb, block
from TagScriptEngine.block.helpers import helper_parse_if


class TestPythonBlockCrash(unittest.TestCase):
    """{in}/{contains}/{index} without a payload used to raise ProcessError."""

    def setUp(self):
        self.engine = Interpreter([block.PythonBlock()])

    def test_missing_payload_does_not_crash(self):
        for script in ("{in(apple)}", "{contains(x)}", "{index(x)}"):
            self.assertEqual(self.engine.process(script).body, script)

    def test_normal_usage_still_works(self):
        self.assertEqual(self.engine.process("{in(apple):apple pie}").body, "true")
        self.assertEqual(self.engine.process("{contains(pie):apple pie}").body, "true")
        self.assertEqual(self.engine.process("{index(pie):apple pie}").body, "1")


class TestBreakBlockCrash(unittest.TestCase):
    """Bare {break} used to raise ProcessError from None.lower()."""

    def setUp(self):
        self.engine = Interpreter([block.BreakBlock()])

    def test_bare_break_does_not_crash(self):
        for script in ("hello {break}", "hello {short}", "hello {shortcircuit}"):
            self.assertEqual(self.engine.process(script).body, "hello")

    def test_break_still_triggers(self):
        self.assertEqual(self.engine.process("ignored {break(true):msg}").body, "msg")


class TestCaseBlocks(unittest.TestCase):
    """{upper(none)} used to be eaten by a string sentinel check."""

    def setUp(self):
        self.engine = Interpreter([block.UpperBlock(), block.LowerBlock()])

    def test_literal_none_is_preserved(self):
        self.assertEqual(self.engine.process("{upper(none)}").body, "NONE")
        self.assertEqual(self.engine.process("{lower(NONE)}").body, "none")

    def test_missing_parameter_is_empty(self):
        self.assertEqual(self.engine.process("{upper}").body, "")
        self.assertEqual(self.engine.process("{lower}").body, "")

    def test_normal_usage(self):
        self.assertEqual(self.engine.process("{upper(abc)}").body, "ABC")
        self.assertEqual(self.engine.process("{lower(ABC)}").body, "abc")


class TestSeededRandomIsolation(unittest.TestCase):
    """Seeded blocks used to reseed the process-wide RNG."""

    def test_seeded_range_does_not_touch_global_rng(self):
        engine = Interpreter([block.RangeBlock()])
        state = random.getstate()
        engine.process("{range(5):1-10}")
        self.assertEqual(random.getstate(), state)

    def test_seeded_random_does_not_touch_global_rng(self):
        engine = Interpreter([block.RandomBlock()])
        state = random.getstate()
        engine.process("{random(seed):a,b,c}")
        self.assertEqual(random.getstate(), state)

    def test_seeded_blocks_stay_deterministic(self):
        engine = Interpreter([block.RandomBlock(), block.RangeBlock()])
        picks = {engine.process("{random(seed):a,b,c}").body for _ in range(10)}
        self.assertEqual(len(picks), 1)
        rolls = {engine.process("{range(5):1-10}").body for _ in range(10)}
        self.assertEqual(len(rolls), 1)


class TestCooldownBlock(unittest.TestCase):
    def setUp(self):
        block.CooldownBlock.COOLDOWNS.clear()
        self.engine = Interpreter([block.CooldownBlock()])

    def test_malformed_parameter_fails_closed(self):
        body = self.engine.process("{cooldown(1|x):key}").body
        self.assertIn("cooldown error", body)

    def test_fractional_per_is_accepted(self):
        # rate is the use count (int), per is seconds (float) - 1.5s is legal.
        self.assertEqual(self.engine.process("{cooldown(1|1.5):key}").body, "")

    def test_eviction_cap(self):
        for i in range(block.CooldownBlock.MAX_COOLDOWNS + 10):
            block.CooldownBlock.create_cooldown(f"key-{i}", 1, 10.0)
        self.assertLessEqual(
            len(block.CooldownBlock.COOLDOWNS), block.CooldownBlock.MAX_COOLDOWNS
        )


class TestMathBlockLimits(unittest.TestCase):
    def setUp(self):
        self.engine = Interpreter([block.MathBlock()])

    def test_power_is_right_associative(self):
        self.assertEqual(float(self.engine.process("{math:2^3^2}").body), 512.0)

    def test_huge_exponent_overflows_to_raw_block(self):
        # float pow overflows instantly instead of hanging on big-int pow.
        self.assertEqual(self.engine.process("{math:9^9^9}").body, "{math:9^9^9}")


class TestVerbDotParameter(unittest.TestCase):
    """Dot-parameter payloads used to keep the colon and drop the payload."""

    def test_payload_after_colon(self):
        v = Verb("{user.name:x}", dot_parameter=True)
        self.assertEqual(v.declaration, "user")
        self.assertEqual(v.parameter, "name")
        self.assertEqual(v.payload, "x")

    def test_no_payload(self):
        v = Verb("{user.name}", dot_parameter=True)
        self.assertEqual(v.declaration, "user")
        self.assertEqual(v.parameter, "name")
        self.assertIsNone(v.payload)


class TestHelperParseIf(unittest.TestCase):
    def test_equality_splits_once(self):
        # "a==a==a" must compare "a" against "a==a", not silently drop the tail.
        self.assertFalse(helper_parse_if("a==a==a"))
        self.assertTrue(helper_parse_if("a==a"))
        self.assertTrue(helper_parse_if("a!=a==a"))

    def test_chained_numeric_comparison_is_invalid(self):
        # "3>2>1" is not a valid comparison; it must not silently compare
        # only the first two operands.
        self.assertIsNone(helper_parse_if("3>2>1"))
        self.assertTrue(helper_parse_if("3>2"))


class TestEmbedBlockMalformedJson(unittest.TestCase):
    """Non-dict "embed"/non-str "timestamp" keys used to raise ProcessError."""

    def setUp(self):
        self.engine = Interpreter([block.EmbedBlock()])

    def test_malformed_json_degrades_gracefully(self):
        for script in (
            '{embed({"embed":"hi"})}',
            '{embed({"embed":5})}',
            '{embed({"timestamp":123})}',
        ):
            body = self.engine.process(script).body
            self.assertIn("Embed Parse Error", body, script)

    def test_valid_embed_still_parses(self):
        response = self.engine.process('{embed({"title":"hello"})}')
        self.assertEqual(response.body, "")
        self.assertEqual(response.actions["embed"].title, "hello")


class TestAssignEmptyPayload(unittest.TestCase):
    """{=(x)} used to store the literal string "None"."""

    def test_assign_without_payload_is_empty(self):
        engine = Interpreter(
            [block.AssignmentBlock(), block.LooseVariableGetterBlock()]
        )
        self.assertEqual(engine.process("{=(x)}{x}").body, "")


class TestComponentCompAlias(unittest.TestCase):
    def test_comp_alias_accepted(self):
        engine = Interpreter([block.ComponentBlock()])
        response = engine.process("{comp(text):hi}")
        self.assertIn("components_v2", response.actions)


if __name__ == "__main__":
    unittest.main()
