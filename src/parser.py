# src/parser.py
# WHAT THIS DOES: Reads error messages and understands what type of error it is
# Think of it like: a doctor reading symptoms and saying "this is a fever"

from typing import Dict


# All the common Python error types explained simply
ERROR_EXPLANATIONS = {
    "SyntaxError": "The code has a writing mistake — like a missing colon, bracket, or quote",
    "IndentationError": "The spacing/tabs are wrong — Python is very strict about indentation",
    "NameError": "Using a variable or function that was never defined",
    "TypeError": "Using the wrong type — like adding a number to a string",
    "ValueError": "Right type but wrong value — like int('hello')",
    "IndexError": "Trying to access a list position that doesn't exist",
    "KeyError": "Trying to access a dictionary key that doesn't exist",
    "AttributeError": "Trying to use a method or property that doesn't exist on an object",
    "ImportError": "Trying to import a library that isn't installed",
    "ModuleNotFoundError": "The module/library cannot be found",
    "ZeroDivisionError": "Dividing a number by zero",
    "FileNotFoundError": "Trying to open a file that doesn't exist",
    "RecursionError": "Function calling itself too many times — infinite recursion",
    "MemoryError": "Program used too much memory",
    "RuntimeError": "Something went wrong while the code was running",
    "StopIteration": "Iterator has no more items",
    "OverflowError": "Number is too large for Python to handle",
    "PermissionError": "No permission to access a file or resource",
}


def parse_error(error_message: str) -> Dict:
    """
    Reads an error message and extracts useful information from it.
    
    Args:
        error_message (str): The raw error from Python (stderr output)
    
    Returns:
        dict with keys:
            error_type (str): e.g. "NameError", "SyntaxError"
            error_line (str): The specific line that caused the error
            error_detail (str): The actual error message
            simple_explanation (str): What this error means in plain English
            line_number (int or None): Which line number caused it
    """
    if not error_message:
        return {
            "error_type": "Unknown",
            "error_line": "",
            "error_detail": "No error message",
            "simple_explanation": "Unknown error occurred",
            "line_number": None
        }
    
    lines = error_message.strip().split('\n')
    
    # Find the error type (last line usually has it)
    error_type = "Unknown"
    error_detail = error_message
    
    for line in reversed(lines):
        for known_error in ERROR_EXPLANATIONS.keys():
            if known_error in line:
                error_type = known_error
                error_detail = line
                break
        if error_type != "Unknown":
            break
    
    # Find the line number
    line_number = None
    error_line = ""
    for line in lines:
        if "line " in line.lower() and "File" in line:
            try:
                # Extract line number from "File "...", line 5"
                parts = line.split("line ")
                if len(parts) > 1:
                    num_str = parts[1].split(",")[0].strip()
                    line_number = int(num_str)
            except:
                pass
        if line.strip().startswith("^") or (line_number and "line" not in line.lower() and line.strip()):
            error_line = line.strip()
    
    simple_explanation = ERROR_EXPLANATIONS.get(
        error_type,
        "An unexpected error occurred while running the code"
    )
    
    return {
        "error_type": error_type,
        "error_line": error_line,
        "error_detail": error_detail,
        "simple_explanation": simple_explanation,
        "line_number": line_number,
        "full_error": error_message
    }


def build_fix_prompt(original_code: str, error_info: Dict, attempt: int) -> str:
    """
    Builds a clear prompt for the LLM explaining what went wrong
    and asking it to fix the code.
    
    Args:
        original_code: The broken code
        error_info: Output from parse_error()
        attempt: Which attempt number this is (1, 2, 3...)
    
    Returns:
        str: A detailed prompt for the LLM
    """
    prompt = f"""You are an expert Python debugger. A piece of Python code has an error. Your job is to fix it.

ATTEMPT NUMBER: {attempt}

BROKEN CODE:
```python
{original_code}
```

ERROR TYPE: {error_info['error_type']}
ERROR MESSAGE: {error_info['error_detail']}
SIMPLE EXPLANATION: {error_info['simple_explanation']}
"""
    
    if error_info['line_number']:
        prompt += f"ERROR ON LINE: {error_info['line_number']}\n"
    
    prompt += """
YOUR TASK:
1. Identify exactly what is wrong
2. Fix ONLY what is broken — don't rewrite the entire code unnecessarily
3. Return ONLY the fixed Python code
4. Do NOT include any explanation, markdown, or code blocks
5. Do NOT include ```python or ``` markers
6. Return JUST the raw fixed Python code that can be run directly

FIXED CODE:"""
    
    return prompt