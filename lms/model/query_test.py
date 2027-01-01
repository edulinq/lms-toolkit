import typing

import edq.testing.unittest

import lms.model.query
import lms.model.users

class TestQuery(edq.testing.unittest.BaseTest):
    """ Test queries. """

    def test_parse_int_query_base(self) -> None:
        """ Test parsing an int-id query. """

        # [(text, check email, check student id, expected, error substring), ...]
        test_cases = [
            # None
            (
                None,
                True,
                False,
                None,
                None,
            ),

            # Empty
            (
                '',
                True,
                False,
                None,
                None,
            ),

            # Whitespace
            (
                '  ',
                True,
                False,
                None,
                None,
            ),

            # ID
            (
                '123',
                True,
                False,
                lms.model.query.BaseQuery(id = '123'),
                None,
            ),

            # Name
            (
                'name',
                True,
                False,
                lms.model.query.BaseQuery(name = 'name'),
                None,
            ),

            # Email
            (
                'email@test.edulinq.org',
                True,
                False,
                lms.model.query.BaseQuery(email = 'email@test.edulinq.org'),
                None,
            ),

            # Label - Name
            (
                'name (123)',
                True,
                False,
                lms.model.query.BaseQuery(id = '123', name = 'name'),
                None,
            ),

            # Label - Email
            (
                'email@test.edulinq.org (123)',
                True,
                False,
                lms.model.query.BaseQuery(id = '123', email = 'email@test.edulinq.org'),
                None,
            ),

            # Don't Check Email - ID
            (
                '123',
                False,
                False,
                lms.model.query.BaseQuery(id = '123'),
                None,
            ),

            # Don't Check Email - Name
            (
                'name',
                False,
                False,
                lms.model.query.BaseQuery(name = 'name'),
                None,
            ),

            # Don't Check Email - Email
            (
                'email@test.edulinq.org',
                False,
                False,
                lms.model.query.BaseQuery(name = 'email@test.edulinq.org'),
                None,
            ),

            # Don't Check Email - Label - Name
            (
                'name (123)',
                False,
                False,
                lms.model.query.BaseQuery(id = '123', name = 'name'),
                None,
            ),

            # Don't Check Email - Label - Email
            (
                'email@test.edulinq.org (123)',
                False,
                False,
                lms.model.query.BaseQuery(id = '123', name = 'email@test.edulinq.org'),
                None,
            ),

            # Student ID - Digits
            (
                'sid:123',
                True,
                True,
                lms.model.users.UserQuery(student_id = '123'),
                None,
            ),

            # Student ID - Letters
            (
                'sid:ABC123',
                True,
                True,
                lms.model.users.UserQuery(student_id = 'ABC123'),
                None,
            ),

            # Student ID - Email
            (
                'sid:email@test.edulinq.org',
                True,
                True,
                lms.model.users.UserQuery(student_id = 'email@test.edulinq.org'),
                None,
            ),

            # Student ID - Label - Name
            (
                'name (sid:ABC123)',
                True,
                True,
                lms.model.users.UserQuery(name = 'name', student_id = 'ABC123'),
                None,
            ),

            # Student ID - Label - Email
            (
                'email@test.edulinq.org (sid:ABC123)',
                True,
                True,
                lms.model.users.UserQuery(email = 'email@test.edulinq.org', student_id = 'ABC123'),
                None,
            ),

            # Check Student ID - ID
            (
                '123',
                True,
                True,
                lms.model.users.UserQuery(id = '123'),
                None,
            ),

            # Check Student ID - Name
            (
                'ABC123',
                True,
                True,
                lms.model.users.UserQuery(name = 'ABC123'),
                None,
            ),

            # Don't Check Student ID
            (
                'sid:123',
                True,
                False,
                lms.model.query.BaseQuery(name = 'sid:123'),
                None,
            ),

            # Error - Student ID - Empty
            (
                'sid:',
                True,
                True,
                None,
                'Student ID is malformed',
            ),

            # Student ID - Space
            (
                'sid:ABC 123',
                True,
                True,
                lms.model.users.UserQuery(student_id = 'ABC 123'),
                None,
            ),

            # Student ID - Space After Prefix
            (
                'sid: ABC123',
                True,
                True,
                lms.model.users.UserQuery(student_id = 'ABC123'),
                None,
            ),

            # Student ID - Label - Space After Prefix
            (
                'name (sid: ABC123)',
                True,
                True,
                lms.model.users.UserQuery(name = 'name', student_id = 'ABC123'),
                None,
            ),

            # Student ID - Label - Parentheses
            (
                'name (sid:21(A))',
                True,
                True,
                lms.model.users.UserQuery(name = 'name', student_id = '21(A)'),
                None,
            ),

            # Error - Student ID - Blank
            (
                'name (sid: )',
                True,
                True,
                None,
                'Student ID is malformed',
            ),

            # Error - Student ID - Label - Empty
            (
                'name (sid:)',
                True,
                True,
                None,
                'Student ID is malformed',
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (text, check_email, check_student_id, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ('{text}'):"):
                query_type = lms.model.query.BaseQuery
                if (check_student_id):
                    query_type = lms.model.users.UserQuery

                try:
                    actual = lms.model.query.parse_int_query(query_type, text, check_email, check_student_id)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')
                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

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

            # Student ID
            (
                lms.model.users.UserQuery(student_id = 'ABC123'),
                lms.model.users.UserQuery(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123'),
                True,
            ),
            (
                lms.model.users.UserQuery(name = 'name', student_id = 'ABC123'),
                lms.model.users.UserQuery(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123'),
                True,
            ),
            (
                lms.model.users.UserQuery(student_id = 'ABC123'),
                lms.model.users.ServerUser(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123'),
                True,
            ),
            (
                lms.model.users.UserQuery(student_id = 'ABC123'),
                lms.model.users.ServerUser(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123').to_query(),
                True,
            ),
            (
                lms.model.users.UserQuery(student_id = 'ZZZZ'),
                lms.model.users.UserQuery(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123'),
                False,
            ),
            (
                lms.model.users.UserQuery(name = 'ZZZZ', student_id = 'ABC123'),
                lms.model.users.UserQuery(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123'),
                False,
            ),
            (
                lms.model.users.UserQuery(student_id = 'ABC123'),
                lms.model.users.UserQuery(id = '123'),
                False,
            ),

            # Student ID - Not Confused With Other Fields
            (
                lms.model.users.UserQuery(student_id = '123'),
                lms.model.users.UserQuery(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123'),
                False,
            ),
            (
                lms.model.users.UserQuery(id = 'ABC123'),
                lms.model.users.UserQuery(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123'),
                False,
            ),
            (
                lms.model.users.UserQuery(name = 'ABC123'),
                lms.model.users.UserQuery(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123'),
                False,
            ),
            (
                lms.model.users.UserQuery(student_id = 'email@test.edulinq.org'),
                lms.model.users.UserQuery(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123'),
                False,
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (query, target, expected) = test_case

            with self.subTest(msg = f"Case {i} ('{query}' vs '{target}'):"):
                actual = query.match(target)
                self.assertEqual(expected, actual)

    def test_user_query_student_id_base(self) -> None:
        """ Test the text, equality, and serialization of user queries with student IDs. """

        user = lms.model.users.ServerUser(id = '123', name = 'name', email = 'email@test.edulinq.org', student_id = 'ABC123')

        # [(query, equal query, expected text, expected dict), ...]
        test_cases = [
            # Student ID
            (
                lms.model.users.UserQuery(student_id = 'ABC123'),
                lms.model.users.UserQuery(student_id = 'ABC123'),
                'sid:ABC123',
                {'id': None, 'name': None, 'email': None, 'student_id': 'ABC123'},
            ),

            # Label
            (
                lms.model.users.UserQuery(name = 'name', student_id = 'ABC123'),
                lms.model.users.UserQuery(name = 'name', student_id = 'ABC123'),
                'name (sid:ABC123)',
                {'id': None, 'name': 'name', 'email': None, 'student_id': 'ABC123'},
            ),

            # Resolved queries are identified by their LMS ID, so the student ID is only used for matching.
            (
                user.to_query(),
                lms.model.users.UserQuery(id = '123', name = 'name', email = 'email@test.edulinq.org'),
                'email@test.edulinq.org (123)',
                {'id': '123', 'name': 'name', 'email': 'email@test.edulinq.org'},
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (query, equal_query, expected_text, expected_dict) = test_case

            with self.subTest(msg = f"Case {i} ('{query}'):"):
                self.assertEqual(expected_text, str(query))
                self.assertEqual(expected_dict, query.to_dict())

                self.assertEqual(query, equal_query)
                self.assertEqual(hash(query), hash(equal_query))
                self.assertNotEqual(query, lms.model.users.UserQuery(student_id = 'ZZZZ'))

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

            # Multiple Matches - Student ID
            (
                lms.model.users.UserQuery(student_id = 'ABC123'),
                [
                    lms.model.users.UserQuery(id = '4', student_id = 'ABC123'),
                    lms.model.users.UserQuery(id = '5', student_id = 'ABC123'),
                ],
                {},
                None,
                "Ambiguous search query ('sid:ABC123'), found multiple matches",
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
