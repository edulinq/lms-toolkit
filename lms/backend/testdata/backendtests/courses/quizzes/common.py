import typing

import quizcomp.model.constants
import quizcomp.model.question
import quizcomp.model.quiz
import quizcomp.parser.ast

def _sketch_quiz(raw_quiz: typing.Any) -> typing.Dict[str, typing.Any]:
    """
    Take a quiz and create a "sketch" from it, which vaguely captures its structure.

    Directly checking the contents of a downloaded quiz won't work well because of the internal conversions that LMS do.
    For example, a text in the Quiz Composer is Markdown, then uploaded to Canvas that becomes (deterministic) HTML,
    but then downloading that text again requires approximation to get that text back into Markdown.
    """

    quiz = typing.cast(quizcomp.model.quiz.Quiz, raw_quiz)

    quiz_data = {
        'name': quiz.name,
        'groups': [],
    }

    for group in quiz.get_groups():
        group_data = {
            'name': group.name,
            'pick_count': group.pick_count,
            'points': float(group.points),
            'questions': [],
        }

        for question in group.get_questions():
            # Normalize SA and ESSAY questions to the same type (some LMSs do not support both).
            question_type = question.question_type
            if (question_type in [quizcomp.model.constants.QuestionType.ESSAY, quizcomp.model.constants.QuestionType.SA]):
                question_type = quizcomp.model.constants.QuestionType.ESSAY

            question_data = {
                'question_type': question_type,
                'feedback': question.feedback,
                'placeholders': list(sorted(question.prompt.collect_placeholders())),
                'equations': _collect_equations(question),
            }

            group_data['questions'].append(question_data)

        quiz_data['groups'].append(group_data)

    return quiz_data

def _collect_equations(question: quizcomp.model.question.Question) -> typing.List[str]:
    """
    Collect the TeX of every equation (inline or block) in a question's prompt, feedback, and answers.

    Answers are only checked for multiple choice and multiple answer questions.
    Canvas keeps other answers as plain text (or does not keep them at all),
    so their equations do not survive an upload.
    """

    documents = [question.prompt]

    if (question.feedback is not None):
        documents += question.feedback.collect_documents()

    if (question.question_type in [quizcomp.model.constants.QuestionType.MA, quizcomp.model.constants.QuestionType.MCQ]):
        documents += question.answers.collect_documents()

    equations: typing.List[str] = []
    for document in documents:
        equations += _collect_ast_equations(document.get_ast())

    return equations

def _collect_ast_equations(node: quizcomp.parser.ast.ASTNode) -> typing.List[str]:
    """ Collect the TeX of every equation (inline or block) in a parsed document. """

    equations: typing.List[str] = []
    if (node.type in ['math_inline', 'math_block']):
        equations.append(node.text.strip())

    for child in node.children:
        equations += _collect_ast_equations(child)

    return equations
