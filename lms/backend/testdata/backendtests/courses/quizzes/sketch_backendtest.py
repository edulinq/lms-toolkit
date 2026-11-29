import quizcomp.model.constants
import quizcomp.model.quiz

import lms.backend.testdata.backendtests.courses.quizzes.common
import lms.backend.testing

def test_courses_quizzes_sketch_base(test: lms.backend.testing.BackendTest) -> None:
    """ Test the quiz sketch that the quiz download tests compare (no backend calls). """

    quiz = quizcomp.model.quiz.Quiz.from_dict({
        'name': 'Sketch Quiz',
        'groups': [
            {
                'name': 'Equations and Placeholders',
                'points': 5,
                'questions': [
                    {
                        'question_type': 'fill_in_multiple_blanks',
                        'prompt': 'If $ x + 1 = 2 $, then $ x $ is <placeholder>A</placeholder>.',
                        'answers': {'A': '1'},
                    },
                    {
                        'question_type': 'multiple_choice',
                        'prompt': 'Which is larger?\n\n$$\n2^3\n$$',
                        'answers': [
                            {'correct': True, 'text': '$ 3^2 $', 'feedback': 'Yes, $ 3^2 = 9 $.'},
                            {'correct': False, 'text': '$ 2^3 $'},
                        ],
                    },
                    {
                        'question_type': 'matching',
                        'prompt': 'Match each operator to its range.',
                        'answers': {
                            'matches': [
                                ['Kleene Star', 'The range $ [0, \\infty] $.'],
                                ['Kleene Plus', 'The range $ [1, \\infty] $.'],
                            ],
                        },
                    },
                ],
            },
        ],
    })

    expected = {
        'name': 'Sketch Quiz',
        'groups': [
            {
                'name': 'Equations and Placeholders',
                'pick_count': 1,
                'points': 5.0,
                'questions': [
                    {
                        'question_type': quizcomp.model.constants.QuestionType.FIMB,
                        'feedback': None,
                        'placeholders': ['A'],
                        'equations': ['x + 1 = 2', 'x'],
                    },
                    {
                        'question_type': quizcomp.model.constants.QuestionType.MCQ,
                        'feedback': None,
                        'placeholders': [],
                        'equations': ['2^3', '3^2', '3^2 = 9', '2^3'],
                    },
                    {
                        # Canvas keeps matching answers as plain text, so their equations are not compared.
                        'question_type': quizcomp.model.constants.QuestionType.MATCHING,
                        'feedback': None,
                        'placeholders': [],
                        'equations': [],
                    },
                ],
            },
        ],
    }

    actual = lms.backend.testdata.backendtests.courses.quizzes.common._sketch_quiz(quiz)
    test.assertEqual(expected, actual)
