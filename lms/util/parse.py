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
    Read a delimited table file and return a list of `(line_number, row_dict)` tuples.
    Each `line_number` is the 1-based line number from the original file.
    Each `row_dict` maps lowercased column names to their corresponding cell values, stripped of surrounding whitespace.
    Columns are split using `delim`.

    The first `skip_rows` non-blank lines at the top of the file are skipped before reading the table.
    Lines whose cells are all empty after splitting and stripping are treated as blank, skipped, and excluded from `skip_rows`.

    The `header` argument controls whether the first remaining non-blank line is treated as a header row:
    `HeaderMode.DETECT` treats it as a header if `required_columns` is non-empty and every required name appears in the row (ignoring case),
    `HeaderMode.YES` always treats it as a header,
    and `HeaderMode.NO` treats every remaining non-blank line as data.
    Because `HeaderMode.DETECT` matches by name, a first data row containing all required column names is read as a header
    unless `HeaderMode.NO` is used.

    When a header row is used, column names are matched case-insensitively and unknown columns are ignored.
    Trailing empty header cells are ignored, and the remaining width is the trimmed header width.
    Duplicate known headers, missing required headers, non-empty data cells past the trimmed header width,
    and data rows missing a required column raise `ValueError`.
    Trailing empty data cells past the trimmed header width and missing optional columns are ignored.

    When no header row is used, values are mapped positionally as `required_columns` followed by `optional_columns`.
    Each data row must have at least the required column count and at most the combined required and optional column count,
    or `ValueError` is raised.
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
                    should_parse_header = _looks_like_header(parts, required_name_set)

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
        required_name_set: typing.Set[str],
        ) -> bool:
    """ Return True if every required column name appears in the row, ignoring case. """

    if (len(required_name_set) == 0):
        return False

    row_name_set = {part.lower() for part in parts if (part != '')}
    return required_name_set.issubset(row_name_set)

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

    # Blank-line filtering only skips rows where every cell is empty,
    # so data rows with trailing empty cells past header_len still reach here and are ignored.
    if (len(parts) > header_len):
        if (any(value != '' for value in parts[header_len:])):
            raise ValueError(f"File '{path}' line {lineno} has the incorrect number of values. Expecting {header_len}, found {len(parts)}.")

    row: typing.Dict[str, str] = {}
    for (name, index) in header_indices.items():
        if (index >= len(parts)):
            if (name in required_name_set):
                raise ValueError(f"File '{path}' line {lineno} is missing required column '{name}'.")

            continue

        row[name] = parts[index]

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
