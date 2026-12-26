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
        optional_columns: typing.Sequence[str] = (),
        skip_rows: int = 0,
        delim: str = DEFAULT_TABLE_DELIM,
        ) -> typing.List[typing.Tuple[int, typing.Dict[str, str]]]:
    """
    Read a delimited table file with an optional, automatically detected header row.
    Blank lines are skipped while preserving real 1-based line numbers in the returned tuples.
    """

    required_names = [column.lower() for column in required_columns]
    optional_names = [column.lower() for column in optional_columns]
    expected_names = required_names + optional_names
    allowed_names = set(expected_names)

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
            header_indices = _parse_table_header(path, lineno, parts, required_names, allowed_names)
            if (header_indices is not None):
                header_len = len(parts)
                continue

        if (header_indices is not None):
            row = _map_header_row(path, lineno, parts, header_indices, header_len, required_names)
        else:
            row = _map_positional_row(path, lineno, parts, expected_names, len(required_names))

        rows.append((lineno, row))

    return rows

def _parse_table_header(
        path: str,
        lineno: int,
        parts: typing.List[str],
        required_names: typing.Sequence[str],
        allowed_names: typing.Set[str],
        ) -> typing.Union[typing.Dict[str, int], None]:
    """ Detect and parse a header row; return None if the row is not a header. """

    normalized = [part.lower() for part in parts]
    matches = [name for name in normalized if (name in allowed_names)]
    min_matches = min(2, len(required_names))
    if (len(matches) < min_matches):
        return None

    indices: typing.Dict[str, int] = {}
    for (index, name) in enumerate(normalized):
        if (name not in allowed_names):
            continue

        if (name in indices):
            raise ValueError(f"File '{path}' line {lineno} has duplicate column: '{name}'.")

        indices[name] = index

    missing = [name for name in required_names if (name not in indices)]
    if (len(missing) > 0):
        raise ValueError(f"File '{path}' line {lineno} is missing required column(s): {missing}.")

    return indices

def _map_header_row(
        path: str,
        lineno: int,
        parts: typing.List[str],
        header_indices: typing.Dict[str, int],
        header_len: int,
        required_names: typing.Sequence[str],
        ) -> typing.Dict[str, str]:
    """ Map a data row using a parsed header index map. """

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
        expected_names: typing.Sequence[str],
        min_cols: int,
        ) -> typing.Dict[str, str]:
    """ Map a data row positionally when no header row is present. """

    max_cols = len(expected_names)
    if ((len(parts) < min_cols) or (len(parts) > max_cols)):
        expected_label = str(min_cols)
        if (min_cols != max_cols):
            expected_label = f"{min_cols}-{max_cols}"

        raise ValueError(f"File '{path}' line {lineno} has the incorrect number of values. Expecting {expected_label}, found {len(parts)}.")

    row: typing.Dict[str, str] = {}
    for (index, value) in enumerate(parts):
        row[expected_names[index]] = value

    return row
