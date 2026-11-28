
"""
============================================================
TP 2 - LEXICAL ANALYSIS USING FINITE AUTOMATA
Compiler Design
============================================================

Author: YOUB ABDELILLAH

PROJECT CONTENTS
----------------
1. Stage 1: Regular Expressions Lexical Analyzer.
2. Stage 2: Finite Automata Lexical Analyzer.
3. Identifier DFA.
4. Number DFA.
5. Transition Tables.
6. Keywords, Operators and Separators.
7. Invalid Character Detection.
8. Line and Column Error Reporting.
9. Automated Tests.
10. Comparison of Both Approaches.
11. Interactive Source Code Analysis.

IMPORTANT:
Regular expressions are used ONLY in Stage 1.
Stage 2 recognizes identifiers and numbers using
explicit character-by-character state transitions.
============================================================
"""

import re
from bisect import bisect_right


# ============================================================
# 1. LANGUAGE DEFINITIONS
# ============================================================

KEYWORDS = {
    "int", "float", "double", "char", "void",
    "if", "else", "while", "for", "return",
    "break", "continue"
}

TWO_CHAR_OPERATORS = {
    "==", "!=", "<=", ">=", "++", "--",
    "&&", "||", "+=", "-=", "*=", "/="
}

ONE_CHAR_OPERATORS = {
    "+", "-", "*", "/", "%", "=", "<", ">", "!"
}

SEPARATORS = {
    "(", ")", "{", "}", "[", "]", ";", ","
}


# ============================================================
# 2. BASIC CHARACTER FUNCTIONS
# ============================================================

def is_letter(char):
    return (
        "a" <= char <= "z"
        or "A" <= char <= "Z"
    )


def is_digit(char):
    return "0" <= char <= "9"


def is_identifier_start(char):
    return is_letter(char) or char == "_"


def is_identifier_part(char):
    return (
        is_letter(char)
        or is_digit(char)
        or char == "_"
    )


# ============================================================
# 3. SOURCE CODE POSITION MANAGEMENT
# ============================================================

def get_line_starts(source_code):
    """Calculate the starting index of every source line."""

    starts = [0]

    for index, char in enumerate(source_code):
        if char == "\n":
            starts.append(index + 1)

    return starts


def get_location(position, line_starts):
    """Convert a character index into a line and column."""

    line_index = bisect_right(line_starts, position) - 1

    line = line_index + 1
    column = position - line_starts[line_index] + 1

    return line, column


def create_token(token_type, value, position, line_starts):

    line, column = get_location(position, line_starts)

    return {
        "type": token_type,
        "value": value,
        "position": position,
        "line": line,
        "column": column
    }


# ============================================================
# 4. COMMON TOKEN SCANNER
# ============================================================

def scan_operator_or_separator(source_code, index, tokens,
                               line_starts):
    """
    Recognize operators and separators.

    Two-character operators are checked first.
    """

    char = source_code[index]

    operator = source_code[index:index + 2]

    if operator in TWO_CHAR_OPERATORS:

        tokens.append(
            create_token(
                "OPERATOR", operator, index, line_starts
            )
        )

        return index + 2

    if char in ONE_CHAR_OPERATORS:

        tokens.append(
            create_token(
                "OPERATOR", char, index, line_starts
            )
        )

        return index + 1

    if char in SEPARATORS:

        tokens.append(
            create_token(
                "SEPARATOR", char, index, line_starts
            )
        )

        return index + 1

    tokens.append(
        create_token(
            "INVALID", char, index, line_starts
        )
    )

    return index + 1


# ============================================================
# 5. STAGE 1 - REGULAR EXPRESSIONS
# ============================================================

IDENTIFIER_REGEX = re.compile(
    r"[A-Za-z_][A-Za-z0-9_]*"
)

NUMBER_REGEX = re.compile(
    r"[0-9]+(?:\.[0-9]+)?"
)


def lexical_analysis_regex(source_code):
    """
    Stage 1:
    Lexical analysis using regular expressions.
    """

    tokens = []
    index = 0
    length = len(source_code)

    line_starts = get_line_starts(source_code)

    while index < length:

        char = source_code[index]

        # Ignore whitespace
        if char.isspace():
            index += 1
            continue

        # Identifier or keyword
        if is_identifier_start(char):

            match = IDENTIFIER_REGEX.match(
                source_code, index
            )

            value = match.group()

            token_type = (
                "KEYWORD"
                if value in KEYWORDS
                else "IDENTIFIER"
            )

            tokens.append(
                create_token(
                    token_type, value, index, line_starts
                )
            )

            index = match.end()
            continue

        # Integer or real number
        if is_digit(char):

            match = NUMBER_REGEX.match(
                source_code, index
            )

            value = match.group()

            token_type = (
                "REAL"
                if "." in value
                else "INTEGER"
            )

            tokens.append(
                create_token(
                    token_type, value, index, line_starts
                )
            )

            index = match.end()
            continue

        # Operators and separators
        index = scan_operator_or_separator(
            source_code,
            index,
            tokens,
            line_starts
        )

    return tokens


# ============================================================
# 6. STAGE 2 - IDENTIFIER FINITE AUTOMATON
# ============================================================

def is_identifier(word):
    """
    Identifier DFA.

    q0 = Initial state.
    q1 = Accepting state.

    q0 -- Letter or underscore --> q1
    q1 -- Letter, digit or _ --> q1
    """

    if not word:
        return False

    state = "q0"

    for char in word:

        if state == "q0":

            if is_identifier_start(char):
                state = "q1"
            else:
                return False

        elif state == "q1":

            if is_identifier_part(char):
                state = "q1"
            else:
                return False

    return state == "q1"


def scan_identifier_fa(source_code, start):
    """
    Scan a complete identifier using DFA transitions.
    """

    state = "q0"
    index = start

    while index < len(source_code):

        char = source_code[index]

        if state == "q0":

            if is_identifier_start(char):
                state = "q1"
                index += 1
            else:
                break

        elif state == "q1":

            if is_identifier_part(char):
                state = "q1"
                index += 1
            else:
                break

    if state == "q1":

        value = source_code[start:index]

        return value, index

    return None, start


# ============================================================
# 7. NUMBER FINITE AUTOMATON
# ============================================================

def recognize_number(word):
    """
    Number DFA.

    q0 = Initial state.
    q1 = Integer state (Accepting).
    q2 = Decimal point state (Not accepting).
    q3 = Real number state (Accepting).

    q0 -- Digit --> q1
    q1 -- Digit --> q1
    q1 -- Decimal point --> q2
    q2 -- Digit --> q3
    q3 -- Digit --> q3
    """

    if not word:
        return None

    state = "q0"

    for char in word:

        if state == "q0":

            if is_digit(char):
                state = "q1"
            else:
                return None

        elif state == "q1":

            if is_digit(char):
                state = "q1"

            elif char == ".":
                state = "q2"

            else:
                return None

        elif state == "q2":

            if is_digit(char):
                state = "q3"
            else:
                return None

        elif state == "q3":

            if is_digit(char):
                state = "q3"
            else:
                return None

    if state == "q1":
        return "INTEGER"

    if state == "q3":
        return "REAL"

    return None


def scan_number_fa(source_code, start):
    """
    Scan a number using explicit DFA transitions.

    The scanner remembers the last accepting state.
    If a decimal point is not followed by a digit,
    it returns the valid integer part and processes
    the remaining character separately.
    """

    state = "q0"
    index = start

    last_accepting_index = None
    last_accepting_type = None

    while index < len(source_code):

        char = source_code[index]

        if state == "q0":

            if is_digit(char):

                state = "q1"
                index += 1

                last_accepting_index = index
                last_accepting_type = "INTEGER"

            else:
                break

        elif state == "q1":

            if is_digit(char):

                state = "q1"
                index += 1

                last_accepting_index = index
                last_accepting_type = "INTEGER"

            elif char == ".":

                state = "q2"
                index += 1

            else:
                break

        elif state == "q2":

            if is_digit(char):

                state = "q3"
                index += 1

                last_accepting_index = index
                last_accepting_type = "REAL"

            else:
                break

        elif state == "q3":

            if is_digit(char):

                state = "q3"
                index += 1

                last_accepting_index = index
                last_accepting_type = "REAL"

            else:
                break

    if last_accepting_index is None:

        return None, start, None

    value = source_code[start:last_accepting_index]

    return (
        value,
        last_accepting_index,
        last_accepting_type
    )


# ============================================================
# 8. STAGE 2 - FINITE AUTOMATA LEXICAL ANALYZER
# ============================================================

def lexical_analysis_fa(source_code):
    """
    Stage 2:
    Lexical analysis using finite automata.

    IMPORTANT:
    No regular expressions are used in this function
    or in its identifier and number scanning functions.
    """

    tokens = []

    index = 0
    length = len(source_code)

    line_starts = get_line_starts(source_code)

    while index < length:

        char = source_code[index]

        # Ignore whitespace
        if char.isspace():

            index += 1
            continue

        # Identifier or keyword
        if is_identifier_start(char):

            value, next_index = scan_identifier_fa(
                source_code, index
            )

            token_type = (
                "KEYWORD"
                if value in KEYWORDS
                else "IDENTIFIER"
            )

            tokens.append(
                create_token(
                    token_type, value, index, line_starts
                )
            )

            index = next_index
            continue

        # Integer or real number
        if is_digit(char):

            value, next_index, token_type = scan_number_fa(
                source_code, index
            )

            tokens.append(
                create_token(
                    token_type, value, index, line_starts
                )
            )

            index = next_index
            continue

        # Operators and separators
        index = scan_operator_or_separator(
            source_code,
            index,
            tokens,
            line_starts
        )

    return tokens


# ============================================================
# 9. AUTOMATA TRANSITION TABLES
# ============================================================

def display_transition_tables():

    print("\n" + "=" * 75)
    print("IDENTIFIER FINITE AUTOMATON")
    print("=" * 75)

    print(
        f"{'Current State':<20}"
        f"{'Input':<35}"
        f"{'Next State'}"
    )

    identifier_transitions = [

        ("q0", "Letter or underscore", "q1"),
        ("q0", "Digit or other character", "REJECT"),
        ("q1", "Letter, digit or underscore", "q1"),
        ("q1", "Other character", "STOP / ACCEPT")

    ]

    for current, input_char, next_state in identifier_transitions:

        print(
            f"{current:<20}"
            f"{input_char:<35}"
            f"{next_state}"
        )

    print("\nAccepting state: q1")

    print("\n" + "=" * 75)
    print("NUMBER FINITE AUTOMATON")
    print("=" * 75)

    print(
        f"{'Current State':<20}"
        f"{'Input':<35}"
        f"{'Next State'}"
    )

    number_transitions = [

        ("q0", "Digit", "q1"),
        ("q0", "Other character", "REJECT"),

        ("q1", "Digit", "q1"),
        ("q1", "Decimal point", "q2"),
        ("q1", "Other character", "STOP / ACCEPT INTEGER"),

        ("q2", "Digit", "q3"),
        ("q2", "Other character", "REJECT"),

        ("q3", "Digit", "q3"),
        ("q3", "Other character", "STOP / ACCEPT REAL")

    ]

    for current, input_char, next_state in number_transitions:

        print(
            f"{current:<20}"
            f"{input_char:<35}"
            f"{next_state}"
        )

    print("\nAccepting states: q1 and q3")


# ============================================================
# 10. TOKEN DISPLAY
# ============================================================

def display_tokens(title, tokens):

    print("\n" + "=" * 85)
    print(title)
    print("=" * 85)

    print(
        f"{'TYPE':<15}"
        f"{'VALUE':<20}"
        f"{'POSITION':<15}"
        f"{'LINE':<10}"
        f"{'COLUMN'}"
    )

    print("-" * 85)

    if not tokens:
        print("No tokens found.")
        return

    for token in tokens:

        print(
            f"{token['type']:<15}"
            f"{token['value']:<20}"
            f"{token['position']:<15}"
            f"{token['line']:<10}"
            f"{token['column']}"
        )


# ============================================================
# 11. ERROR REPORTING
# ============================================================

def display_errors(tokens):

    errors = [
        token for token in tokens
        if token["type"] == "INVALID"
    ]

    print("\nLEXICAL ERRORS")
    print("-" * 65)

    if not errors:

        print("No lexical errors detected.")
        return

    for error in errors:

        print(
            f"Invalid character: {error['value']!r} "
            f"| Line: {error['line']} "
            f"| Column: {error['column']}"
        )


# ============================================================
# 12. COMPARISON BETWEEN BOTH ANALYZERS
# ============================================================

def compare_analyzers(source_code):

    regex_tokens = lexical_analysis_regex(source_code)

    fa_tokens = lexical_analysis_fa(source_code)

    display_tokens(
        "STAGE 1 - REGULAR EXPRESSIONS",
        regex_tokens
    )

    display_tokens(
        "STAGE 2 - FINITE AUTOMATA",
        fa_tokens
    )

    equivalent = regex_tokens == fa_tokens

    print("\n" + "=" * 65)
    print("COMPARISON RESULT")
    print("=" * 65)

    if equivalent:

        print("SUCCESS: Both analyzers produce identical tokens.")

    else:

        print("WARNING: The token sequences are different.")

        print("\nDifferences:")

        print("Regex:", regex_tokens)
        print("FA:", fa_tokens)

    display_errors(fa_tokens)

    return equivalent


# ============================================================
# 13. IDENTIFIER TESTS
# ============================================================

def test_identifiers():

    print("\nIDENTIFIER RECOGNITION TESTS")
    print("-" * 65)

    tests = [

        ("total", True),
        ("_value", True),
        ("x2", True),
        ("value_123", True),
        ("2value", False),
        ("total!", False),
        ("", False)

    ]

    passed = 0

    for word, expected in tests:

        result = is_identifier(word)

        status = "PASS" if result == expected else "FAIL"

        print(
            f"{word!r:<20}"
            f"Expected: {str(expected):<8}"
            f"Result: {str(result):<8}"
            f"{status}"
        )

        if result == expected:
            passed += 1

    print(f"\nIdentifier tests: {passed}/{len(tests)} passed.")

    return passed == len(tests)


# ============================================================
# 14. NUMBER TESTS
# ============================================================

def test_numbers():

    print("\nNUMBER RECOGNITION TESTS")
    print("-" * 65)

    tests = [

        ("25", "INTEGER"),
        ("100", "INTEGER"),
        ("3.14", "REAL"),
        ("0.5", "REAL"),
        ("12.", None),
        (".5", None),
        ("12a", None),
        ("", None)

    ]

    passed = 0

    for word, expected in tests:

        result = recognize_number(word)

        status = "PASS" if result == expected else "FAIL"

        print(
            f"{word!r:<15}"
            f"Expected: {str(expected):<10}"
            f"Result: {str(result):<10}"
            f"{status}"
        )

        if result == expected:
            passed += 1

    print(f"\nNumber tests: {passed}/{len(tests)} passed.")

    return passed == len(tests)


# ============================================================
# 15. COMPLETE LEXICAL ANALYSIS TESTS
# ============================================================

def test_source_codes():

    test_cases = {

        "Valid declarations": """
int total = 25;
float average = 3.5;
""",

        "Invalid character": """
int value = 12;
value = value @ 2;
""",

        "Identifier beginning with digit": """
int 2value = 10;
""",

        "Integer and real numbers": """
int a = 123;
float b = 12.3;
""",

        "Two-character operators": """
if (a == b && c != d) {
    x++;
}
""",

        "Decimal edge cases": """
int a = 12.;
float b = .5;
float c = 3.14;
"""

    }

    passed = 0

    total = len(test_cases)

    for title, source_code in test_cases.items():

        print("\n\n" + "#" * 85)
        print("TEST CASE:", title.upper())
        print("#" * 85)

        if compare_analyzers(source_code):
            passed += 1

    print("\n" + "=" * 65)
    print("SOURCE CODE TEST SUMMARY")
    print("=" * 65)

    print(f"Passed: {passed}/{total}")

    if passed == total:
        print("All analyzer comparison tests passed.")
    else:
        print("Some analyzer comparison tests failed.")

    return passed == total


# ============================================================
# 16. INTERACTIVE SOURCE CODE ANALYSIS
# ============================================================

def interactive_analysis():

    print("\n" + "=" * 65)
    print("INTERACTIVE LEXICAL ANALYSIS")
    print("=" * 65)

    print("Enter your source code.")
    print("Write END on a separate line to finish.")
    print("-" * 65)

    lines = []

    while True:

        try:
            line = input()

        except EOFError:
            break

        if line.strip() == "END":
            break

        lines.append(line)

    source_code = "\n".join(lines)

    if not source_code.strip():

        print("No source code entered.")
        return

    compare_analyzers(source_code)


# ============================================================
# 17. MAIN MENU
# ============================================================

def main():

    while True:

        print("\n" + "=" * 65)
        print("TP 2 - LEXICAL ANALYSIS USING FINITE AUTOMATA")
        print("Compiler Design")
        print("Author: YOUB ABDELILLAH")
        print("=" * 65)

        print("1. Display transition tables")
        print("2. Test identifier automaton")
        print("3. Test number automaton")
        print("4. Run all automatic tests")
        print("5. Analyze custom source code")
        print("6. Exit")

        print("-" * 65)

        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":

            display_transition_tables()

        elif choice == "2":

            test_identifiers()

        elif choice == "3":

            test_numbers()

        elif choice == "4":

            display_transition_tables()

            id_result = test_identifiers()

            number_result = test_numbers()

            source_result = test_source_codes()

            print("\nFINAL TEST REPORT")
            print("-" * 65)

            print("Identifier tests:", "PASS" if id_result else "FAIL")
            print("Number tests:", "PASS" if number_result else "FAIL")
            print("Analyzer comparison:", "PASS" if source_result else "FAIL")

            if id_result and number_result and source_result:
                print("\nALL TESTS PASSED SUCCESSFULLY.")

            else:
                print("\nSOME TESTS FAILED.")

        elif choice == "5":

            interactive_analysis()

        elif choice == "6":

            print("\nThank you for using the lexical analyzer.")
            print("End of TP 2.")
            break

        else:

            print("Invalid choice. Please select a number from 1 to 6.")


# ============================================================
# 18. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
