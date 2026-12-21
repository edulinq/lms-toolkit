import typing

import edq.testing.unittest

import lms.model.backend
import lms.model.groups
import lms.model.query
import lms.model.users

class _MembershipBackend(lms.model.backend.APIBackend):  # pylint: disable=abstract-method
    """ A backend that only knows the users and groups of one course. """

    def __init__(self) -> None:  # pylint: disable=super-init-not-called
        pass

    def courses_users_list(self,
            course_id: str,
            **kwargs: typing.Any) -> typing.List[lms.model.users.CourseUser]:
        return [
            lms.model.users.CourseUser(id = '1', name = 'Alex Kim', email = 'alex.kim.1@test.edulinq.org'),
            lms.model.users.CourseUser(id = '2', name = 'Alex Kim', email = 'alex.kim.2@test.edulinq.org'),
            lms.model.users.CourseUser(id = '3', name = 'Sam Lee', email = 'sam.lee@test.edulinq.org'),
        ]

    def courses_groups_list(self,
            course_id: str,
            groupset_id: str,
            **kwargs: typing.Any) -> typing.List[lms.model.groups.Group]:
        return [
            lms.model.groups.Group(id = '10', name = 'Team 1'),
            lms.model.groups.Group(id = '11', name = 'Team 1'),
            lms.model.groups.Group(id = '12', name = 'Team 2'),
        ]

class TestResolveGroupMemberships(edq.testing.unittest.BaseTest):
    """ Test resolving group set memberships. """

    def test_resolve_group_memberships_base(self) -> None:
        """ Test that membership entries resolve to exactly one user and group, or not at all. """

        # [(user query, group query, expected (group id, user ids) or missing group name, error substring), ...]
        test_cases: typing.List[typing.Tuple[str, str, typing.Any, typing.Union[str, None]]] = [
            # Unique user and group.
            (
                'Sam Lee',
                'Team 2',
                ('12', ['3']),
                None,
            ),

            # A shared name, made unique by email.
            (
                'alex.kim.2@test.edulinq.org',
                'Team 2',
                ('12', ['2']),
                None,
            ),

            # A shared name, made unique by ID.
            (
                'Alex Kim (1)',
                'Team 2',
                ('12', ['1']),
                None,
            ),

            # A shared group name, made unique by ID.
            (
                'Sam Lee',
                'Team 1 (11)',
                ('11', ['3']),
                None,
            ),

            # A group that does not exist yet.
            (
                'Sam Lee',
                'Team 3',
                'Team 3',
                None,
            ),

            # Two users share this name.
            (
                'Alex Kim',
                'Team 2',
                None,
                'Ambiguous user query',
            ),

            # Two groups share this name.
            (
                'Sam Lee',
                'Team 1',
                None,
                'Ambiguous group query',
            ),
        ]

        backend = _MembershipBackend()

        for (i, test_case) in enumerate(test_cases):
            (raw_user, raw_group, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ('{raw_user}', '{raw_group}'):"):
                user_query = lms.model.query.parse_int_query(lms.model.users.UserQuery, raw_user)
                group_query = lms.model.query.parse_int_query(lms.model.groups.GroupQuery, raw_group, check_email = False)
                assert(user_query is not None)
                assert(group_query is not None)

                memberships = [lms.model.groups.GroupMembership(user = user_query, group = group_query)]

                try:
                    found, missing, _ = backend._resolve_group_memberships('1', '1', memberships)  # pylint: disable=protected-access
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')
                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                if (isinstance(expected, str)):
                    self.assertEqual({}, found)
                    self.assertEqual([expected], list(missing.keys()))
                    continue

                (expected_group_id, expected_user_ids) = expected
                actual = {group.get_id(): [user.get_id() for user in users] for (group, users) in found.items()}
                self.assertEqual({expected_group_id: expected_user_ids}, actual)
