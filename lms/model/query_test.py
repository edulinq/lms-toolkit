import typing

import edq.testing.unittest

import lms.model.query

class TestQuery(edq.testing.unittest.BaseTest):
    """ Test queries. """

    def test_parse_int_query_base(self) -> None:
        """ Test parsing an int-id query. """

        # [(text, check email, expected), ...]
        test_cases = [
            # None
            (
                None,
                True,
                None,
            ),

            # Empty
            (
                '',
                True,
                None,
            ),

            # Whitespace
            (
                '  ',
                True,
                None,
            ),

            # ID
            (
                '123',
                True,
                lms.model.query.BaseQuery(id = '123'),
            ),

            # Name
            (
                'name',
                True,
                lms.model.query.BaseQuery(name = 'name'),
            ),

            # Email
            (
                'email@test.edulinq.org',
                True,
                lms.model.query.BaseQuery(email = 'email@test.edulinq.org'),
            ),

            # Label - Name
            (
                'name (123)',
                True,
                lms.model.query.BaseQuery(id = '123', name = 'name'),
            ),

            # Label - Email
            (
                'email@test.edulinq.org (123)',
                True,
                lms.model.query.BaseQuery(id = '123', email = 'email@test.edulinq.org'),
            ),

            # Don't Check Email - ID
            (
                '123',
                False,
                lms.model.query.BaseQuery(id = '123'),
            ),

            # Don't Check Email - Name
            (
                'name',
                False,
                lms.model.query.BaseQuery(name = 'name'),
            ),

            # Don't Check Email - Email
            (
                'email@test.edulinq.org',
                False,
                lms.model.query.BaseQuery(name = 'email@test.edulinq.org'),
            ),

            # Don't Check Email - Label - Name
            (
                'name (123)',
                False,
                lms.model.query.BaseQuery(id = '123', name = 'name'),
            ),

            # Don't Check Email - Label - Email
            (
                'email@test.edulinq.org (123)',
                False,
                lms.model.query.BaseQuery(id = '123', name = 'email@test.edulinq.org'),
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (text, check_email, expected) = test_case

            with self.subTest(msg = f"Case {i} ('{text}'):"):
                actual = lms.model.query.parse_int_query(lms.model.query.BaseQuery, text, check_email)
                self.assertJSONEqual(expected, actual)

    def test_match_base(self) -> None:
        """ Test base matching. """

        # [(query, target, expected), ...]
        test_cases = [
            # Exact Match
            (
                lms.model.query.BaseQuery(id = '123'),
                lms.model.query.BaseQuery(id = '123'),
                True,
            ),
            (
                lms.model.query.BaseQuery(name = 'name'),
                lms.model.query.BaseQuery(name = 'name'),
                True,
            ),
            (
                lms.model.query.BaseQuery(email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(email = 'email@test.edulinq.org'),
                True,
            ),
            (
                lms.model.query.BaseQuery(id = '123', name = 'name'),
                lms.model.query.BaseQuery(id = '123', name = 'name'),
                True,
            ),
            (
                lms.model.query.BaseQuery(id = '123', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(id = '123', email = 'email@test.edulinq.org'),
                True,
            ),
            (
                lms.model.query.BaseQuery(name = 'name', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(name = 'name', email = 'email@test.edulinq.org'),
                True,
            ),
            (
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                True,
            ),

            # Subset Match
            (
                lms.model.query.BaseQuery(id = '123'),
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                True,
            ),
            (
                lms.model.query.BaseQuery(name = 'name'),
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                True,
            ),
            (
                lms.model.query.BaseQuery(email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                True,
            ),

            # Incomplete Mismatch
            (
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(id = '123'),
                False,
            ),
            (
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(name = 'name'),
                False,
            ),
            (
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(email = 'email@test.edulinq.org'),
                False,
            ),

            # Partial Mismatch
            (
                lms.model.query.BaseQuery(id = '999', name = 'name', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                False,
            ),
            (
                lms.model.query.BaseQuery(id = '123', name = 'ZZZZ', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                False,
            ),
            (
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'ZZZZZ@test.edulinq.org'),
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                False,
            ),

            # Full Mismatch
            (
                lms.model.query.BaseQuery(id = '123'),
                lms.model.query.BaseQuery(id = '999'),
                False,
            ),
            (
                lms.model.query.BaseQuery(name = 'name'),
                lms.model.query.BaseQuery(name = 'ZZZZ'),
                False,
            ),
            (
                lms.model.query.BaseQuery(email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(email = 'ZZZZZ@test.edulinq.org'),
                False,
            ),
            (
                lms.model.query.BaseQuery(id = '123', name = 'name'),
                lms.model.query.BaseQuery(id = '999', name = 'ZZZZ'),
                False,
            ),
            (
                lms.model.query.BaseQuery(id = '123', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(id = '999', email = 'ZZZZZ@test.edulinq.org'),
                False,
            ),
            (
                lms.model.query.BaseQuery(name = 'name', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(name = 'ZZZZ', email = 'ZZZZZ@test.edulinq.org'),
                False,
            ),
            (
                lms.model.query.BaseQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                lms.model.query.BaseQuery(id = '999', name = 'ZZZZ', email = 'ZZZZZ@test.edulinq.org'),
                False,
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (query, target, expected) = test_case

            with self.subTest(msg = f"Case {i} ('{query}' vs '{target}'):"):
                actual = query.match(target)
                self.assertEqual(expected, actual)

    def test_match_one_base(self) -> None:
        """ Test finding the single target that matches a query. """

        unique = lms.model.query.BaseQuery(id = '1', name = 'Unique Name', email = 'unique@test.edulinq.org')
        dup_1 = lms.model.query.BaseQuery(id = '2', name = 'Dup Name', email = 'dup-1@test.edulinq.org')
        dup_2 = lms.model.query.BaseQuery(id = '3', name = 'Dup Name', email = 'dup-2@test.edulinq.org')

        targets = [unique, dup_1, dup_2]

        # [(query, targets, labels, expected, error substring), ...]
        test_cases: typing.List[typing.Tuple[
            lms.model.query.BaseQuery,
            typing.List[lms.model.query.BaseQuery],
            typing.Dict[str, str],
            typing.Union[lms.model.query.BaseQuery, None],
            typing.Union[str, None],
        ]] = [
            # Single Match
            (
                lms.model.query.BaseQuery(name = 'Unique Name'),
                targets,
                {},
                unique,
                None,
            ),

            # Duplicate Name - Unique ID
            (
                lms.model.query.BaseQuery(id = '2', name = 'Dup Name'),
                targets,
                {},
                dup_1,
                None,
            ),

            # Duplicate Name - Unique Email
            (
                lms.model.query.BaseQuery(name = 'Dup Name', email = 'dup-2@test.edulinq.org'),
                targets,
                {},
                dup_2,
                None,
            ),

            # No Match
            (
                lms.model.query.BaseQuery(name = 'ZZZZ'),
                targets,
                {},
                None,
                None,
            ),

            # No Targets
            (
                lms.model.query.BaseQuery(name = 'Unique Name'),
                [],
                {},
                None,
                None,
            ),

            # Multiple Matches - Default Labels
            (
                lms.model.query.BaseQuery(name = 'Dup Name'),
                targets,
                {},
                None,
                "Ambiguous search query ('Dup Name'), found multiple matches in targets:"
                + " ['dup-1@test.edulinq.org (2)', 'dup-2@test.edulinq.org (3)'].",
            ),

            # Multiple Matches - Custom Labels
            (
                lms.model.query.BaseQuery(name = 'Dup Name'),
                targets,
                {'query_label': 'student', 'targets_label': 'course users'},
                None,
                "Ambiguous student query ('Dup Name'), found multiple matches in course users:"
                + " ['dup-1@test.edulinq.org (2)', 'dup-2@test.edulinq.org (3)'].",
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (query, case_targets, labels, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ('{query}'):"):
                try:
                    actual = lms.model.query.match_one(query, case_targets, **labels)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')
                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertIs(expected, actual)
