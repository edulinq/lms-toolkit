import typing

import edq.testing.unittest

import lms.model.assignments
import lms.model.base
import lms.model.constants
import lms.model.courses
import lms.model.users

class TestBaseType(edq.testing.unittest.BaseTest):
    """ Test functonality of types derived from the base type. """

    # JSON Dict

    def test_as_json_dict_base(self) -> None:
        """ Test converting to a JSON dict. """

        # [(input, kwargs, expected), ...]
        test_cases = [
            # Base
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {},
                {
                    'email': None,
                    'id': '123',
                    'name': 'Alice',
                },
            ),
            (
                lms.model.assignments.Assignment(id = '123', name = 'Assignment 1', extra = 'abc'),
                {},
                {
                    'id': '123',
                    'name': 'Assignment 1',
                    'close_date': None,
                    'description': None,
                    'due_date': None,
                    'open_date': None,
                    'points_possible': None,
                },
            ),
            (
                lms.model.courses.Course(id = '123', name = 'Course 1', extra = 'abc'),
                {},
                {
                    'id': '123',
                    'name': 'Course 1',
                },
            ),

            # Extra Fields
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {
                    'include_extra_fields': True,
                },
                {
                    'email': None,
                    'id': '123',
                    'name': 'Alice',
                    'extra': 'abc',
                },
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (value, kwargs, expected) = test_case

            with self.subTest(msg = f"Case {i} ('{value}'):"):
                actual = value.as_json_dict(**kwargs)
                self.assertJSONDictEqual(expected, actual)

    def test_from_json_dict_base(self) -> None:
        """ Test converting from a JSON dict. """

        # [(input, kwargs, expected), ...]
        test_cases: typing.List[typing.Tuple[
            typing.Dict[str, typing.Any],
            typing.Dict[str, typing.Any],
            lms.model.base.BaseType,
        ]] = [
            # Base - User
            (
                {
                    'email': None,
                    'id': '123',
                    'name': 'Alice',
                },
                {},
                lms.model.users.ServerUser(id = '123', name = 'Alice'),
            ),
            (
                {
                    'id': '123',
                    'name': 'Assignment 1',
                },
                {},
                lms.model.assignments.Assignment(id = '123', name = 'Assignment 1'),
            ),
            (
                {
                    'id': '123',
                    'name': 'Course 1',
                },
                {},
                lms.model.courses.Course(id = '123', name = 'Course 1'),
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (value, kwargs, expected) = test_case

            with self.subTest(msg = f"Case {i} ('{value}'):"):
                actual = type(expected).from_json_dict(value, **kwargs)
                self.assertJSONEqual(expected, actual)

    def test_json_dict_cyclic_serialization(self) -> None:
        """ Test converting to a JSON dict and back to an object. """

        # [(input, kwargs), ...]
        test_cases = [
            # Base
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {},
            ),
            (
                lms.model.assignments.Assignment(id = '123', name = 'Assignment 1', extra = 'abc'),
                {},
            ),
            (
                lms.model.courses.Course(id = '123', name = 'Course 1', extra = 'abc'),
                {},
            ),

            # Extra Fields
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {
                    'include_extra_fields': True,
                },
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (value, kwargs) = test_case

            with self.subTest(msg = f"Case {i} ('{value}'):"):
                json_dict = value.as_json_dict(**kwargs)
                new_value = type(value).from_json_dict(json_dict, **kwargs)
                self.assertJSONEqual(value, new_value)

    # Text Rows

    def test_as_text_rows_base(self) -> None:
        """ Test converting to text rows. """

        # [(input, kwargs, expected), ...]
        test_cases = [
            # Base
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {},
                [
                    'id: 123',
                    'name: Alice',
                    'email: ',
                ],
            ),
            (
                lms.model.assignments.Assignment(id = '123', name = 'Assignment 1', extra = 'abc'),
                {},
                [
                    'id: 123',
                    'name: Assignment 1',
                    'description: ',
                    'open_date: ',
                    'close_date: ',
                    'due_date: ',
                    'points_possible: ',
                ],
            ),
            (
                lms.model.courses.Course(id = '123', name = 'Course 1', extra = 'abc'),
                {},
                [
                    'id: 123',
                    'name: Course 1',
                ],
            ),

            # Extra Fields
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {
                    'include_extra_fields': True,
                },
                [
                    'id: 123',
                    'name: Alice',
                    'email: ',
                    'extra: abc',
                ],
            ),

            # Skip Headers
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {
                    'skip_headers': True,
                },
                [
                    '123',
                    'Alice',
                    '',
                ],
            ),

            # Pretty Headers
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {
                    'pretty_headers': True,
                },
                [
                    'Id: 123',
                    'Name: Alice',
                    'Email: ',
                ],
            ),

            # Skip Pretty Headers
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {
                    'skip_headers': True,
                    'pretty_headers': True,
                },
                [
                    '123',
                    'Alice',
                    '',
                ],
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (value, kwargs, expected) = test_case

            with self.subTest(msg = f"Case {i} ('{value}'):"):
                actual = value.as_text_rows(**kwargs)
                self.assertJSONListEqual(expected, actual)

    # Table Rows

    def test_as_table_rows_base(self) -> None:
        """ Test converting to table rows. """

        # [(input, kwargs, expected), ...]
        test_cases = [
            # Base
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {},
                [[
                    '123',
                    'Alice',
                    '',
                ]],
            ),
            (
                lms.model.assignments.Assignment(id = '123', name = 'Assignment 1', extra = 'abc'),
                {},
                [[
                    '123',
                    'Assignment 1',
                    '',
                    '',
                    '',
                    '',
                    '',
                ]],
            ),
            (
                lms.model.courses.Course(id = '123', name = 'Course 1', extra = 'abc'),
                {},
                [[
                    '123',
                    'Course 1',
                ]],
            ),

            # Extra Fields
            (
                lms.model.users.ServerUser(id = '123', name = 'Alice', extra = 'abc'),
                {
                    'include_extra_fields': True,
                },
                [[
                    '123',
                    'Alice',
                    '',
                    'abc',
                ]],
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (value, kwargs, expected) = test_case

            with self.subTest(msg = f"Case {i} ('{value}'):"):
                actual = value.as_table_rows(**kwargs)
                self.assertJSONEqual(expected, actual)

    def test_base_list_to_output_format_table_delim(self) -> None:
        """ Test table delimiter handling in base_list_to_output_format. """

        values = [
            lms.model.courses.Course(id = '123', name = 'Course 1'),
            lms.model.courses.Course(id = '456', name = 'Course 2'),
        ]

        # [(values, output_format, kwargs, expected), ...]
        test_cases: typing.List[typing.Tuple[
            typing.Sequence[lms.model.base.BaseType],
            lms.model.constants.OutputFormat,
            typing.Dict[str, typing.Any],
            str,
        ]] = [
            # Default tab delimiter
            (
                values,
                lms.model.constants.OutputFormat.TABLE,
                {},
                "id\tname\n123\tCourse 1\n456\tCourse 2",
            ),
            # Explicit None falls back to default tab
            (
                values,
                lms.model.constants.OutputFormat.TABLE,
                {
                    'table_delim': None,
                },
                "id\tname\n123\tCourse 1\n456\tCourse 2",
            ),
            # Comma delimiter
            (
                values,
                lms.model.constants.OutputFormat.TABLE,
                {
                    'table_delim': ',',
                },
                "id,name\n123,Course 1\n456,Course 2",
            ),
            # Pipe delimiter with skip_headers
            (
                values,
                lms.model.constants.OutputFormat.TABLE,
                {
                    'table_delim': '|',
                    'skip_headers': True,
                },
                "123|Course 1\n456|Course 2",
            ),
            # Multi-char delimiter with pretty_headers
            (
                values,
                lms.model.constants.OutputFormat.TABLE,
                {
                    'table_delim': ' | ',
                    'pretty_headers': True,
                },
                "Id | Name\n123 | Course 1\n456 | Course 2",
            ),
            # Empty list with custom delimiter
            (
                [],
                lms.model.constants.OutputFormat.TABLE,
                {
                    'table_delim': ',',
                },
                '',
            ),
            # Non-table text format ignores table_delim
            (
                [values[0]],
                lms.model.constants.OutputFormat.TEXT,
                {
                    'table_delim': ',',
                },
                "id: 123\nname: Course 1",
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (case_values, output_format, kwargs, expected) = test_case

            with self.subTest(msg = f"Case {i}:"):
                actual = lms.model.base.base_list_to_output_format(case_values, output_format, **kwargs)
                self.assertEqual(expected, actual)

    def test_base_list_to_table_empty_delim(self) -> None:
        """ Verify that an empty table delimiter raises a ValueError. """

        values = [lms.model.courses.Course(id = '123', name = 'Course 1')]
        with self.assertRaisesRegex(ValueError, "Table delimiter cannot be empty."):
            lms.model.base.base_list_to_table(values, delim = '')
