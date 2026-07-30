import time
import streamlit as st
from google import genai
from PIL import Image
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Gemini Client
client = genai.Client()

st.set_page_config(
    page_title="AI Beauty & Style Consultant",
    page_icon="✨",
    layout="centered"
)

# --- Dark Theme Custom CSS ---
st.markdown("""
    <style>
    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    
    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        max-width: 650px;
    }

    h1 {
        color: #FFFFFF !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px;
        font-size: 2rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    p {
        color: #94A3B8 !important;
        font-size: 0.95rem;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #1E293B;
        padding: 6px;
        border-radius: 10px;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: transparent !important;
        border: none !important;
        color: #94A3B8;
        font-weight: 500;
        border-radius: 6px;
        padding: 8px 16px !important;
    }

    .stTabs [aria-selected="true"] {
        background-color: #334155 !important;
        color: #38BDF8 !important;
        font-weight: 600;
    }

    .stTextArea textarea {
        border-radius: 10px !important;
        border: 1px solid #334155 !important;
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        font-size: 0.95rem !important;
    }
    
    .stTextArea textarea:focus {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 0 1px #38BDF8 !important;
    }

    /* Primary CTA Button */
    div.stButton > button:first-child, div[data-testid="stFormSubmitButton"] > button {
        width: 100%;
        background: linear-gradient(135deg, #0284C7 0%, #38BDF8 100%);
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-size: 1rem;
        font-weight: 600;
        padding: 0.75rem 1rem;
        box-shadow: 0 4px 14px rgba(56, 189, 248, 0.2);
        transition: all 0.2s ease;
    }
    
    div.stButton > button:first-child:hover, div[data-testid="stFormSubmitButton"] > button:hover {
        opacity: 0.9;
        box-shadow: 0 6px 20px rgba(56, 189, 248, 0.35);
        color: #FFFFFF;
    }
    </style>
""", unsafe_allow_html=True)


def generate_until_success(prompt, image, system_instruction, max_attempts=6):
    """
    Queries Gemini with exponential backoff auto-retries for 429 and 503 errors.
    """
    wait_time = 4  # Initial retry pause in seconds

    for attempt in range(1, max_attempts + 1):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=[prompt, image],
                config={"system_instruction": system_instruction}
            )
            return response.text, None
            
        except Exception as e:
            err_msg = str(e)
            
            if ("429" in err_msg or "503" in err_msg) and attempt < max_attempts:
                st.toast(
                    f"Server busy/Rate limited. Retrying in {int(wait_time)}s... (Attempt {attempt}/{max_attempts})", 
                    icon="⏳"
                )
                time.sleep(wait_time)
                wait_time *= 1.5
                continue
            else:
                return None, f"Request failed: {err_msg}"
                
    return None, "Unable to get an answer right now. Please try again in a moment."


# Main Header
st.title("✨ AI Beauty & Style Consultant")
st.write("Analyze skin concerns or match the best hairstyles for your face structure.")

tab1, tab2 = st.tabs(["📁 Skincare Routine", "✂️ Hairstyle Matcher"])

# --- TAB 1: Skincare Routine ---
with tab1:
    with st.form("skincare_form"):
        st.subheader("Skin Concern Evaluation")
        uploaded_skin = st.file_uploader(
            "Upload Skin Image", 
            type=["jpg", "jpeg", "png"], 
            key="skin_file"
        )
        camera_skin = st.camera_input("Or take a live photo", key="skin_cam")
        
        skincare_text = st.text_area(
            "Symptoms & Details", 
            placeholder="Describe your skin concern (e.g., dry patches, redness, breakout)...", 
            key="skin_text"
        )
        
        submit_skincare = st.form_submit_button("Generate Skincare Routine")

    if submit_skincare:
        final_skin_file = uploaded_skin if uploaded_skin else camera_skin
        
        if final_skin_file and skincare_text:
            with st.spinner("Analyzing skin profile... Retrying automatically if busy."):
                img = Image.open(final_skin_file)
                sys_prompt = (
                    "You are an expert AI Skincare Assistant. Analyze the provided image and symptoms. "
                    "Provide a clean Markdown format with headers: "
                    "1) Potential Cosmetic Concern, 2) Helpful Daily Habits, "
                    "3) Target Ingredients, 4) Ingredients to Avoid. "
                    "End with a clear medical disclaimer."
                )
                
                result, error = generate_until_success(skincare_text, img, sys_prompt)
                
                if result:
                    st.success("Analysis Complete!")
                    st.markdown(result)
                    st.download_button(
                        label="📥 Download Skincare Routine",
                        data=result,
                        file_name="my_skincare_routine.txt",
                        mime="text/plain"
                    )
                else:
                    st.error(error)
        else:
            st.warning("Please provide both an image and a description of your symptoms.")

# --- TAB 2: Hairstyle Matcher ---
with tab2:
    with st.form("hair_form"):
        st.subheader("Face Shape & Hairstyle Matcher")
        uploaded_hair = st.file_uploader(
            "Upload Face Image", 
            type=["jpg", "jpeg", "png"], 
            key="hair_file"
        )
        camera_hair = st.camera_input("Or take a live photo", key="hair_cam")
        
        hair_text = st.text_area(
            "Preferences (Optional)", 
            placeholder="e.g., Straight hair, medium length, low maintenance...", 
            key="hair_text"
        )
        
        submit_hair = st.form_submit_button("Find My Best Hairstyles")

    if submit_hair:
        final_hair_file = uploaded_hair if uploaded_hair else camera_hair
        
        if final_hair_file:
            with st.spinner("Analyzing face structure & calculating 1-10 scores..."):
                img = Image.open(final_hair_file)
                sys_prompt = (
                    "You are a modern celebrity hairstylist and image consultant. "
                    "Analyze face structure, jawline, forehead shape, and hair texture. "
                    "Provide output strictly in Markdown:\n\n"
                    "### 👤 Face & Hair Analysis\n"
                    "- **Detected Face Shape:**\n"
                    "- **Detected Hair Type/Texture:**\n\n"
                    "### ✂️ Top 3 Hairstyle Recommendations\n"
                    "#### 1. [Hairstyle Name] — Score: X/10 ⭐\n"
                    "- **Why it works:**\n"
                    "- **Styling Tip:**\n\n"
                    "#### 2. [Hairstyle Name] — Score: X/10 ⭐\n"
                    "- **Why it works:**\n"
                    "- **Styling Tip:**\n\n"
                    "#### 3. [Hairstyle Name] — Score: X/10 ⭐\n"
                    "- **Why it works:**\n"
                    "- **Styling Tip:**"
                )
                
                prompt_input = hair_text if hair_text else "Analyze my face shape and recommend 3 hairstyles."
                result, error = generate_until_success(prompt_input, img, sys_prompt)
                
                if result:
                    st.success("Hairstyle Match Complete!")
                    st.markdown(result)
                    st.download_button(
                        label="📥 Download Recommendations",
                        data=result,
                        file_name="my_hairstyles.txt",
                        mime="text/plain"
                    )
                else:
                    st.error(error)
        else:
            st.warning("Please upload or take a photo of your face first.")