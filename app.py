# app.py
# HOW TO RUN: streamlit run app.py

import streamlit as st
from src.agent import debug_code

st.set_page_config(
    page_title="Code Debugger Agent",
    page_icon="🔧",
    layout="wide"
)

if "history" not in st.session_state:
    st.session_state.history = []

EXAMPLES = {
    "NameError — typo in variable": "def greet(name):\n    message = 'Hello ' + nme\n    return message\n\nprint(greet('Dhanush'))",
    "SyntaxError — missing colon": "def add(a, b)\n    return a + b\n\nprint(add(5, 3))",
    "TypeError — wrong types": "age = '25'\nyears_to_30 = 30 - age\nprint(years_to_30)",
    "ZeroDivisionError": "def average(total, count):\n    return total / count\n\nprint(average(100, 0))",
    "IndexError — out of range": "numbers = [1, 2, 3]\nprint(numbers[10])"
}

# ── SIDEBAR ───────────────────────────────────────────────────────
with st.sidebar:
    st.title("🔧 Code Debugger Agent")
    st.markdown("**AI that fixes broken Python code autonomously.**")
    st.divider()

    st.markdown("### How It Works")
    st.markdown("1. Paste broken code")
    st.markdown("2. Agent runs it — sees the error")
    st.markdown("3. Agent asks llama3.2 to fix it")
    st.markdown("4. Agent runs fixed code")
    st.markdown("5. Repeats until working")
    st.divider()

    st.markdown("### Load Example")
    example_choice = st.selectbox(
        "Choose a broken code example:",
        ["None"] + list(EXAMPLES.keys())
    )
    st.divider()
    st.markdown("**Built by Dhanush**")
    st.markdown("IIT Madras")
    st.markdown("[GitHub](https://github.com/Dhanush9999279)")

# ── MAIN AREA ──────────────────────────────────────────────────────
st.title("🔧 Code Debugger AI Agent")
st.markdown("Paste broken Python code. The AI agent **autonomously fixes it** — running, reading errors, correcting until it works.")
st.divider()

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Paste Your Broken Code")

    default_code = ""
    if example_choice != "None":
        default_code = EXAMPLES[example_choice]

    broken_code = st.text_area(
        "Broken Python code here:",
        value=default_code,
        height=300,
        placeholder="Paste your broken Python code here..."
    )

    fix_button = st.button("🚀 Debug & Fix Code", type="primary", use_container_width=True)

with col2:
    st.markdown("### Agent Output")

    if fix_button and broken_code.strip():
        with st.spinner("Agent is working... running, reading errors, fixing..."):
            result = debug_code(broken_code)

        if result["success"]:
            st.success(f"✅ Fixed in {result['total_attempts']} attempt(s)!")
            st.markdown("#### Fixed Code")
            st.code(result["fixed_code"], language="python")
            if result["final_output"]:
                st.markdown("#### Output")
                st.code(result["final_output"])
        else:
            st.error(f"❌ Could not fix after {result['total_attempts']} attempts.")
            st.markdown("#### Last attempt:")
            st.code(result["fixed_code"], language="python")

        with st.expander(f"📋 View all {result['total_attempts']} attempt(s)"):
            for attempt in result["attempts"]:
                st.markdown(f"**Attempt {attempt['attempt']}**")
                if attempt["success"]:
                    st.success("✅ Worked!")
                    if attempt["output"]:
                        st.code(attempt["output"])
                else:
                    st.error(f"❌ {attempt['error'][:200]}")
                st.code(attempt["code"], language="python")
                st.divider()

        st.session_state.history.append({
            "original": broken_code,
            "fixed": result["fixed_code"],
            "success": result["success"],
            "attempts": result["total_attempts"]
        })

    elif fix_button and not broken_code.strip():
        st.warning("Please paste some broken code first!")
    else:
        st.info("👈 Paste broken code on the left and click **Debug & Fix Code**")

if st.session_state.history:
    st.divider()
    st.markdown("### Previous Fixes This Session")
    for i, item in enumerate(reversed(st.session_state.history)):
        status = "✅" if item["success"] else "❌"
        with st.expander(f"{status} Fix #{len(st.session_state.history)-i} — {item['attempts']} attempt(s)"):
            st.code(item["fixed"], language="python")