import os
import tempfile

import edq.testing.unittest

import lms.util.parse

class TestParse(edq.testing.unittest.BaseTest):
    """ Test parsing utilities. """

    def test_parse_table_optional_header(self) -> None:
        """ Test parse_table across header and column ordering corner cases. """

        # [(name, content, expected_or_error), ...]
        test_cases = [
            # No Header (all columns)
            (
                'no_header_all',
                "alice\t9.5\tgood\n",
                [(1, {'user': 'alice', 'score': '9.5', 'comment': 'good'})],
            ),

            # No Header (missing optional column)
            (
                'no_header_missing_optional',
                "alice\t9.5\n",
                [(1, {'user': 'alice', 'score': '9.5', 'comment': None})],
            ),

            # Missing Columns - In Order (optional column omitted in header)
            (
                'missing_optional_in_order',
                "User\tScore\nalice\t9.5\n",
                [(2, {'user': 'alice', 'score': '9.5'})],
            ),

            # Missing Columns - Out of Order (optional column omitted in header)
            (
                'missing_optional_out_of_order',
                "Score\tUser\n9.5\talice\n",
                [(2, {'score': '9.5', 'user': 'alice'})],
            ),

            # Missing Columns - In Order (required column missing -> error)
            (
                'missing_required_in_order',
                "User\tComment\nalice\tgood\n",
                ValueError,
            ),

            # Missing Columns - Out of Order (required column missing -> error)
            (
                'missing_required_out_of_order',
                "Comment\tUser\ngood\talice\n",
                ValueError,
            ),

            # All Columns - In Order
            (
                'all_columns_in_order',
                "User\tScore\tComment\nalice\t9.5\tgood\n",
                [(2, {'user': 'alice', 'score': '9.5', 'comment': 'good'})],
            ),

            # All Columns - Out of Order
            (
                'all_columns_out_of_order',
                "Comment\tScore\tUser\ngood\t9.5\talice\n",
                [(2, {'comment': 'good', 'score': '9.5', 'user': 'alice'})],
            ),

            # Extra Columns - In Order
            (
                'extra_columns_in_order',
                "User\tScore\tComment\tExtra\nalice\t9.5\tgood\tignored\n",
                [(2, {'user': 'alice', 'score': '9.5', 'comment': 'good'})],
            ),

            # Extra Columns - Out of Order
            (
                'extra_columns_out_of_order',
                "Extra1\tComment\tUser\tScore\tExtra2\nx\tgood\talice\t9.5\ty\n",
                [(2, {'comment': 'good', 'user': 'alice', 'score': '9.5'})],
            ),

            # Duplicate Header Column -> error
            (
                'duplicate_header',
                "User\tUser\tScore\nalice\tbob\t9.5\n",
                ValueError,
            ),
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            for (name, content, expected) in test_cases:
                with self.subTest(msg = name):
                    path = os.path.join(temp_dir, f"{name}.tsv")
                    with open(path, 'w', encoding = 'utf-8') as file:
                        file.write(content)

                    if (expected is ValueError):
                        with self.assertRaises(ValueError):
                            lms.util.parse.parse_table(path, ['user', 'score'], optional_columns = ['comment'])
                    else:
                        actual = lms.util.parse.parse_table(path, ['user', 'score'], optional_columns = ['comment'])
                        self.assertEqual(expected, actual)
