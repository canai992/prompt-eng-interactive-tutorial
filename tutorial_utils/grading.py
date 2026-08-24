"""Shared printing helpers for the exercise cells."""

WIDTH = 93


def _banner(title):
    return f" {title} ".center(WIDTH, "-")


def print_exercise_result(response, is_correct, prompt=None, prefill=None, trailing_newlines=0):
    """Print an exercise's prompt (optional), Claude's response and the grade.

    ``prompt`` is shown when the exercise substitutes variables into the prompt,
    and ``prefill`` when the exercise also speaks for Claude.
    """
    if prompt is not None:
        print(_banner("Full prompt with variable substutions"))
        if prefill is not None:
            print("USER TURN")
        print(prompt)
        if prefill is not None:
            print("\nASSISTANT TURN")
            print(prefill)
        print("\n" + _banner("Claude's response"))
    print(response)
    print("\n" + _banner("GRADING"))
    print("This exercise has been correctly solved:", is_correct)
    if trailing_newlines:
        print("\n" * (trailing_newlines - 1))
