# src/executor.py
# WHAT THIS DOES: Actually RUNS Python code and captures what happens
# Think of it like: press "Run" button and capture every output and every error

import subprocess
import sys
import tempfile
import os
from typing import Dict


def run_python_code(code: str, timeout: int = 10) -> Dict:
    """
    Runs Python code in a safe isolated environment.
    
    HOW IT WORKS:
    1. Saves the code to a temporary file
    2. Runs that file using Python
    3. Captures everything — output, errors, exit code
    4. Deletes the temporary file
    5. Returns everything as a dictionary
    
    Args:
        code (str): The Python code to run
        timeout (int): Max seconds to wait before giving up (default 10)
    
    Returns:
        dict with keys:
            success (bool): True if code ran without errors
            output (str): What the code printed
            error (str): The error message if it crashed
            exit_code (int): 0 = success, anything else = error
    """
    # Step 1: Create a temporary file to store the code
    # We use a temp file so we don't pollute the project folder
    tmp_file = tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.py',
        delete=False,
        encoding='utf-8'
    )
    
    try:
        # Step 2: Write the code into the temp file
        tmp_file.write(code)
        tmp_file.close()
        
        # Step 3: Run the temp file using the SAME Python that's running now
        # sys.executable gives us the exact path to our venv's Python
        result = subprocess.run(
            [sys.executable, tmp_file.name],
            capture_output=True,   # capture both stdout and stderr
            text=True,             # return strings not bytes
            timeout=timeout        # don't wait forever
        )
        
        # Step 4: Return the results
        return {
            "success": result.returncode == 0,
            "output": result.stdout.strip(),
            "error": result.stderr.strip(),
            "exit_code": result.returncode,
            "code": code
        }
        
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "output": "",
            "error": f"Code timed out after {timeout} seconds. Possible infinite loop.",
            "exit_code": -1,
            "code": code
        }
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": f"Failed to execute code: {str(e)}",
            "exit_code": -1,
            "code": code
        }
    finally:
        # Step 5: Always delete the temp file even if something crashed
        if os.path.exists(tmp_file.name):
            os.unlink(tmp_file.name)


def format_execution_result(result: Dict) -> str:
    """
    Formats the execution result into a readable string for the agent.
    
    Args:
        result: Output from run_python_code()
    
    Returns:
        str: A clean summary of what happened
    """
    if result["success"]:
        if result["output"]:
            return f"✅ Code ran successfully!\nOutput:\n{result['output']}"
        else:
            return "✅ Code ran successfully! (No output)"
    else:
        return f"❌ Code failed!\nError:\n{result['error']}"