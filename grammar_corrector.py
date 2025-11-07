import language_tool_python
import os

# Global tool instance
_GRAMMAR_TOOL = None

def load_tool():
    """Load LanguageTool once (cached, offline if available)."""
    global _GRAMMAR_TOOL
    
    if _GRAMMAR_TOOL is not None:
        return _GRAMMAR_TOOL
    
    try:
        # Path to your local LanguageTool directory
        TOOL_PATH = r"C:/Users/CL508_28/Downloads/LanguageTool-stable"

        # Check if the path exists
        if not os.path.exists(TOOL_PATH):
            print("⚠️ Local LanguageTool not found, switching to online mode...")
            _GRAMMAR_TOOL = language_tool_python.LanguageTool('en-US')
            return _GRAMMAR_TOOL

        # Force LanguageTool to use the local path (offline)
        _GRAMMAR_TOOL = language_tool_python.LanguageTool('en-US', path=TOOL_PATH)
        print("✅ Using local LanguageTool (offline mode)")
        return _GRAMMAR_TOOL

    except Exception as e:
        print(f"⚠️ Failed to load local LanguageTool, falling back to online mode. Error: {e}")
        _GRAMMAR_TOOL = language_tool_python.LanguageTool('en-US')
        return _GRAMMAR_TOOL

def correct_grammar(text):
    """Fix grammar using cached LanguageTool instance."""
    tool = load_tool()
    matches = tool.check(text)
    corrected = language_tool_python.utils.correct(text, matches)
    return corrected
