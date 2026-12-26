import re
import typing

import edq.testing.unittest
import edq.util.dirent

import lms.util.parse

class TestParse(edq.testing.unittest.BaseTest):
    """ Test parsing helpers. """

    def test_read_table_base(self) -> None:
        """ Test reading table files with optional headers and column ordering. """

        # [(contents, required_columns, optional_columns, skip_rows, expected, error_substring), ...]
        test_cases: typing.List[typing.Tuple[
            str,
            typing.List[str],
            typing.List[str],
            int,
            typing.List[typing.Tuple[int, typing.Dict[str, str]]],
            typing.Union[str, None],
        ]] = [
            # Empty file
            (
                '',
                ['user', 'score'],
                ['comment'],
                0,
                [],
                None,
            ),

            # No header - all columns in order
            (
                'alice@test.edulinq.org\t1.0\tgood\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # No header - optional column omitted
            (
                'alice@test.edulinq.org\t1.0\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # No header - trailing tab keeps empty value
            (
                'alice@test.edulinq.org\t\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'alice@test.edulinq.org', 'score': ''})],
                None,
            ),

            # No header - single matching cell is not treated as a header
            (
                'user\t1.0\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'user', 'score': '1.0'})],
                None,
            ),
            (
                'alice@test.edulinq.org\t1.0\tcomment\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(1, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'comment'})],
                None,
            ),

            # No header - wrong column count
            (
                '1.0\n',
                ['user', 'score'],
                ['comment'],
                0,
                [],
                'incorrect number of values. Expecting 2-3, found 1.',
            ),
            (
                'alice@test.edulinq.org\t1.0\tfoo\textra\n',
                ['user', 'score'],
                ['comment'],
                0,
                [],
                'incorrect number of values. Expecting 2-3, found 4.',
            ),

            # Header - all columns in order (case-insensitive)
            (
                'User\tSCORE\tcomment\nalice@test.edulinq.org\t1.0\tgood\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header - all columns out of order
            (
                'Comment\tScore\tUser\ngood\t1.0\talice@test.edulinq.org\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header - missing optional column, in order
            (
                'User\tScore\nalice@test.edulinq.org\t1.0\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header - missing optional column, out of order
            (
                'Score\tUser\n1.0\talice@test.edulinq.org\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header - missing required column, in order
            (
                'User\tComment\nalice@test.edulinq.org\tgood\n',
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 is missing required column(s): ['score'].",
            ),

            # Header - missing required column, out of order
            (
                'Comment\tUser\ngood\talice@test.edulinq.org\n',
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 is missing required column(s): ['score'].",
            ),

            # Header - extra columns, in order
            (
                'User\tScore\tExtra\tComment\nalice@test.edulinq.org\t1.0\tignore\tgood\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header - extra columns, out of order
            (
                'Extra\tComment\tScore\tUser\nignore\tgood\t1.0\talice@test.edulinq.org\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0', 'comment': 'good'})],
                None,
            ),

            # Header - duplicate known column
            (
                'User\tUser\tScore\nalice\tbob\t1.0\n',
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 1 has duplicate column: 'user'.",
            ),

            # Header - data row omits trailing optional column
            (
                'User\tScore\tComment\nalice@test.edulinq.org\t1.0\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header - data row missing required column
            (
                'Comment\tUser\tScore\ngood\talice@test.edulinq.org\n',
                ['user', 'score'],
                ['comment'],
                0,
                [],
                "line 2 is missing required column 'score'.",
            ),

            # Header - data row has trailing empty value beyond header
            (
                'User\tScore\nalice@test.edulinq.org\t1.0\t\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(2, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # Header - data row has more columns than header
            (
                'User\tScore\nalice@test.edulinq.org\t1.0\textra\n',
                ['user', 'score'],
                ['comment'],
                0,
                [],
                'incorrect number of values. Expecting 2, found 3.',
            ),

            # Blank lines preserve real line numbers
            (
                '\n\nUser\tScore\n\n\nalice@test.edulinq.org\t1.0\n\n',
                ['user', 'score'],
                ['comment'],
                0,
                [(6, {'user': 'alice@test.edulinq.org', 'score': '1.0'})],
                None,
            ),

            # skip_rows skips non-blank header row and uses positional parsing
            (
                '\nUser\tScore\tComment\n\n1.0\n',
                ['user', 'score'],
                ['comment'],
                1,
                [],
                'line 4 has the incorrect number of values. Expecting 2-3, found 1.',
            ),

            # No optional columns - exact count error message
            (
                'group-1\n',
                ['group', 'user'],
                [],
                0,
                [],
                'incorrect number of values. Expecting 2, found 1.',
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (contents, required_columns, optional_columns, skip_rows, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i}:"):
                path = edq.util.dirent.get_temp_path(suffix = '.tsv')
                edq.util.dirent.write_file(path, contents, strip = False, newline = False)

                if (error_substring is not None):
                    with self.assertRaisesRegex(ValueError, re.escape(error_substring)):
                        lms.util.parse.read_table(path, required_columns, optional_columns, skip_rows = skip_rows)
                else:
                    actual = lms.util.parse.read_table(path, required_columns, optional_columns, skip_rows = skip_rows)
                    self.assertEqual(expected, actual)
