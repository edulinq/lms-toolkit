"""
Upload scores (and optional comments) for an assignment.
"""

import argparse
import ast
import sys
import typing

import lms.backend.instance
import lms.cli.common
import lms.cli.parser
import lms.model.backend
import lms.model.constants
import lms.model.scores
import lms.model.users
import lms.util.parse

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

    scores = _load_scores(backend, args.path, args.skip_rows, args.header)

    count = backend.courses_assignments_scores_resolve_and_upload(course_query, assignment_query, scores)

    print(f"Uploaded {count} Scores")

    return lms.cli.common.strict_check(config, (count != len(scores)),
        f"Expected to upload {len(scores)} scores, but uploaded {count}.", 3)

def _load_scores(
        backend: lms.model.backend.APIBackend,
        path: str,
        skip_rows: int,
        header: typing.Union[lms.model.constants.HeaderMode, str] = lms.model.constants.HeaderMode.DETECT,
        ) -> typing.Dict[lms.model.users.UserQuery, lms.model.scores.ScoreFragment]:
    scores = {}

    rows = lms.util.parse.read_table(path, ['user', 'score'], ['comment'], skip_rows = skip_rows, header = header)
    for (lineno, row) in rows:
        raw_user = row['user']
        user_query = backend.parse_user_query(raw_user)
        if (user_query is None):
            raise ValueError(f"File '{path}' line {lineno} has a user query that could not be parsed: '{raw_user}'.")

        raw_score = row['score']
        score = None
        if (raw_score != ''):
            try:
                score = float(ast.literal_eval(raw_score))
            except Exception:
                raise ValueError(f"File '{path}' line {lineno} has a score that cannot be converted to a number: '{raw_score}'.")  # pylint: disable=raise-missing-from

        comment = row.get('comment')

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
    )

    parser.add_argument('path', metavar = 'PATH',
        action = 'store', type = str,
        help = 'Path to a TSV file where each row has 2-3 columns: user query, score, and comment (optional).')

    return parser

if (__name__ == '__main__'):
    sys.exit(main())
