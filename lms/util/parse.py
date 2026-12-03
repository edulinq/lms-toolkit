import typing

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

def parse_table(
        path: str,
        required_columns: typing.Sequence[str],
        optional_columns: typing.Sequence[str] = (),
        default_columns: typing.Union[typing.Sequence[str], None] = None,
        skip_rows: int = 0,
        delim: str = "\t",
        ) -> typing.List[typing.Tuple[int, typing.Dict[str, typing.Union[str, None]]]]:
    """
    Parse a delimited table file with an optional header row.
    Returns a list of (lineno, row_dict) tuples for each data row.
    """

    required_set = set(required_columns)
    known_set = required_set | set(optional_columns)
    columns = list(default_columns) if (default_columns is not None) else (list(required_columns) + list(optional_columns))

    rows: typing.List[typing.Tuple[int, typing.Dict[str, typing.Union[str, None]]]] = []
    header_checked = False
    has_header = False

    with open(path, 'r', encoding = 'utf-8') as file:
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

            if (not header_checked):
                header_checked = True
                header = _parse_header(path, lineno, parts, required_set, known_set)
                if (header is not None):
                    columns = header
                    has_header = True
                    continue

            min_cols = len(required_columns)
            if (has_header):
                min_cols = max((i + 1) for (i, col) in enumerate(columns) if (col in required_set))

            max_cols = len(columns)
            if ((len(parts) < min_cols) or (len(parts) > max_cols)):
                expected = f"{min_cols}" if (min_cols == max_cols) else f"{min_cols}-{max_cols}"
                raise ValueError(f"File '{path}' line {lineno} has the incorrect number of values. Expecting {expected}, found {len(parts)}.")

            row: typing.Dict[str, typing.Union[str, None]] = {}
            for (i, col) in enumerate(columns):
                if (col in known_set):
                    row[col] = parts[i] if (i < len(parts)) else None

            rows.append((lineno, row))

    return rows

def _parse_header(
        path: str,
        lineno: int,
        parts: typing.List[str],
        required_set: typing.Set[str],
        known_set: typing.Set[str],
        ) -> typing.Union[typing.List[str], None]:
    lowered = [part.lower() for part in parts]
    if (not any((col in known_set) for col in lowered)):
        return None

    seen_known = set()
    for col in lowered:
        if (col in known_set):
            if (col in seen_known):
                raise ValueError(f"File '{path}' line {lineno} has duplicate header column: '{col}'.")
            seen_known.add(col)

    missing = sorted(required_set - seen_known)
    if (len(missing) > 0):
        raise ValueError(f"File '{path}' line {lineno} is missing required column(s): {missing}.")

    return lowered
