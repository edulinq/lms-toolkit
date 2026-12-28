import typing

import edq.testing.unittest
import quizcomp.external.katex
import quizcomp.parser.document
import quizcomp.parser.math

import lms.backend.canvas.common

class TestCanvasCommon(edq.testing.unittest.BaseTest):
    """ Test common Canvas utilities. """

    def test_html_to_markdown_base(self) -> None:
        """ Test converting Canvas HTML to markdown. """

        # [(html, kwargs, expected), ...]
        test_cases: typing.List[typing.Tuple[str, typing.Dict[str, typing.Any], str]] = [
            # Links and Images
            (
                '<p>See the <a href="https://example.com/docs">docs</a>.</p>',
                {},
                'See the [docs](https://example.com/docs).',
            ),
            (
                '<p><img src="https://example.com/diagram.png" alt="diagram"></p>',
                {},
                '![diagram](https://example.com/diagram.png)',
            ),

            # Code
            (
                '<p>Return <code>arr[i]</code>.</p>',
                {},
                'Return `arr[i]`.',
            ),
            (
                '<p>Match <code>[aeiou]+</code>.</p>',
                {},
                'Match `[aeiou]+`.',
            ),

            # Brackets
            (
                '<p>The capital of France is [capital].</p>',
                {},
                'The capital of France is [capital].',
            ),

            # Placeholders
            (
                '<p>The capital of France is [capital].</p>',
                {'replace_placeholders': True},
                'The capital of France is <placeholder>capital</placeholder>.',
            ),
            (
                '<p>See the <a href="https://example.com/docs">docs</a>: [answer]</p>',
                {'replace_placeholders': True},
                'See the [docs](https://example.com/docs): <placeholder>answer</placeholder>',
            ),
            (
                '<p><img src="https://example.com/diagram.png" alt="diagram"> [answer]</p>',
                {'replace_placeholders': True},
                '![diagram](https://example.com/diagram.png) <placeholder>answer</placeholder>',
            ),

            # A blank right before a '(' looks like a link, so it is kept as text.
            (
                '<p>Pick [a](x) or [b].</p>',
                {'replace_placeholders': True},
                'Pick [a](x) or <placeholder>b</placeholder>.',
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (html, kwargs, expected) = test_case

            with self.subTest(msg = f"Case {i} ('{html}'):"):
                actual = lms.backend.canvas.common.html_to_markdown(html, **kwargs)
                self.assertEqual(expected, actual)

    def test_html_to_markdown_equations(self) -> None:
        """ Test converting Quiz Composer equations (without KaTeX) back into markdown. """

        self._test_html_to_markdown_equations(False)

    def test_html_to_markdown_equations_katex(self) -> None:
        """ Test converting Quiz Composer equations (rendered with KaTeX) back into markdown. """

        if (not _is_katex_available()):
            self.skipTest('KaTeX is not available.')

        self._test_html_to_markdown_equations(True)

    def _test_html_to_markdown_equations(self, use_katex: bool) -> None:
        """
        Convert each Quiz Composer markdown case to Canvas HTML with the Quiz Composer,
        and check that converting the HTML back gives the same markdown.
        """

        # [(Quiz Composer markdown, kwargs), ...]
        test_cases: typing.List[typing.Tuple[str, typing.Dict[str, typing.Any]]] = [
            (r'The operator will be one of: $ \{+, -, *, /\} $.', {}),
            ('Solve:\n\n$$\nx_1^2 + y_2^2 = 1\n$$\n\nDone.', {}),
            ('Use $ a < b $ here.', {}),
            ('Both $ a_1 $ and **$ b^2 $** count.', {}),
            (r'<placeholder>answer</placeholder> is $ \sqrt[3]{x} $.', {'replace_placeholders': True}),
        ]

        old_katex_available = quizcomp.parser.math._katex_available
        quizcomp.parser.math._katex_available = use_katex

        try:
            for (i, test_case) in enumerate(test_cases):
                (text, kwargs) = test_case

                with self.subTest(msg = f"Case {i} ('{text}'):"):
                    html = quizcomp.parser.document.ParsedDocument.parse_text(text).to_canvas()
                    actual = lms.backend.canvas.common.html_to_markdown(html, **kwargs)
                    self.assertEqual(text, actual)
        finally:
            quizcomp.parser.math._katex_available = old_katex_available

def _is_katex_available() -> bool:
    """ Check if the Quiz Composer can render equations with KaTeX on this system. """

    try:
        return quizcomp.external.katex.is_available()
    except OSError:
        # The check runs `npm` directly, which fails where npm is a script (e.g., `npm.cmd` on Windows).
        return False
