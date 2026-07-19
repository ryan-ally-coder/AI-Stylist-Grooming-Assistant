import streamlit as st
from google import genai
from PIL import Image

# 1. Initialize the Google Gemini Client (Make sure model="gemini-3.5-flash" is used)
client = genai.Client()

st.set_page_config(page_title="AI Skincare Routine Consultant", layout="centered")
st.title("✨ AI Skincare Routine Consultant")
st.write("Upload a photo or snap a quick picture of your skin concern, then type your symptoms.")

# Create two tabs so the user can easily choose their input method
tab1, tab2 = st.tabs(["📁 Upload Image", "📸 Take Live Photo"])

uploaded_file = None
camera_file = None

with tab1:
    uploaded_file = st.file_uploader("Upload Skin Image", type=["jpg", "jpeg", "png"])

with tab2:
    camera_file = st.camera_input("Take a picture of your skin concern")

# Combine inputs: grab whichever one the user provided
final_image_file = uploaded_file if uploaded_file else camera_file

user_text = st.text_area("What are your main symptoms? (e.g., 'Dry, itchy patches for 3 days')")

# Display a preview if an image is ready
if final_image_file:
    st.image(final_image_file, caption="Selected Image Preview", width=300)

# 3. Handle the Submission
if st.button("Generate My Routine"):
    if final_image_file and user_text:
        with st.spinner("Analyzing your skin and symptoms..."):
            # Open the file as a PIL image for Gemini
            img = Image.open(final_image_file)
            
            system_instruction = (
                "You are an expert AI Skincare Assistant. Analyze the user's provided image "
                "and their symptoms. Identify the likely cosmetic skin concern (e.g., dry skin, "
                "mild acne, irritation). Provide a structured advice layout covering: "
                "1) Potential Cosmetic Concern, 2) Helpful Daily Habits, 3) Skincare Ingredients to target, "
                "and 4) Ingredients to completely avoid. End with a strong medical disclaimer."
            )
            
            # Send everything to Gemini 3.5 Flash
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=[user_text, img],
                config={"system_instruction": system_instruction}
            )
            
            st.success("Analysis Ready!")
            st.markdown(response.text)
    else:
        st.warning("Please make sure you have provided an image (via upload or camera) and typed your symptoms.")