import unittest

from wai.common.cli import CLIInstantiable
from wai.common.cli.options import RegexOption


class Options(CLIInstantiable):
    version = RegexOption("-v", "--version", pattern=r"(\d+)\.(\d+)(?:-(\w+))?")


class RegexOptionTest(unittest.TestCase):
    def test_captures_and_round_trip(self):
        options = Options(["--version", "12.4-rc"])
        self.assertEqual(options.version, ("12.4-rc", "12", "4", "rc"))
        self.assertEqual(options.to_options_list(), ["-v", "12.4-rc"])
        self.assertEqual(Options(options.to_options_list()).version, options.version)

    def test_optional_groups(self):
        self.assertIsNone(Options([]).version)
        self.assertEqual(Options(["-v", "1.2"]).version, ("1.2", "1", "2", None))

    def test_rejects_partial_matches(self):
        with self.assertRaises(ValueError):
            Options(["--version", "12.4!"]).version
        with self.assertRaises(ValueError):
            Options(["--version", "12.4!"]).to_options_list()

    def test_pattern_flags(self):
        class Label(CLIInstantiable):
            name = RegexOption(pattern=r"(?i)(foo)")

        self.assertEqual(Label(["--name", "FOO"]).name, ("FOO", "FOO"))
        self.assertNotEqual(Label.name, RegexOption(pattern=r"(foo)"))

    def test_assignment_checks_captures(self):
        options = Options([])
        options.version = ("1.2", "1", "2", None)
        self.assertEqual(options.to_options_list(), ["-v", "1.2"])
        with self.assertRaises(ValueError):
            options.version = ("1.2", "2", "1", None)

    def test_no_capture_groups(self):
        class Label(CLIInstantiable):
            name = RegexOption(pattern=r"[a-z]+", required=True)

        self.assertEqual(Label(["--name", "valid"]).name, ("valid",))
