from pathlib import Path

app_file = Path("app.py")
code = app_file.read_text(encoding="utf-8")

marker = 'st.title("📚 College Notes Chatbot")'

style_code = '''st.markdown(
    "<style>" + open("style.css", encoding="utf-8").read() + "</style>",
    unsafe_allow_html=True
)

'''

if marker in code and "style.css" not in code:
    code = code.replace(marker, style_code + marker)
    app_file.write_text(code, encoding="utf-8")
    print("Professional styling applied successfully!")
else:
    print("Styling already applied or title marker not found.")
