"""
Customize an argument parser for LMS Toolkit.
"""

import argparse
import typing

import edq.core.argparser
import edq.net.settings
import edq.util.reflection

import lms
import lms.model.config
import lms.model.constants
import lms.util.net

CONFIG_FILENAME: str = 'edq-lms.json'
ENV_CONFIG_PREFIX: str = 'EDQLMS__'
DEFAULT_ENCRYPTION_KEY: str = 'EDQLMS'

DEFAULT_SKIP_ROWS: int = 0
DEFAULT_HEADER_MODE: str = lms.model.constants.HeaderMode.DETECT.value

_set_exchanges_clean_response_func: bool = True  # pylint: disable=invalid-name
"""
Whether to set the exchanges clean function when creating the parser.
This may be disabled for testing.
"""

def get_parser(description: str,
        include_server: bool = True,
        include_auth: bool = True,
        include_output_format: bool = False,
        include_course: bool = False,
        include_assignment: bool = False,
        include_quiz: bool = False,
        include_user: bool = False,
        include_groupset: bool = False,
        include_group: bool = False,
        include_net: bool = True,
        include_skip_rows: bool = False,
        include_strict: bool = False,
        ) -> argparse.ArgumentParser:
    """
    Get an argument parser specialized for LMS Toolkit.
    """

    # Set config options.
    edq.config.settings.set_config_filename(CONFIG_FILENAME)
    edq.config.settings.set_application_config_class(lms.model.config.Config)
    edq.config.settings.set_env_prefix(ENV_CONFIG_PREFIX)
    edq.config.settings.set_default_encryption_key(DEFAULT_ENCRYPTION_KEY)

    parser = edq.core.argparser.get_default_parser(
            description,
            version = f"v{lms.__version__}",
            include_net = include_net,
    )

    # Ensure that responses are cleaned as LMS responses.
    if (include_net):
        if (_set_exchanges_clean_response_func):
            edq.net.settings.set_exchanges_clean_response_func(edq.util.reflection.get_qualified_name(lms.util.net.clean_lms_response))

    if (include_server):
        group = parser.add_argument_group('server options')

        group.add_argument('--server', dest = 'server',
            action = 'store', type = str, default = None,
            help = 'The address of the LMS server to connect to.')

        group.add_argument('--server-type', dest = 'backend_type',
            action = 'store', type = str,
            default = None,
            choices = [choice.value for choice in lms.model.constants.BackendType],
            help = 'The type of LMS being connected to (this can normally be guessed from the server address).')

    if (include_auth):
        group = parser.add_argument_group('authentication options')

        group.add_argument('--auth-user', dest = 'auth_user',
            action = 'store', type = str, default = None,
            help = 'The user to authenticate with.')

        group.add_argument('--auth-password', dest = 'auth_password',
            action = 'store', type = str, default = None,
            help = 'The password to authenticate with.')

        group.add_argument('--auth-token', dest = 'auth_token',
            action = 'store', type = str, default = None,
            help = 'The token to authenticate with.')

    if (include_course):
        parser.add_argument('--course', dest = 'course',
            action = 'store', type = str, default = None,
            help = 'The course to target for this operation.')

    if (include_assignment):
        parser.add_argument('--assignment', dest = 'assignment',
            action = 'store', type = str, default = None,
            help = 'The assignment to target for this operation.')

    if (include_quiz):
        parser.add_argument('--quiz', dest = 'quiz',
            action = 'store', type = str, default = None,
            help = 'The quiz to target for this operation.')

    if (include_user):
        parser.add_argument('--user', dest = 'user',
            action = 'store', type = str, default = None,
            help = 'The user to target for this operation.')

    if (include_groupset):
        parser.add_argument('--groupset', dest = 'groupset',
            action = 'store', type = str, default = None,
            help = 'The group set to target for this operation.')

    if (include_group):
        parser.add_argument('--group', dest = 'group',
            action = 'store', type = str, default = None,
            help = 'The group to target for this operation.')

    if (include_output_format):
        group = parser.add_argument_group('output formatting options')

        group.add_argument('--format', dest = 'output_format',
            action = 'store', type = str,
            default = lms.model.constants.OutputFormat.TEXT.value,
            choices = [choice.value for choice in lms.model.constants.OutputFormat],
            help = 'The format to display the output as (default: %(default)s).')

        group.add_argument('--include-extra-fields', dest = 'include_extra_fields',
            action = 'store_true', default = False,
            help = 'Include non-common (usually LMS-specific) fields in results (default: %(default)s).')

        group.add_argument('--pretty-headers', dest = 'pretty_headers',
            action = 'store_true', default = False,
            help = 'When displaying headers, try to make them look "pretty" (default: %(default)s).')

        group.add_argument('--skip-headers', dest = 'skip_headers',
            action = 'store_true', default = False,
            help = 'Skip headers when outputting results, will not apply to all formats (default: %(default)s).')

    if (include_skip_rows):
        parser.add_argument('--skip-rows', dest = 'skip_rows',
            action = 'store', type = int, default = DEFAULT_SKIP_ROWS,
            help = 'Number of non-empty lines to skip at the top. Blank lines are ignored and not counted.')

        parser.add_argument('--header', dest = 'header',
            action = 'store', type = str,
            default = DEFAULT_HEADER_MODE,
            choices = [choice.value for choice in lms.model.constants.HeaderMode],
            help = ("How to handle a header row: "
                    + "'detect' guesses a header when --skip-rows is 0 (default), "
                    + "'yes' treats the first non-empty line after skipping as a header, "
                    + "'no' treats every non-empty line after skipping as data."))

    if (include_strict):
        parser.add_argument('--strict', dest = 'strict',
            action = 'store_true', default = False,
            help = 'Enable strict mode, which is stricter about what counts as an error (default: %(default)s).')

    return typing.cast(argparse.ArgumentParser, parser)
