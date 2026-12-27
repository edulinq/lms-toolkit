import typing

import edq.util.dirent

DEFAULT_TABLE_DELIM: str = "\t"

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
        ) -> typing.List[typing.Tuple[int, typing.Dict[str, str]]]:
    """
    Read a delimited table file with an optional, automatically detected header row.
    When skip_rows is 0, a row is treated as a header when at least one cell matches a known column name
    (ignoring case) and no cell parses as a number via float().
    Trailing empty header cells are ignored when checking row width.
    As a limitation, a header containing a numeric cell is read as data,
    and a first data row with a known column name and no numeric cell is read as a header.
    All header names are lowercased before matching.
    When skip_rows > 0 or no header is present, columns must be ordered as required_columns followed by optional_columns.
    Blank lines are skipped while keeping real 1-based line numbers, and skip_rows counts non-blank rows.
    Returns a list of (line_number, row_dict) tuples mapping lowercased column names to stripped cell values.
    """

    if (optional_columns is None):
        optional_columns = []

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

        if ((not checked_header) and (skip_rows == 0)):
            checked_header = True
            header_indices = _parse_table_header(path, lineno, parts, required_names, known_name_set)
            if (header_indices is not None):
                header_len = len(parts)
                while ((header_len > 0) and (parts[header_len - 1] == '')):
                    header_len -= 1
                continue

        if (header_indices is not None):
            row = _map_header_row(path, lineno, parts, header_indices, header_len, required_names)
        else:
            row = _map_positional_row(path, lineno, parts, ordered_names, len(required_names))

        rows.append((lineno, row))

    return rows

def _parse_table_header(
        path: str,
        lineno: int,
        parts: typing.List[str],
        required_names: typing.Sequence[str],
        known_name_set: typing.Set[str],
        ) -> typing.Union[typing.Dict[str, int], None]:
    """
    Detect and parse a header row using the known column names (ignoring case).
    A row is treated as a header only when at least one cell matches a known name and no cell parses as a number via float().
    Returns a dict mapping each known lowercased header name to its 0-based column index, or None if the row is not a header.
    """

    normalized = [part.lower() for part in parts]
    if (not any(name in known_name_set for name in normalized)):
        return None

    # Data rows (such as scores) often contain numbers, so any numeric cell rules out a header.
    for value in normalized:
        try:
            float(value)
            return None
        except ValueError:
            continue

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
