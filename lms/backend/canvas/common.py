import datetime
import http
import re
import typing

import bs4
import html2text

import edq.net.request
import edq.util.json
import edq.util.time
import requests

DEFAULT_PAGE_SIZE: int = 95
HEADER_LINK: str = 'Link'

# Equations are swapped out for these markers while the rest of the HTML is converted.
EQUATION_MARKER_PREFIX: str = '__LMSEQUATIONMARKER'
EQUATION_MARKER_SUFFIX: str = 'END__'

def fetch_next_canvas_link(response: requests.Response) -> typing.Union[str, None]:
    """
    Fetch the Canvas-style next link within the headers.
    If there is no next link, return None.
    """

    headers = response.headers

    if (HEADER_LINK not in headers):
        return None

    links = headers[HEADER_LINK].split(',')
    for link in links:
        parts = link.split(';')
        if (len(parts) != 2):
            continue

        if (parts[1].strip() != 'rel="next"'):
            continue

        return str(parts[0].strip().strip('<>'))

    return None

def make_request(
        method: str,
        url: str,
        raise_on_404: bool = False,
        json: bool = True,
        **kwargs: typing.Any) -> typing.Union[typing.Any, None]:
    """ Make a single Canvas request and return the decoded JSON body. """

    try:
        _, body_text = edq.net.request.make_request(method, url, **kwargs)
    except requests.HTTPError as ex:
        if (raise_on_404 or (ex.response is None) or (ex.response.status_code != http.HTTPStatus.NOT_FOUND)):
            raise ex

        return None

    if (not json):
        return body_text

    return edq.util.json.loads(body_text, strict = True)

def make_get_request(url: str, **kwargs: typing.Any) -> typing.Union[typing.Any, None]:
    """ Make a single Canvas GET request. """

    return make_request('GET', url, **kwargs)

def make_post_request(url: str, **kwargs: typing.Any) -> typing.Union[typing.Any, None]:
    """ Make a single Canvas POST request. """

    return make_request('POST', url, **kwargs)

def make_put_request(url: str, **kwargs: typing.Any) -> typing.Union[typing.Any, None]:
    """ Make a single Canvas PUT request. """

    return make_request('PUT', url, **kwargs)

def make_delete_request(url: str, **kwargs: typing.Any) -> typing.Union[typing.Any, None]:
    """ Make a single Canvas DELETE request. """

    return make_request('DELETE', url, **kwargs)

def make_get_request_list(
        url: str,
        headers: typing.Dict[str, typing.Any],
        data: typing.Union[typing.Dict[str, typing.Any], None] = None,
        raise_on_404: bool = False,
        ) -> typing.Union[typing.List[typing.Dict[str, typing.Any]], None]:
    """ Repeatedly call make_get_request() (using a JSON body and next link) until there are no more results. """

    output: typing.List[typing.Dict[str, typing.Any]] = []

    next_url: typing.Union[str, None] = url

    while (next_url is not None):
        try:
            response, body_text = edq.net.request.make_get(next_url, headers = headers, data = data)
        except requests.HTTPError as ex:
            if (raise_on_404 or (ex.response is None) or (ex.response.status_code != http.HTTPStatus.NOT_FOUND)):
                raise ex

            return None

        next_url = fetch_next_canvas_link(response)

        new_results = edq.util.json.loads(body_text, strict = True)
        for new_result in new_results:
            output.append(new_result)

    return output

def parse_timestamp(value: typing.Union[str, None]) -> typing.Union[edq.util.time.Timestamp, None]:
    """ Parse a Canvas-style timestamp into a common form. """

    if (value is None):
        return None

    # Parse out some cases that Python <= 3.10 cannot deal with.
    value = re.sub(r'Z$', '+00:00', value)
    value = re.sub(r'(\d\d:\d\d)(\.\d+)', r'\1', value)

    pytime = datetime.datetime.fromisoformat(value)
    return edq.util.time.Timestamp.from_pytime(pytime)

def html_to_markdown(html: typing.Union[str, None], replace_placeholders: bool = False) -> str:
    """
    Parse the text from a Canvas quiz question into markdown.
    We intend for the resulting markdown to have a little HTML as possible.
    This is an impossible task, but we want to do our best.
    If `replace_placeholders` is true, then Canvas placeholders (e.g., `[blank]`) will be replaced with Quiz Composer placeholders.
    Equations made by the Quiz Composer are converted back into Quiz Composer math (`$ ... $` and `$$ ... $$`).

    While the rest of the HTML is converted, each equation is held in a text marker:
    EQUATION_MARKER_PREFIX, the equation's index, then EQUATION_MARKER_SUFFIX (e.g., `__LMSEQUATIONMARKER0END__`).
    """

    if (html is None):
        return ''

    html, equations = _extract_equations(html)

    converter = html2text.HTML2Text()

    converter.body_width = 0
    converter.mark_code = True

    text = converter.handle(html)
    text = text.strip()

    # Replace code tags with fences.
    text = re.sub(r'\[/?code\]', '```', text)

    # Replace placeholders (e.g., for fill in the blank questions).
    # Skip links and images, e.g., `[text](url)`.
    if (replace_placeholders):
        text = re.sub(r'\[(\w+?)\](?!\()', r'<placeholder>\1</placeholder>', text)

    # Restore the equations last, so the steps above do not change them.
    pattern = EQUATION_MARKER_PREFIX + r'(\d+)' + EQUATION_MARKER_SUFFIX
    text = re.sub(pattern, lambda match: equations[int(match.group(1))], text)

    return text

def _extract_equations(html: str) -> typing.Tuple[str, typing.List[str]]:
    """
    Replace the equations made by the Quiz Composer (`qg-math` elements) with text markers.
    Return the new HTML and the Quiz Composer markdown for each equation (in marker order).

    A marker is EQUATION_MARKER_PREFIX, the equation's index, then EQUATION_MARKER_SUFFIX,
    e.g., `__LMSEQUATIONMARKER0END__` for the first equation.

    KaTeX keeps the original TeX in an `annotation` element.
    Without KaTeX, the Quiz Composer puts the TeX in a `code` element.
    """

    if ('qg-math' not in html):
        return html, []

    document = bs4.BeautifulSoup(html, 'html.parser')

    equations: typing.List[str] = []
    for element in document.select('.qg-math'):
        annotation = element.select_one('annotation[encoding="application/x-tex"]')
        if (annotation is not None):
            tex = annotation.get_text().strip()
        else:
            tex = element.get_text().strip()

        marker = f"{EQUATION_MARKER_PREFIX}{len(equations)}{EQUATION_MARKER_SUFFIX}"

        # The Quiz Composer uses a paragraph for block equations, and a span for inline ones.
        if (element.name == 'p'):
            equations.append(f"$$\n{tex}\n$$")
        else:
            equations.append(f"$ {tex} $")

        # Only replace the contents, so a block equation stays in its own paragraph.
        element.string = marker

    return str(document), equations
