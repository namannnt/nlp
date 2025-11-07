import streamlit as st
from simplify import simplify_text
from grammar_corrector import correct_grammar

st.set_page_config(page_title="🧠 Adaptive Text Simplifier", page_icon="🧠", layout="centered")

st.title("🧠 Adaptive Text Simplifier")

text = st.text_area("Enter text to simplify:", height=200)

if st.button("Simplify Text"):
    if text.strip():
        simplified_text, score = simplify_text(text)
        simplified_text = correct_grammar(simplified_text)

        st.subheader("Simplified Output")
        st.write(simplified_text)

        st.info(f"📊 Readability Score: {score}")

        # Optional voice output
        try:
            import pyttsx3
            engine = pyttsx3.init()
            st.audio(engine.save_to_file(simplified_text, "output.mp3"))
            st.success("🔊 Text-to-speech ready (output.mp3 generated).")
        except Exception as e:
            st.warning("Voice output not available on this setup.")
    else:
        st.warning("Please enter some text before simplifying.")
