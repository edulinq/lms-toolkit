"""
Upload scores (and optional comments) for an assignment.
"""

import argparse
import ast
import sys
import typing

import edq.util.dirent

import lms.backend.instance
import lms.cli.common
import lms.cli.parser
import lms.model.backend
import lms.model.constants
import lms.model.scores
import lms.model.users

def run_cli(args: argparse.Namespace) -> int:
    """ Run the CLI. """

    config = args._config_info.application_config
    backend = lms.backend.instance.get_backend(config)

    course_query = lms.cli.common.check_required_course(backend, config)
    if (course_query is None):
        return 1

    assignment_query = lms.cli.common.check_required_assignment(backend, config)
    if (assignment_query is None):
        return 2

    scores = _load_scores(backend, args.path, args.skip_rows, delim = config.table_delim)

    count = backend.courses_assignments_scores_resolve_and_upload(course_query, assignment_query, scores)

    print(f"Uploaded {count} Scores")

    return lms.cli.common.strict_check(config, (count != len(scores)),
        f"Expected to upload {len(scores)} scores, but uploaded {count}.", 3)

def _load_scores(
        backend: lms.model.backend.APIBackend,
        path: str,
        skip_rows: bool,
        delim: typing.Union[str, None] = lms.model.constants.DEFAULT_TABLE_DELIM,
        ) -> typing.Dict[lms.model.users.UserQuery, lms.model.scores.ScoreFragment]:
    if (delim is None):
        delim = lms.model.constants.DEFAULT_TABLE_DELIM

    if (len(delim) == 0):
        raise ValueError("Table delimiter cannot be empty.")

    scores = {}

    with open(path, 'r', encoding = edq.util.dirent.DEFAULT_ENCODING) as file:
        lineno = 0
        real_rows = 0
        for line in file:
            lineno += 1

            if (line.strip() == ''):
                continue

            real_rows += 1

            if (real_rows <= skip_rows):
                continue

            parts = [part.strip() for part in line.split(delim)]
            if (len(parts) not in [2, 3]):
                raise ValueError(f"File '{path}' line {lineno} has the incorrect number of values. Expecting 2-3, found {len(parts)}.")

            user_query = backend.parse_user_query(parts[0])
            if (user_query is None):
                raise ValueError(f"File '{path}' line {lineno} has a user query that could not be parsed: '{parts[0]}'.")

            score = None
            if (parts[1] != ''):
                try:
                    score = float(ast.literal_eval(parts[1]))
                except Exception:
                    raise ValueError(f"File '{path}' line {lineno} has a score that cannot be converted to a number: '{parts[1]}'.")  # pylint: disable=raise-missing-from

            comment = None
            if (len(parts) == 3):
                comment = parts[2]

            scores[user_query] = lms.model.scores.ScoreFragment(score = score, comment = comment)

    return scores

def main() -> int:
    """ Get a parser, parse the args, and call run. """
    return run_cli(_get_parser().parse_args())

def _get_parser() -> argparse.ArgumentParser:
    """ Get the parser. """

    parser = lms.cli.parser.get_parser(__doc__.strip(),
            include_course = True,
            include_assignment = True,
            include_skip_rows = True,
            include_strict = True,
            include_table_delim = True,
    )

    parser.add_argument('path', metavar = 'PATH',
        action = 'store', type = str,
        help = 'Path to a TSV file where each row has 2-3 columns: user query, score, and comment (optional).')

    return parser

if (__name__ == '__main__'):
    sys.exit(main())
