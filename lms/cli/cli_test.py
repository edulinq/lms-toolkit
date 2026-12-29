import argparse
import contextlib
import io
import os

import edq.testing.cli
import edq.testing.unittest

import lms.cli.parser
import lms.model.constants

THIS_DIR: str = os.path.abspath(os.path.dirname(os.path.realpath(__file__)))
BASE_TESTDATA_DIR: str = os.path.join(THIS_DIR, "testdata")
TEST_CASES_DIR: str = os.path.join(BASE_TESTDATA_DIR, "tests")
DATA_DIR: str = os.path.join(BASE_TESTDATA_DIR, "data")

class CLITest(edq.testing.unittest.BaseTest):
    """ Test CLI invocations (without a backing server). """

    @classmethod
    def get_test_basename(cls, path: str) -> str:
        """ Get the test's name based off of its filename and location. """

        return edq.testing.cli.compute_ancestor_basename(path, TEST_CASES_DIR)

    def test_header_option(self) -> None:
        """ Test that --header defaults to DETECT, parses as HeaderMode, and validates values. """

        def make_parser() -> argparse.ArgumentParser:
            return lms.cli.parser.get_parser(
                    'test',
                    include_server = False,
                    include_auth = False,
                    include_net = False,
                    include_skip_rows = True,
            )

        help_text = ' '.join(make_parser().format_help().split())
        self.assertIn('top of the file', help_text)
        self.assertIn('not counted', help_text)
        self.assertIn('--header {detect,yes,no}', help_text)
        self.assertIn('remaining non-blank line', help_text)
        self.assertIn('(default: detect)', help_text)

        default_args = make_parser().parse_args([])
        self.assertIs(default_args.header, lms.model.constants.HeaderMode.DETECT)

        for mode in lms.model.constants.HeaderMode:
            with self.subTest(msg = f"Valid mode: {mode.value}"):
                args = make_parser().parse_args(['--header', mode.value])
                self.assertIs(args.header, mode)

        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as ctx:
                make_parser().parse_args(['--header', 'maybe'])

        self.assertEqual(2, ctx.exception.code)
        self.assertIn('maybe', stderr.getvalue())

def disable_serverrunner_reset(
    test: edq.testing.unittest.BaseTest,
    test_info: edq.testing.cli.CLITestInfo,
    ) -> None:
    """
    A setup/teardown function for disabling server runner resets.
    """

    server_runner = getattr(test, 'server_runner', None)
    if (server_runner is None):
        return

    server_runner.skip_restart = True

def enable_serverrunner_reset(
    test: edq.testing.unittest.BaseTest,
    test_info: edq.testing.cli.CLITestInfo,
    ) -> None:
    """
    A setup/teardown function for enabling server runner resets.
    """

    server_runner = getattr(test, 'server_runner', None)
    if (server_runner is None):
        return

    server_runner.skip_restart = False
    server_runner.restart()

# Populate CLITest with all the test methods.
edq.testing.cli.discover_test_cases(CLITest, TEST_CASES_DIR, DATA_DIR)
