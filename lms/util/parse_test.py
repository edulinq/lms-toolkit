import typing

import edq.testing.unittest
import edq.util.dirent

import lms.model.constants
import lms.util.parse

class TestParse(edq.testing.unittest.BaseTest):
    """ Test parsing helpers. """

    def test_read_table_base(self) -> None:
        """ Test reading table files with optional headers and column ordering. """

        # [(rows, required_columns, optional_columns, skip_rows, expected, error_substring), ...]
        test_cases: typing.List[typing.Tuple[
            typing.List[typing.List[str]],
            typing.List[str],
            typing.List[str],
            int,
            typing.List[typing.Tuple[int, typing.Dict[str, str]]],
            typing.Union[str, None],
        ]] = [
            # Empty file
            (
                [],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                None,
            ),

            # No header - all columns in order
            (
                [
                    ['alice@test.edulinq.org', '1.0', 'good'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # No header - optional column omitted
            (
                [
                    ['alice@test.edulinq.org', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # No header - trailing tab keeps empty value
            (
                [
                    ['alice@test.edulinq.org', ''],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'alice@test.edulinq.org', 'score': ''})],
                None,
            ),

            # No header - single matching cell is not treated as a header
            (
                [
                    ['user', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'user', 'score': '1.0'})],
                None,
            ),
            (
                [
                    ['alice@test.edulinq.org', '1.0', 'comment'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'comment'})],
                None,
            ),

            # No header - wrong column count
            (
                [
                    ['1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                'incorrect number of values. Expecting 2-3, found 1.',
            ),
            (
                [
                    ['alice@test.edulinq.org', '1.0', 'foo', 'extra'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                'incorrect number of values. Expecting 2-3, found 4.',
            ),

            # Header - all columns in order (case-insensitive)
            (
                [
                    ['User', 'SCORE', 'comment'],
                    ['alice@test.edulinq.org', '1.0', 'good'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header - all columns out of order
            (
                [
                    ['Comment', 'Score', 'User'],
                    ['good', '1.0', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header - missing optional column, in order
            (
                [
                    ['User', 'Score'],
                    ['alice@test.edulinq.org', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header - missing optional column, out of order
            (
                [
                    ['Score', 'User'],
                    ['1.0', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header - missing required column, in order
            (
                [
                    ['User', 'Comment'],
                    ['alice@test.edulinq.org', 'good'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 is missing required header(s): ['score'].",
            ),

            # Header - missing required column, out of order
            (
                [
                    ['Comment', 'User'],
                    ['good', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 is missing required header(s): ['score'].",
            ),

            # Header - extra columns, in order
            (
                [
                    ['User', 'Score', 'Extra', 'Comment'],
                    ['alice@test.edulinq.org', '1.0', 'ignore', 'good'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header - extra columns, out of order
            (
                [
                    ['Extra', 'Comment', 'Score', 'User'],
                    ['ignore', 'good', '1.0', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header - duplicate known column
            (
                [
                    ['User', 'User', 'Score'],
                    ['alice', 'bob', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 has duplicate header: 'user'.",
            ),

            # Header - data row omits trailing optional column
            (
                [
                    ['User', 'Score', 'Comment'],
                    ['alice@test.edulinq.org', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header - data row missing required column
            (
                [
                    ['Comment', 'User', 'Score'],
                    ['good', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 2 is missing required column 'score'.",
            ),

            # Header - data row has trailing empty value beyond header
            (
                [
                    ['User', 'Score'],
                    ['alice@test.edulinq.org', '1.0', ''],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header - data row has multiple trailing empty/whitespace values beyond header
            (
                [
                    ['User', 'Score'],
                    ['alice@test.edulinq.org', '1.0', '', '   ', ''],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header - data row has more columns than header
            (
                [
                    ['User', 'Score'],
                    ['alice@test.edulinq.org', '1.0', 'extra'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                'incorrect number of values. Expecting 2, found 3.',
            ),

            # Blank lines preserve real line numbers
            (
                [
                    [],
                    [],
                    ['User', 'Score'],
                    [],
                    [],
                    ['alice@test.edulinq.org', '1.0'],
                    [],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(6, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # skip_rows skips non-blank header row and uses positional parsing
            (
                [
                    [],
                    ['User', 'Score', 'Comment'],
                    [],
                    ['1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                1,
                [],
                'line 4 has the incorrect number of values. Expecting 2-3, found 1.',
            ),

            # Header - single or partial known header missing required column(s)
            (
                [
                    ['user'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 is missing required header(s): ['score'].",
            ),
            (
                [
                    ['comment'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 is missing required header(s): ['user', 'score'].",
            ),
            (
                [
                    ['user', 'scroe'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 is missing required header(s): ['score'].",
            ),
            (
                [
                    ['usr', 'scroe', 'comment'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 is missing required header(s): ['user', 'score'].",
            ),

            # One-column table - with header
            (
                [
                    ['user'],
                    ['alice'],
                ],
                ['user'],
                [],
                0,
                [(2, {'user': 'alice'})],
                None,
            ),

            # One-column table - without header
            (
                [
                    ['alice'],
                ],
                ['user'],
                [],
                0,
                [(1, {'user': 'alice'})],
                None,
            ),

            # No header - numeric cell rules out header (known limitation)
            (
                [
                    ['user', 'score', '1'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'user', 'score': 'score', 'comment': '1'})],
                None,
            ),

            # Header - one required column missing with several optional columns present
            (
                [
                    ['opt1', 'opt2', 'opt3'],
                    ['a', 'b', 'c'],
                ],
                ['id'],
                ['opt1', 'opt2', 'opt3'],
                0,
                [],
                "line 1 is missing required header(s): ['id'].",
            ),

            # Header - trailing empty header cell does not allow non-empty extra data
            (
                [
                    ['User', 'Score', ''],
                    ['alice@test.edulinq.org', '1.0', 'extra'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                [],
                'incorrect number of values. Expecting 2, found 3.',
            ),

            # skip_rows > 0 skips header detection and reads following rows positionally
            (
                [
                    ['Group', 'User'],
                    ['group', 'user'],
                ],
                ['group', 'user'],
                [],
                1,
                [(2, {'group': 'group', 'user': 'user'})],
                None,
            ),

            # No optional columns - exact count error message
            (
                [
                    ['group-1'],
                ],
                ['group', 'user'],
                [],
                0,
                [],
                'incorrect number of values. Expecting 2, found 1.',
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (rows, required_columns, optional_columns, skip_rows, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i}:"):
                contents = ''
                if (len(rows) > 0):
                    contents = "\n".join(["\t".join(row) for row in rows]) + "\n"

                path = edq.util.dirent.get_temp_path(suffix = '.tsv')
                edq.util.dirent.write_file(path, contents, strip = False, newline = False)

                try:
                    actual = lms.util.parse.read_table(path, required_columns, optional_columns, skip_rows = skip_rows)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')
                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertEqual(expected, actual)

    def test_read_table_header_modes(self) -> None:
        """ Test explicit header modes ('detect', 'yes', 'no') with and without skip_rows and blank lines. """

        # [(rows, required_columns, optional_columns, skip_rows, header, expected, error_substring), ...]
        test_cases: typing.List[typing.Tuple[
            typing.List[typing.List[str]],
            typing.List[str],
            typing.List[str],
            int,
            lms.model.constants.HeaderMode,
            typing.List[typing.Tuple[int, typing.Dict[str, str]]],
            typing.Union[str, None],
        ]] = [
            # yes - swapped columns and numeric extra header still treated as header
            (
                [
                    ['Extra', '1', 'Score', 'User'],
                    ['x', 'y', '95', 'alice'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                lms.model.constants.HeaderMode.YES,
                [(2, {'score': '95', 'user': 'alice'})],
                None,
            ),

            # yes + skip_rows + blank lines - blanks ignored, skips title line, treats next line as header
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
                1,
                lms.model.constants.HeaderMode.YES,
                [(6, {'score': '95', 'user': 'alice'})],
                None,
            ),

            # yes - typo/unmatched header errors
            (
                [
                    ['usr', 'scr'],
                    ['alice', '95'],
                ],
                ['user', 'score'],
                ['comment'],
                0,
                lms.model.constants.HeaderMode.YES,
                [],
                "line 1 is missing required header(s): ['user', 'score']. This line was read as a header.",
            ),

            # no - "group alice" read as data
            (
                [
                    ['group', 'alice'],
                ],
                ['group', 'user'],
                [],
                0,
                lms.model.constants.HeaderMode.NO,
                [(1, {'group': 'group', 'user': 'alice'})],
                None,
            ),

            # no - "group user" read as data
            (
                [
                    ['group', 'user'],
                    ['g2', 'bob'],
                ],
                ['group', 'user'],
                [],
                0,
                lms.model.constants.HeaderMode.NO,
                [
                    (1, {'group': 'group', 'user': 'user'}),
                    (2, {'group': 'g2', 'user': 'bob'}),
                ],
                None,
            ),

            # no + skip_rows + blank lines - blanks ignored, skips title line, reads remaining lines as data
            (
                [
                    [],
                    ['Title'],
                    [],
                    ['group', 'user'],
                ],
                ['group', 'user'],
                [],
                1,
                lms.model.constants.HeaderMode.NO,
                [(4, {'group': 'group', 'user': 'user'})],
                None,
            ),

            # detect - "group alice" treated as header (missing 'user')
            (
                [
                    ['group', 'alice'],
                ],
                ['group', 'user'],
                [],
                0,
                lms.model.constants.HeaderMode.DETECT,
                [],
                "line 1 is missing required header(s): ['user']. This line was read as a header.",
            ),

            # detect - "group user" consumed as header
            (
                [
                    ['group', 'user'],
                    ['g2', 'bob'],
                ],
                ['group', 'user'],
                [],
                0,
                lms.model.constants.HeaderMode.DETECT,
                [(2, {'group': 'g2', 'user': 'bob'})],
                None,
            ),

            # detect + skip_rows + blank lines - blanks ignored, skips title line, does not detect header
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
                1,
                lms.model.constants.HeaderMode.DETECT,
                [
                    (4, {'user': 'User', 'score': 'Score'}),
                    (5, {'user': 'alice', 'score': '95'}),
                ],
                None,
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (rows, required_columns, optional_columns, skip_rows, header, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i}:"):
                contents = ''
                if (len(rows) > 0):
                    contents = "\n".join(["\t".join(row) for row in rows]) + "\n"

                path = edq.util.dirent.get_temp_path(suffix = '.tsv')
                edq.util.dirent.write_file(path, contents, strip = False, newline = False)

                try:
                    actual = lms.util.parse.read_table(path, required_columns, optional_columns,
                            skip_rows = skip_rows, header = header)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')
                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertEqual(expected, actual)
