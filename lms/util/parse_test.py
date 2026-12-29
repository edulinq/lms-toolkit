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
            # Empty file
            (
                [],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(1, {'user': 'alice@test.edulinq.org', 'score': ''})],
                None,
            ),

            # detect - data row with known column name is read as a header
            (
                [
                    ['user', '1.0'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 1 is missing required header(s): ['score'].",
            ),
            (
                [
                    ['alice@test.edulinq.org', '1.0', 'comment'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 1 is missing required header(s): ['user', 'score'].",
            ),

            # detect - user<tab>95 is read as a header (use --header no to read as data)
            (
                [
                    ['user', '95'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 1 is missing required header(s): ['score'].",
            ),

            # no - user<tab>95 is read as data
            (
                [
                    ['user', '95'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.NO},
                [(1, {'user': 'user', 'score': '95'})],
                None,
            ),

            # No header - wrong column count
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

            # Header - all columns in order (case-insensitive)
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

            # Header - all columns out of order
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

            # Header - missing optional column, in order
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

            # Header - missing optional column, out of order
            (
                [
                    ['Score', 'User'],
                    ['1.0', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 1 is missing required header(s): ['score'].",
            ),

            # Header (detect) - extra columns ignored, in order and out of order
            (
                [
                    ['User', 'Score', 'Extra', 'Comment'],
                    ['alice@test.edulinq.org', '1.0', 'ignore', 'good'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),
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

            # Header (yes) - extra columns, in order and out of order
            (
                [
                    ['User', 'Score', 'Extra', 'Comment'],
                    ['alice@test.edulinq.org', '1.0', 'ignore', 'good'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.YES},
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),
            (
                [
                    ['Extra', 'Comment', 'Score', 'User'],
                    ['ignore', 'good', '1.0', 'alice@test.edulinq.org'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.YES},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                'incorrect number of values. Expecting 2, found 3.',
            ),

            # Blank and pure-whitespace lines preserve real line numbers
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

            # Delimiter-only row with custom comma delimiter is blank, skipped, and not counted by skip_rows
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

            # Uppercase column names in required_columns/optional_columns produce lowercased keys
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

            # skip_rows ignores leading blank/whitespace lines and skips the first non-blank header row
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

            # skip_rows ignores leading blank line and skips non-blank header row; remaining row read positionally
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

            # Header - single or partial known header missing required column(s)
            (
                [
                    ['user'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 1 is missing required header(s): ['score'].",
            ),
            (
                [
                    ['comment'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 1 is missing required header(s): ['user', 'score'].",
            ),

            # detect - row with known name and typo column errors as missing required header(s)
            (
                [
                    ['user', 'scroe'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 1 is missing required header(s): ['score'].",
            ),
            (
                [
                    ['usr', 'scroe', 'comment'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                "line 1 is missing required header(s): ['user', 'score'].",
            ),

            # detect - numeric-like header names ("version: 1.0", "1.0", "1.5") are accepted as headers
            (
                [
                    ['user', 'version: 1.0'],
                    ['alice', 'ok'],
                ],
                ['user', 'version: 1.0'],
                [],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'user': 'alice', 'version: 1.0': 'ok'})],
                None,
            ),
            (
                [
                    ['1.0', '1.5'],
                    ['a', 'b'],
                ],
                ['1.0', '1.5'],
                [],
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'1.0': 'a', '1.5': 'b'})],
                None,
            ),

            # One-column table - with header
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

            # One-column table - without header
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

            # detect - numeric cell does not prevent header detection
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

            # Header - one required column missing with several optional columns present
            (
                [
                    ['opt1', 'opt2', 'opt3'],
                    ['a', 'b', 'c'],
                ],
                ['id'],
                ['opt1', 'opt2', 'opt3'],
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
                [],
                'incorrect number of values. Expecting 2, found 3.',
            ),

            # detect after skip_rows still detects a header on remaining lines
            (
                [
                    ['Group', 'User'],
                    ['group', 'user'],
                    ['g1', 'alice'],
                ],
                ['group', 'user'],
                [],
                {'skip_rows': 1, 'header': lms.model.constants.HeaderMode.DETECT},
                [(3, {'group': 'g1', 'user': 'alice'})],
                None,
            ),

            # No optional columns - exact count error message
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

            # yes - swapped columns and numeric extra header treated as header
            (
                [
                    ['Extra', '1', 'Score', 'User'],
                    ['x', 'y', '95', 'alice'],
                ],
                ['user', 'score'],
                ['comment'],
                {'header': lms.model.constants.HeaderMode.YES},
                [(2, {'score': '95', 'user': 'alice'})],
                None,
            ),

            # yes + skip_rows - blank lines ignored, skips title line, treats next non-blank line as header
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

            # yes - typo/unmatched header errors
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

            # no - "group alice" read as data
            (
                [
                    ['group', 'alice'],
                ],
                ['group', 'user'],
                [],
                {'header': lms.model.constants.HeaderMode.NO},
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
                {'header': lms.model.constants.HeaderMode.NO},
                [
                    (1, {'group': 'group', 'user': 'user'}),
                    (2, {'group': 'g2', 'user': 'bob'}),
                ],
                None,
            ),

            # no + skip_rows - blank lines ignored, skips title line, reads remaining non-blank lines as data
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

            # detect - "group alice" treated as header (use HeaderMode.NO to read as data)
            (
                [
                    ['group', 'alice'],
                ],
                ['group', 'user'],
                [],
                {'header': lms.model.constants.HeaderMode.DETECT},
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
                {'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'group': 'g2', 'user': 'bob'})],
                None,
            ),

            # detect + skip_rows - blank lines ignored, skips title line, detects header on remaining lines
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

            # Non-default delim (comma) with out-of-order header
            (
                [
                    ['Score', 'User'],
                    ['95', 'alice'],
                ],
                ['user', 'score'],
                ['comment'],
                {'delim': ',', 'header': lms.model.constants.HeaderMode.DETECT},
                [(2, {'score': '95', 'user': 'alice'})],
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
