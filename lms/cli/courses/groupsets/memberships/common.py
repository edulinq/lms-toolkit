import typing

import lms.model.backend
import lms.model.constants
import lms.model.groups
import lms.util.parse

def load_group_memberships(
        backend: lms.model.backend.APIBackend,
        path: str,
        skip_rows: int,
        header: typing.Union[lms.model.constants.HeaderMode, str] = lms.model.constants.HeaderMode.DETECT,
        ) -> typing.List[lms.model.groups.GroupMembership]:
    """
    Read a group membership TSV file using the requested header mode ('detect', 'yes', or 'no').
    Header names are matched ignoring case; without a header, columns must be ordered as group followed by user.
    Blank lines are skipped while keeping real 1-based line numbers, and skip_rows counts non-empty lines to skip.
    Returns a list of GroupMembership objects parsed from the file.
    """

    memberships: typing.List[lms.model.groups.GroupMembership] = []

    rows = lms.util.parse.read_table(path, ['group', 'user'], skip_rows = skip_rows, header = header)
    for (lineno, row) in rows:
        raw_group = row['group']
        group_query = backend.parse_group_query(raw_group)
        if (group_query is None):
            raise ValueError(f"File '{path}' line {lineno} has a group query that could not be parsed: '{raw_group}'.")

        raw_user = row['user']
        user_query = backend.parse_user_query(raw_user)
        if (user_query is None):
            raise ValueError(f"File '{path}' line {lineno} has a user query that could not be parsed: '{raw_user}'.")

        memberships.append(lms.model.groups.GroupMembership(group = group_query, user = user_query))

    return memberships
