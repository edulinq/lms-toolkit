import typing

import edq.util.dirent

import lms.model.constants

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
        *,
        header: lms.model.constants.HeaderMode,
        ) -> typing.List[typing.Tuple[int, typing.Dict[str, str]]]:
    """
    Read a delimited table file.
    Line numbers are 1-based positions in the original file.
    All header names and returned row keys are lowercased, and cell values are stripped of surrounding whitespace.
    Returns a list of `(line_number, row_dict)` tuples.

    Blank lines are skipped and do not count toward `skip_rows`, which skips the first `skip_rows` non-blank lines at the top of the file.
    The `header` argument is a `HeaderMode` specifying whether the remaining input has a header row:
    `HeaderMode.DETECT` guesses from the first remaining non-blank line,
    `HeaderMode.YES` treats that line as a header,
    and `HeaderMode.NO` treats every remaining non-blank line as data.
    When there is no header, values are read positionally as `required_columns` followed by `optional_columns`.
    The `delim` argument sets the column delimiter.

    A line is blank if every cell is empty after splitting on `delim` and stripping whitespace.
    Under `HeaderMode.DETECT`, a line is treated as a header if any non-empty cell matches a known column name ignoring case.
    Consequently, a first data row containing a value that matches a known column name is read as a header unless `header` is `HeaderMode.NO`.
    When a header is used, unknown columns are ignored, duplicate known headers and missing required headers raise `ValueError`,
    trailing empty header cells and trailing empty data cells past the header width are ignored,
    non-empty cells past the header width raise `ValueError`,
    and shorter data rows raise `ValueError` if a required column is missing or omit missing optional columns.
    When no header is used, each data row must have at least the required column count and at most the combined required and optional column count.
    """

    if (optional_columns is None):
        optional_columns = []

    required_names = [column.lower() for column in required_columns]
    required_name_set = set(required_names)
    optional_names = [column.lower() for column in optional_columns]
    ordered_names = required_names + optional_names
    known_name_set = set(ordered_names)

    rows: typing.List[typing.Tuple[int, typing.Dict[str, str]]] = []
    header_indices: typing.Union[typing.Dict[str, int], None] = None
    header_len = 0
    checked_header = False
    non_blank_rows = 0

    with open(path, 'r', encoding = edq.util.dirent.DEFAULT_ENCODING) as file:
        for (lineno, line) in enumerate(file, start = 1):
            parts = [part.strip() for part in line.split(delim)]
            if (all(part == '' for part in parts)):
                continue

            non_blank_rows += 1
            if (non_blank_rows <= skip_rows):
                continue

            if (not checked_header):
                checked_header = True
                should_parse_header = (header == lms.model.constants.HeaderMode.YES)
                if (header == lms.model.constants.HeaderMode.DETECT):
                    should_parse_header = _looks_like_header(parts, known_name_set)

                if (should_parse_header):
                    header_indices = _parse_header_row(path, lineno, parts, required_names, known_name_set)
                    header_len = _trimmed_header_len(parts)
                    continue

            if (header_indices is not None):
                row = _map_header_row(path, lineno, parts, header_indices, header_len, required_name_set)
            else:
                row = _map_positional_row(path, lineno, parts, ordered_names, len(required_names))

            rows.append((lineno, row))

    return rows

def _looks_like_header(
        parts: typing.List[str],
        known_name_set: typing.Set[str],
        ) -> bool:
    """ Return True if any non-empty cell matches a known column name, ignoring case. """

    return any(part.lower() in known_name_set for part in parts if (part != ''))

def _trimmed_header_len(parts: typing.List[str]) -> int:
    """ Return the header length with trailing empty cells ignored. """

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
    """ Map known lowercased header names to column indices, validating duplicates and required names. """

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
        required_name_set: typing.Set[str],
        ) -> typing.Dict[str, str]:
    """ Map a data row's cells using the parsed header index map. """

    # Spreadsheet exports sometimes leave trailing empty/whitespace cells past the header width.
    if (len(parts) > header_len):
        if (any(value != '' for value in parts[header_len:])):
            raise ValueError(f"File '{path}' line {lineno} has the incorrect number of values. Expecting {header_len}, found {len(parts)}.")

    row: typing.Dict[str, str] = {}
    for (name, index) in header_indices.items():
        if (index < len(parts)):
            row[name] = parts[index]
        elif (name in required_name_set):
            raise ValueError(f"File '{path}' line {lineno} is missing required column '{name}'.")

    return row

def _map_positional_row(
        path: str,
        lineno: int,
        parts: typing.List[str],
        ordered_names: typing.Sequence[str],
        min_cols: int,
        ) -> typing.Dict[str, str]:
    """ Map a data row's cells positionally using ordered_names. """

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
