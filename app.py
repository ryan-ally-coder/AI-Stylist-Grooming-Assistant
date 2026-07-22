import streamlit as st
from google import genai
from PIL import Image
from dotenv import load_dotenv

# Load environment variables
load_dotenv()  

# Initialize Gemini Client
client = genai.Client()

st.set_page_config(
    page_title="Skincare AI", 
    page_icon="✨",
    layout="centered"
)

# --- Modern Dark Theme Custom CSS ---
st.markdown("""
    <style>
    /* Dark background */
    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    
    /* Center layout container */
    .block-container {
        padding-top: 3rem;
        padding-bottom: 3rem;
        max-width: 600px;
    }

    /* Headings */
    h1 {
        color: #FFFFFF !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px;
        font-size: 2.2rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    p {
        color: #94A3B8 !important;
        font-size: 0.95rem;
    }

    /* Dark Mode Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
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

    /* Dark Text Inputs */
    .stTextArea textarea {
        border-radius: 10px !important;
        border: 1px solid #334155 !important;
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        font-size: 0.95rem !important;
        box-shadow: none !important;
    }
    
    .stTextArea textarea:focus {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 0 1px #38BDF8 !important;
    }

    /* Dark Mode File Uploader & Camera */
    [data-testid="stFileUploader"], [data-testid="stCameraInput"] {
        background-color: #1E293B;
        border: 1px dashed #334155;
        border-radius: 12px;
        padding: 10px;
    }

    /* Primary CTA Button */
    div.stButton > button:first-child {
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
    
    div.stButton > button:first-child:hover {
        opacity: 0.9;
        box-shadow: 0 6px 20px rgba(56, 189, 248, 0.35);
        color: #FFFFFF;
    }

    /* Streamlit Alert Card Overrides */
    .stAlert {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border-radius: 10px !important;
        border: 1px solid #334155 !important;
    }
    </style>
""", unsafe_allow_html=True)

# Main Title & Subtitle
st.title("✨ Skincare AI")
st.write("Upload an image or snap a photo for an instant cosmetic skincare evaluation.")

# Input Navigation
tab1, tab2 = st.tabs(["Upload Photo", "Take Photo"])

uploaded_file = None
camera_file = None

with tab1:
    uploaded_file = st.file_uploader("Upload Skin Image", type=["jpg", "jpeg", "png"], label_visibility="collapsed")

with tab2:
    camera_file = st.camera_input("Take a picture of your skin concern", label_visibility="collapsed")

final_image_file = uploaded_file if uploaded_file else camera_file

st.write("")
user_text = st.text_area("Symptoms", placeholder="Describe what you are experiencing (e.g., dryness, red patches, breakout)...", label_visibility="collapsed")

# Preview
if final_image_file:
    st.image(final_image_file, caption="Selected Image Preview", use_container_width=True)

st.write("")

# Action Button
if st.button("Generate My Routine"):
    if final_image_file and user_text:
        with st.spinner("Analyzing skin profile..."):
            try:
                img = Image.open(final_image_file)
                
                system_instruction = (
                    "You are an expert AI Skincare Assistant. Analyze the user's provided image "
                    "and their symptoms. Identify the likely cosmetic skin concern (e.g., dry skin, "
                    "mild acne, irritation). Provide a structured advice layout covering: "
                    "1) Potential Cosmetic Concern, 2) Helpful Daily Habits, 3) Skincare Ingredients to target, "
                    "and 4) Ingredients to completely avoid. End with a strong medical disclaimer."
                )
                
                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=[user_text, img],
                    config={"system_instruction": system_instruction}
                )
                
                st.success("Analysis Complete")
                st.markdown(response.text)
                
            except Exception as e:
                st.error(f"An error occurred: {e}")
    else:
        st.warning("Please provide both an image and a brief description of your symptoms.")