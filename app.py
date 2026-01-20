import streamlit as st
import google.generativeai as genai
from PIL import Image
import io
import os

# --- CONFIGURATION ---
st.set_page_config(
    page_title="Question Paper Solver",
    page_icon="📝",
    layout="wide"
)

# --- CSS FOR A4 & STYLING ---
CUSTOM_CSS = """
<style>
    .report-view {
        background-color: white;
        padding: 40px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: #333;
        font-family: 'Times New Roman', serif;
    }
    .main-header {
        text-align: center;
        color: #4F8BF9;
    }
    h1, h2, h3 { color: #2c3e50; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---

def get_gemini_response(file_content, file_mime_type, prompt):
    """Interacts with the Gemini 2.0 Flash model."""
    try:
        # Fetch API Key from Streamlit Secrets
        api_key = st.secrets["GOOGLE_API_KEY"]
        genai.configure(api_key=api_key)
        
        generation_config = {
            "temperature": 0.4,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 8192,
        }

        # Using the Flash Preview model
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash-preview-09-2025", 
            generation_config=generation_config,
        )

        file_data = {
            "mime_type": file_mime_type,
            "data": file_content
        }

        response = model.generate_content([prompt, file_data])
        return response.text
    except Exception as e:
        return f"Error: {str(e)}"

def create_downloadable_html(markdown_content):
    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Solved Question Paper</title>
        <script type="text/javascript" id="MathJax-script" async
          src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js">
        </script>
        <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
        <style>
            body {{
                font-family: 'Times New Roman', serif;
                line-height: 1.6;
                max-width: 210mm;
                margin: 0 auto;
                padding: 20mm;
                background-color: white;
                color: black;
            }}
            @media print {{
                body {{ width: 210mm; height: 297mm; }}
            }}
            .math-block {{ overflow-x: auto; }}
            h1, h2 {{ border-bottom: 1px solid #ccc; padding-bottom: 10px; }}
            pre {{ background: #f4f4f4; padding: 10px; border-radius: 5px; }}
        </style>
    </head>
    <body>
        <div id="content"></div>
        <script>
            const rawMarkdown = `{markdown_content.replace('`', '\`').replace('${', '\\${')}`; 
            document.getElementById('content').innerHTML = marked.parse(rawMarkdown);
        </script>
    </body>
    </html>
    """
    return html_template

# --- MAIN APP UI ---

def main():
    st.title("🎓 Smart Question Paper Solver")
    st.caption("Powered by Gemini 2.0 Flash Preview")
    
    # Instructions Sidebar (No API Input)
    with st.sidebar:
        st.header("Instructions")
        st.write("1. Upload a Question Paper (PDF or Image).")
        st.write("2. Click 'Solve Paper'.")
        st.write("3. Download the result.")
        st.markdown("---")
        st.info("System Status: Online 🟢")

    # File Uploader
    uploaded_file = st.file_uploader("Upload Question Paper", type=["pdf", "jpg", "jpeg", "png"])

    if uploaded_file:
        mime_type = uploaded_file.type
        file_bytes = uploaded_file.getvalue()
        
        if "image" in mime_type:
            st.image(uploaded_file, caption="Uploaded Paper", use_container_width=True)
        elif "pdf" in mime_type:
            st.success("PDF Uploaded Successfully")

        if st.button("🚀 Solve Paper", type="primary"):
            with st.spinner("Analyzing questions and calculating solutions..."):
                
                prompt = """
                Act as a genius professor and academic tutor. 
                I have uploaded a question paper. Your task is to:
                
                1. Identify every question on the paper.
                2. Provide a detailed, step-by-step solution for each.
                3. If the question involves math, physics, or engineering, use LaTeX formatting strictly.
                   - Example: Use $ E = mc^2 $ for inline and $$ x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a} $$ for blocks.
                4. Structure the output clearly with Headings (## Question 1, ## Question 2).
                5. Explain the logic, don't just give the answer.
                6. Ignore watermark text or unrelated headers/footers.
                
                Format the final output in clean Markdown.
                """

                # Call backend function (API key handled internally)
                result_text = get_gemini_response(file_bytes, mime_type, prompt)

                # Display Results
                st.subheader("📝 Detailed Solutions")
                st.markdown(result_text)

                # Create Downloadable File
                html_file = create_downloadable_html(result_text)
                
                st.markdown("---")
                st.subheader("📥 Download")
                
                col1, col2 = st.columns([1, 2])
                with col1:
                    st.download_button(
                        label="📄 Download Print-Ready Solution",
                        data=html_file,
                        file_name="solved_paper.html",
                        mime="text/html",
                        help="Downloads an HTML file. Open it -> Ctrl+P -> Save as PDF."
                    )
                with col2:
                    st.info("💡 **Tip:** To get the PDF, download the HTML file, open it, and choose **Print -> Save as PDF**.")

if __name__ == "__main__":
    main()
