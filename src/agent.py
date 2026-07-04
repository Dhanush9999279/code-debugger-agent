# src/agent.py
# WHAT THIS DOES: The BRAIN of the entire system
# It runs code → reads error → asks LLM to fix → runs again → repeats until fixed
# This "loop" is what makes it an AGENT, not just a chatbot

import ollama
from typing import Dict, List
from src.executor import run_python_code, format_execution_result
from src.parser import parse_error, build_fix_prompt

LANGUAGE_MODEL = "llama3.2"
MAX_ATTEMPTS = 5  # Maximum number of fix attempts before giving up


def extract_code_from_response(response: str) -> str:
    """
    Cleans up the LLM's response to get only the raw Python code.
    LLMs sometimes wrap code in ```python blocks even when told not to.
    This function strips all that away.
    
    Args:
        response (str): Raw response from LLM
    
    Returns:
        str: Clean Python code ready to run
    """
    # Remove markdown code blocks if present
    response = response.strip()
    
    if "```python" in response:
        response = response.split("```python")
        response = response.split("```")[0]
    elif "```" in response:
        response = response.split("```")[1]
        if "```" in response:
            response = response.split("```")[0]
    
    return response.strip()


def ask_llm_to_fix(prompt: str) -> str:
    """
    Sends the fix prompt to llama3.2 and gets back fixed code.
    
    Args:
        prompt: The detailed prompt from build_fix_prompt()
    
    Returns:
        str: The fixed Python code
    """
    response = ollama.chat(
        model=LANGUAGE_MODEL,
        messages=[
            {
                "role": "system",
                "content": """You are an expert Python debugger. 
When given broken code and an error message, you fix the code.
You return ONLY the fixed Python code — no explanations, no markdown, no code blocks.
Just raw Python code that can be executed directly."""
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    
    raw_response = response['message']['content']
    return extract_code_from_response(raw_response)


def debug_code(broken_code: str) -> Dict:
    """
    THE MAIN AGENT FUNCTION.
    
    Takes broken Python code and autonomously fixes it by:
    1. Running the code to see what error occurs
    2. Parsing the error to understand it
    3. Asking the LLM to fix it
    4. Running the fixed code
    5. Repeating until it works or MAX_ATTEMPTS is reached
    
    Args:
        broken_code (str): Python code that has errors
    
    Returns:
        dict with keys:
            success (bool): Whether the code was fixed
            original_code (str): The original broken code
            fixed_code (str): The working fixed code
            attempts (list): Full log of every attempt
            total_attempts (int): How many attempts it took
            final_output (str): Output from the working code
    """
    print(f"\n{'='*60}")
    print("   CODE DEBUGGER AGENT STARTING")
    print(f"{'='*60}\n")
    
    attempts_log = []
    current_code = broken_code
    
    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"[Agent] Attempt {attempt}/{MAX_ATTEMPTS}")
        print(f"[Agent] Running code...")
        
        # STEP 1: RUN the current code
        execution = run_python_code(current_code)
        result_summary = format_execution_result(execution)
        print(f"[Agent] {result_summary}")
        
        # Log this attempt
        attempt_log = {
            "attempt": attempt,
            "code": current_code,
            "success": execution["success"],
            "output": execution["output"],
            "error": execution["error"]
        }
        attempts_log.append(attempt_log)
        
        # STEP 2: CHECK if it worked
        if execution["success"]:
            print(f"\n[Agent] ✅ Code fixed in {attempt} attempt(s)!")
            print(f"[Agent] Output: {execution['output']}")
            return {
                "success": True,
                "original_code": broken_code,
                "fixed_code": current_code,
                "attempts": attempts_log,
                "total_attempts": attempt,
                "final_output": execution["output"]
            }
        
        # STEP 3: If failed, check if we have attempts left
        if attempt == MAX_ATTEMPTS:
            print(f"\n[Agent] ❌ Could not fix code after {MAX_ATTEMPTS} attempts.")
            break
        
        # STEP 4: PARSE the error
        print(f"[Agent] Parsing error...")
        error_info = parse_error(execution["error"])
        print(f"[Agent] Error type: {error_info['error_type']}")
        print(f"[Agent] Explanation: {error_info['simple_explanation']}")
        
        # STEP 5: ASK LLM to fix it
        print(f"[Agent] Asking {LANGUAGE_MODEL} to fix the code...")
        fix_prompt = build_fix_prompt(current_code, error_info, attempt)
        fixed_code = ask_llm_to_fix(fix_prompt)
        
        print(f"[Agent] Got fixed code. Trying again...\n")
        
        # STEP 6: UPDATE current code for next iteration
        current_code = fixed_code
    
    # If we reach here, all attempts failed
    return {
        "success": False,
        "original_code": broken_code,
        "fixed_code": current_code,
        "attempts": attempts_log,
        "total_attempts": MAX_ATTEMPTS,
        "final_output": ""
    }