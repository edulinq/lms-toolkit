import typing

import edq.util.dirent

import lms.model.constants

DEFAULT_TABLE_DELIM: str = "\t"
DEFAULT_HEADER_MODE: lms.model.constants.HeaderMode = lms.model.constants.HeaderMode.DETECT

def required_int(raw_value: typing.Any, name: str) -> int:
    """ Parse and clean an int value. """

    if (raw_value is None):
        raise ValueError(f"Value '{name}' is None, when it should be an int.")

    return int(raw_value)

def required_string(raw_value: typing.Any, name: str, **kwargs: typing.Any) -> str:
    """ Parse and clean a string value. """

    value = optional_string(raw_value, **kwargs)
    if (value is None):
        raise ValueError(f"Value '{name}' is None, when it should be a string.")

    return value

def optional_string(raw_value: typing.Any,
        strip: bool = True,
        allow_empty: bool = False,
        **kwargs: typing.Any) -> typing.Union[str, None]:
    """ Parse and clean an optional string value. """

    if (raw_value is None):
        return None

    value = str(raw_value)
    if (strip):
        value = value.strip()

    if ((not allow_empty) and (len(value) == 0)):
        return None

    return value

def optional_float(raw_value: typing.Any, label: str = 'field',
        **kwargs: typing.Any) -> typing.Union[float, None]:
    """ Parse and clean an optional float value. """

    if (raw_value is None):
        return None

    if (isinstance(raw_value, (int, float))):
        return float(raw_value)

    str_value = str(raw_value).strip()

    try:
        return float(str_value)
    except ValueError as ex:
        raise ValueError(f"Unable to parse {label} '{raw_value}' ({type(raw_value)}) as a float.") from ex

def read_table(
        path: str,
        required_columns: typing.Sequence[str],
        optional_columns: typing.Union[typing.Sequence[str], None] = None,
        skip_rows: int = 0,
        delim: str = DEFAULT_TABLE_DELIM,
        header: typing.Union[lms.model.constants.HeaderMode, str] = DEFAULT_HEADER_MODE,
        ) -> typing.List[typing.Tuple[int, typing.Dict[str, str]]]:
    """
    Read a delimited table file with configurable header handling.
    Blank lines are skipped and not counted by skip_rows, while keeping real 1-based line numbers.
    skip_rows skips the first N non-empty lines before header handling or data reading.
    Header mode 'detect' guesses a header only when skip_rows is 0 (at least one known name, ignoring case,
    and no cell parsing as a number via float()); otherwise rows are read as data.
    Header mode 'yes' always treats the first non-empty line after skipping as a header, ignoring case and extra columns.
    Header mode 'no' treats every non-empty line after skipping as data.
    Trailing empty header cells are ignored when checking row width, and trailing empty data cells past a header are ignored.
    As a limitation of 'detect', a header containing a numeric cell is read as data,
    and a first data row with a known column name and no numeric cell is read as a header.
    All header names and returned row keys are lowercased.
    When no header is used, columns must be ordered as required_columns followed by optional_columns.
    Returns a list of (line_number, row_dict) tuples mapping lowercased column names to stripped cell values.
    """

    if (optional_columns is None):
        optional_columns = []

    header_mode = lms.model.constants.HeaderMode(header)

    required_names = [column.lower() for column in required_columns]
    optional_names = [column.lower() for column in optional_columns]
    ordered_names = required_names + optional_names
    known_name_set = set(ordered_names)

    contents = edq.util.dirent.read_file(path, strip = False)
    rows: typing.List[typing.Tuple[int, typing.Dict[str, str]]] = []
    header_indices: typing.Union[typing.Dict[str, int], None] = None
    header_len = 0
    checked_header = False
    non_blank_rows = 0

    for (lineno, line) in enumerate(contents.splitlines(), start = 1):
        if (line.strip() == ''):
            continue

        non_blank_rows += 1
        if (non_blank_rows <= skip_rows):
            continue

        parts = [part.strip() for part in line.split(delim)]

        if (not checked_header):
            checked_header = True
            should_parse_header = (header_mode == lms.model.constants.HeaderMode.YES)
            if ((header_mode == lms.model.constants.HeaderMode.DETECT) and (skip_rows == 0)):
                should_parse_header = _looks_like_header(parts, known_name_set)

            if (should_parse_header):
                header_indices = _parse_header_row(path, lineno, parts, required_names, known_name_set)
                header_len = _trimmed_header_len(parts)
                continue

        if (header_indices is not None):
            row = _map_header_row(path, lineno, parts, header_indices, header_len, required_names)
        else:
            row = _map_positional_row(path, lineno, parts, ordered_names, len(required_names))

        rows.append((lineno, row))

    return rows

def _looks_like_header(
        parts: typing.List[str],
        known_name_set: typing.Set[str],
        ) -> bool:
    """
    Check whether a row looks like a header by requiring at least one known name (ignoring case)
    and no cell that parses as a number via float().
    Returns True if the row looks like a header, and False otherwise.
    """

    normalized = [part.lower() for part in parts]
    if (not any(name in known_name_set for name in normalized)):
        return False

    # Data rows (such as scores) often contain numbers, so any numeric cell rules out a header.
    for value in normalized:
        try:
            float(value)
            return False
        except ValueError:
            continue

    return True

def _trimmed_header_len(parts: typing.List[str]) -> int:
    """
    Compute the header width while ignoring trailing empty header cells.
    Returns the index count up to the last non-empty cell.
    """

    header_len = len(parts)
    while ((header_len > 0) and (parts[header_len - 1] == '')):
        header_len -= 1

    return header_len

def _parse_header_row(
        path: str,
        lineno: int,
        parts: typing.List[str],
        required_names: typing.Sequence[str],
        known_name_set: typing.Set[str],
        ) -> typing.Dict[str, int]:
    """
    Parse a header row using the known column names (ignoring case).
    Raises ValueError on duplicate known headers or missing required headers.
    Returns a dict mapping each known lowercased header name to its 0-based column index.
    """

    normalized = [part.lower() for part in parts]
    indices: typing.Dict[str, int] = {}
    for (index, name) in enumerate(normalized):
        if (name not in known_name_set):
            continue

        if (name in indices):
            raise ValueError(f"File '{path}' line {lineno} has duplicate header: '{name}'.")

        indices[name] = index

    missing = [name for name in required_names if (name not in indices)]
    if (len(missing) > 0):
        raise ValueError(f"File '{path}' line {lineno} is missing required header(s): {missing}. This line was read as a header.")

    return indices

def _map_header_row(
        path: str,
        lineno: int,
        parts: typing.List[str],
        header_indices: typing.Dict[str, int],
        header_len: int,
        required_names: typing.Sequence[str],
        ) -> typing.Dict[str, str]:
    """
    Map a data row using a parsed header index map.
    Returns a dict mapping lowercased header names to stripped cell values.
    """

    # Spreadsheet exports sometimes leave trailing empty/whitespace cells past the header width.
    if (len(parts) > header_len):
        if (any(value != '' for value in parts[header_len:])):
            raise ValueError(f"File '{path}' line {lineno} has the incorrect number of values. Expecting {header_len}, found {len(parts)}.")

    row: typing.Dict[str, str] = {}
    required_set = set(required_names)
    for (name, index) in header_indices.items():
        if (index < len(parts)):
            row[name] = parts[index]
        elif (name in required_set):
            raise ValueError(f"File '{path}' line {lineno} is missing required column '{name}'.")

    return row

def _map_positional_row(
        path: str,
        lineno: int,
        parts: typing.List[str],
        ordered_names: typing.Sequence[str],
        min_cols: int,
        ) -> typing.Dict[str, str]:
    """
    Map a data row positionally in the order given by ordered_names when no header row is present.
    Returns a dict mapping lowercased column names to stripped cell values.
    """

    max_cols = len(ordered_names)
    if ((len(parts) < min_cols) or (len(parts) > max_cols)):
        expected_label = str(min_cols)
        if (min_cols != max_cols):
            expected_label = f"{min_cols}-{max_cols}"

        raise ValueError(f"File '{path}' line {lineno} has the incorrect number of values. Expecting {expected_label}, found {len(parts)}.")

    row: typing.Dict[str, str] = {}
    for (index, value) in enumerate(parts):
        row[ordered_names[index]] = value

    return row
