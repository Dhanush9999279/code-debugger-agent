# main.py
# HOW TO RUN: python main.py
# Paste broken code, agent fixes it automatically in terminal

from src.agent import debug_code


# ── TEST CASES — broken code examples ────────────────────────────
TEST_CASES = [
    {
        "name": "NameError — undefined variable",
        "code": """
def greet(name):
    message = "Hello " + nme  # typo: nme instead of name
    return message

print(greet("Dhanush"))
"""
    },
    {
        "name": "SyntaxError — missing colon",
        "code": """
def add(a, b)
    return a + b

print(add(5, 3))
"""
    },
    {
        "name": "TypeError — wrong types",
        "code": """
age = "25"
years_to_30 = 30 - age  # can't subtract string from int
print(f"Years until 30: {years_to_30}")
"""
    },
    {
        "name": "IndexError — list out of range",
        "code": """
numbers = [1, 2, 3]
print(numbers[5])  # index 5 doesn't exist
"""
    },
    {
        "name": "ZeroDivisionError",
        "code": """
def calculate_average(total, count):
    return total / count

result = calculate_average(100, 0)  # dividing by zero
print(result)
"""
    }
]


def run_single_test(broken_code: str):
    """Runs the agent on one piece of broken code."""
    result = debug_code(broken_code)

    print("\n" + "="*60)
    if result["success"]:
        print(f"✅ FIXED in {result['total_attempts']} attempt(s)!")
        print(f"\nORIGINAL BROKEN CODE:")
        print(result["original_code"])
        print(f"\nFIXED CODE:")
        print(result["fixed_code"])
        print(f"\nOUTPUT:")
        print(result["final_output"])
    else:
        print(f"❌ Could not fix after {result['total_attempts']} attempts.")
        print(f"\nLast version of code:")
        print(result["fixed_code"])
    print("="*60)


def interactive_mode():
    """Let user paste their own broken code."""
    print("\n" + "="*60)
    print("   CODE DEBUGGER AGENT — INTERACTIVE MODE")
    print("="*60)
    print("Paste your broken Python code below.")
    print("When done, type 'END' on a new line and press Enter.")
    print("Type 'quit' to exit.\n")

    while True:
        print("Paste your broken code (type END when done, quit to exit):")
        lines = []

        while True:
            line = input()
            if line.strip().upper() == "END":
                break
            if line.strip().lower() == "quit":
                print("Goodbye!")
                return
            lines.append(line)

        if lines:
            broken_code = "\n".join(lines)
            run_single_test(broken_code)


def main():
    print("\n" + "="*60)
    print("   CODE DEBUGGER AI AGENT")
    print("   Built with llama3.2 — 100% Local, Free")
    print("="*60)
    print("\nChoose mode:")
    print("1. Run built-in test cases (see agent fix 5 broken programs)")
    print("2. Paste your own broken code")
    print("3. Run just one quick test")

    choice = input("\nEnter 1, 2, or 3: ").strip()

    if choice == "1":
        print(f"\nRunning {len(TEST_CASES)} test cases...\n")
        for i, test in enumerate(TEST_CASES):
            print(f"\n{'='*60}")
            print(f"TEST {i+1}: {test['name']}")
            print(f"{'='*60}")
            run_single_test(test["code"])

    elif choice == "2":
        interactive_mode()

    elif choice == "3":
        print("\nRunning quick test — NameError fix...\n")
        run_single_test(TEST_CASES[0]["code"])

    else:
        print("Invalid choice. Running quick test...")
        run_single_test(TEST_CASES[0]["code"])


if __name__ == "__main__":
    main()