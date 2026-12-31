import typing

import edq.testing.unittest
import edq.util.dirent

import lms.model.constants
import lms.util.parse

class TestParse(edq.testing.unittest.BaseTest):
    """ Test parsing helpers. """

    def test_read_table_base(self) -> None:
        """ Test reading table files with header modes, skip_rows, blank lines, and delimiters. """

        # [(rows, required_columns, optional_columns, kwargs, expected, error_substring), ...]
        test_cases: typing.List[typing.Tuple[
            typing.List[typing.List[str]],
            typing.List[str],
            typing.List[str],
            typing.Dict[str, typing.Any],
            typing.List[typing.Tuple[int, typing.Dict[str, str]]],
            typing.Union[str, None],
        ]] = [
            # Empty File
            (
                [],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                None,
            ),

            # No Header, All Columns In Order
            (
                [
                    ['alice@test.edulinq.org', '1.0', 'good'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # No Header, Optional Column Omitted
            (
                [
                    ['alice@test.edulinq.org', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # No Header, Trailing Tab Empty Value
            (
                [
                    ['alice@test.edulinq.org', ''],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(1, {'user': 'alice@test.edulinq.org', 'score': ''})],
                None,
            ),

            # Detect Mode, Partial Required Match As Data
            (
                [
                    ['user', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(1, {'user': 'user', 'score': '1.0'})],
                None,
            ),

            # Detect Mode, Optional-Only Match As Data
            (
                [
                    ['alice@test.edulinq.org', '1.0', 'comment'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'comment'})],
                None,
            ),

            # No Header, Wrong Column Count
            (
                [
                    ['1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                'incorrect number of values. Expecting 2-3, found 1.',
            ),
            (
                [
                    ['alice@test.edulinq.org', '1.0', 'foo', 'extra'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                'incorrect number of values. Expecting 2-3, found 4.',
            ),

            # Header, All Columns In Order (Case-Insensitive)
            (
                [
                    ['User', 'SCORE', 'comment'],
                    ['alice@test.edulinq.org', '1.0', 'good'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header, All Columns Out Of Order
            (
                [
                    ['Comment', 'Score', 'User'],
                    ['good', '1.0', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header, Missing Optional Column
            (
                [
                    ['User', 'Score'],
                    ['alice@test.edulinq.org', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Yes Mode, Missing Required Header
            (
                [
                    ['User', 'Comment'],
                    ['alice@test.edulinq.org', 'good'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.YES},
                [],
                "line 1 is missing required header(s): ['score'].",
            ),

            # Detect Mode, Extra Column Ignored Out Of Order
            (
                [
                    ['Extra', 'Comment', 'Score', 'User'],
                    ['ignore', 'good', '1.0', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header, Duplicate Known Column
            (
                [
                    ['User', 'User', 'Score'],
                    ['alice', 'bob', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 1 has duplicate header: 'user'.",
            ),

            # Header, Data Row Omits Optional Column
            (
                [
                    ['User', 'Score', 'Comment'],
                    ['alice@test.edulinq.org', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header, Data Row Missing Required Column
            (
                [
                    ['Comment', 'User', 'Score'],
                    ['good', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 2 is missing required column 'score'.",
            ),

            # Header, Trailing Empty And Whitespace Cells Ignored
            (
                [
                    ['User', 'Score'],
                    ['alice@test.edulinq.org', '1.0', '', '   ', ''],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header, Extra Non-Empty Data Cell Rejected
            (
                [
                    ['User', 'Score'],
                    ['alice@test.edulinq.org', '1.0', 'extra'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                'incorrect number of values. Expecting 2, found 3.',
            ),

            # Blank And Whitespace Lines Preserve Line Numbers
            (
                [
                    [],
                    ['   '],
                    ['User', 'Score'],
                    ['\t  '],
                    ['   \t   '],
                    ['alice@test.edulinq.org', '1.0'],
                    ['  '],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(6, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Custom Delimiter, Blank Row Ignored By Skip Rows
            (
                [
                    ['', '', ''],
                    ['Title'],
                    [' ', '  '],
                    ['User', 'Score'],
                    ['alice@test.edulinq.org', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'skip_rows': 1, 'delim': ',', 'header': lms.model.constants.HeaderMode.DETECT},
                [(5, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # No Mode, Uppercase Column Names Lowercased
            (
                [
                    ['alice@test.edulinq.org', '1.0', 'good'],
                ],
                ['USER', 'SCORE'],
                ['COMMENT'],
                {'header': lms.model.constants.HeaderMode.NO},
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Skip Rows, Leading Blank Lines Ignored
            (
                [
                    [],
                    ['   '],
                    ['User', 'Score'],
                    ['alice@test.edulinq.org', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'skip_rows': 1, 'header': lms.model.constants.HeaderMode.DETECT},
                [(4, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Skip Rows, Remaining Row Read Positionally
            (
                [
                    [],
                    ['User', 'Score', 'Comment'],
                    [],
                    ['1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'skip_rows': 1, 'header': lms.model.constants.HeaderMode.DETECT},
                [],
                'line 4 has the incorrect number of values. Expecting 2-3, found 1.',
            ),

            # Detect Mode, Single-Cell Partial Match Column Count Error
            (
                [
                    ['user'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                'incorrect number of values. Expecting 2-3, found 1.',
            ),

            # One-Column Table, With Header
            (
                [
                    ['user'],
                    ['alice'],
                ],
                ['user'],
                [],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'user': 'alice'})],
                None,
            ),

            # One-Column Table, Without Header
            (
                [
                    ['alice'],
                ],
                ['user'],
                [],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(1, {'user': 'alice'})],
                None,
            ),

            # Detect Mode, Header-Only Input
            (
                [
                    ['user', 'score', '1'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                None,
            ),

            # Header, Trailing Empty Header Cell Trimmed
            (
                [
                    ['User', 'Score', ''],
                    ['alice@test.edulinq.org', '1.0', 'extra'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                'incorrect number of values. Expecting 2, found 3.',
            ),

            # No Header, Exact Count Error Without Optional Columns
            (
                [
                    ['group-1'],
                ],
                ['group', 'user'],
                [],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                'incorrect number of values. Expecting 2, found 1.',
            ),

            # Yes Mode, Skip Rows With Blank Lines
            (
                [
                    [],
                    ['Title'],
                    [],
                    ['Score', 'User'],
                    [],
                    ['95', 'alice'],
                ],
                ['user', 'score'],
                ['comment'],
                {'skip_rows': 1, 'header': lms.model.constants.HeaderMode.YES},
                [(6, {'score': '95', 'user': 'alice'})],
                None,
            ),

            # Yes Mode, Unmatched Header Error
            (
                [
                    ['usr', 'scr'],
                    ['alice', '95'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.YES},
                [],
                "line 1 is missing required header(s): ['user', 'score']. This line was read as a header.",
            ),

            # No Mode, Required Column Names Read As Data
            (
                [
                    ['group', 'user'],
                    ['g2', 'bob'],
                ],
                ['group', 'user'],
                [],
                {'header': lms.model.constants.HeaderMode.NO},
                [
                    (1, {'group': 'group', 'user': 'user'}),
                    (2, {'group': 'g2', 'user': 'bob'}),
                ],
                None,
            ),

            # No Mode, Skip Rows With Blank Lines
            (
                [
                    [],
                    ['Title'],
                    [],
                    ['group', 'user'],
                ],
                ['group', 'user'],
                [],
                {'skip_rows': 1, 'header': lms.model.constants.HeaderMode.NO},
                [(4, {'group': 'group', 'user': 'user'})],
                None,
            ),

            # Detect Mode, Skip Rows With Blank Lines
            (
                [
                    [],
                    ['Title'],
                    [],
                    ['User', 'Score'],
                    ['alice', '95'],
                ],
                ['user', 'score'],
                ['comment'],
                {'skip_rows': 1, 'header': lms.model.constants.HeaderMode.DETECT},
                [(5, {'user': 'alice', 'score': '95'})],
                None,
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (rows, required_columns, optional_columns, kwargs, expected, error_substring) = test_case

            delim = kwargs.get('delim', lms.util.parse.DEFAULT_TABLE_DELIM)

            with self.subTest(msg = f"Case {i}:"):
                contents = ''
                if (len(rows) > 0):
                    contents = "\n".join([delim.join(row) for row in rows]) + "\n"

                path = edq.util.dirent.get_temp_path(suffix = '.tsv')
                edq.util.dirent.write_file(path, contents, strip = False, newline = False)

                try:
                    actual = lms.util.parse.read_table(path, required_columns, optional_columns, **kwargs)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')
                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertEqual(expected, actual)
