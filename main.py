import streamlit as st
import base64
import os
import re
import requests
from groq import Groq
from dotenv import load_dotenv

# --- CONFIG ---
load_dotenv(override=True)
st.set_page_config(layout="wide", page_title="AI Interior Designer")

# Initialize API Clients
groq_api_key = os.getenv("GROQ_API_KEY")
hf_api_key = os.getenv("HF_API_KEY")

if not groq_api_key or not hf_api_key:
    st.error("Missing API Keys. Ensure both GROQ_API_KEY and HF_API_KEY are in your .env file.")
    st.stop()

groq_client = Groq(api_key=groq_api_key)


# --- HELPER FUNCTIONS ---
def encode_image(uploaded_file):
    """Encodes the uploaded image to Base64 format for the API."""
    return base64.b64encode(uploaded_file.getvalue()).decode('utf-8')


def analyze_room_and_draft_prompt(image_b64, target_style):
    """Step 1: Llama 4 acts as the Designer and Prompt Engineer"""
    prompt = f"""
    You are an expert Interior Designer. 
    Analyze this photo of a room and provide a plan to transform it into a {target_style} style.

    Format your response EXACTLY like this:

    ### 🔍 Current State Analysis
    (Describe what you see: lighting, layout, and room structure)

    ### 🛋️ Design Recommendations
    (Recommend specific furniture, colors, and textures to achieve the {target_style} look)

    <prompt>
    (Write a highly detailed, 2-3 sentence image generation prompt describing the NEW {target_style} room. Include lighting, colors, specific furniture, and explicitly mention the original room's window/door placement so the structure stays the same. Do not include any text formatting here.)
    </prompt>
    """

    try:
        completion = groq_client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}
                        }
                    ]
                }
            ],
            temperature=0.5,
            max_tokens=2000
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"


def generate_new_room_image(dalle_prompt):
    """Step 2: Hugging Face API acts as the FREE 3D Renderer"""
    try:
        # Using the NEW Hugging Face router endpoint for Serverless Inference
        API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"
        headers = {"Authorization": f"Bearer {hf_api_key}"}

        # Hugging Face expects a JSON payload
        payload = {"inputs": dalle_prompt}

        # We set a slightly longer timeout in case the free model is waking up
        response = requests.post(API_URL, headers=headers, json=payload, timeout=120)

        if response.status_code == 200:
            return response.content  # Return the raw image bytes
        else:
            return f"Error: Hugging Face API returned status {response.status_code}. Details: {response.text}"
    except Exception as e:
        return f"Error: {str(e)}"


# --- UI LAYOUT ---
st.title("🛋️ Virtual Interior Design Consultant")
st.markdown("Upload a photo of your room, pick an aesthetic, and let AI redraw your space.")

col1, col2 = st.columns([1, 1], gap="large")

# --- LEFT COLUMN: INPUT ---
with col1:
    st.subheader("1. Current Room")
    img_file = st.file_uploader("Upload an image of your space (Keep file size under 4MB)", type=['png', 'jpg', 'jpeg'])

    if img_file:
        st.image(img_file, width='stretch')

        target_style = st.selectbox(
            "Select Aesthetic:",
            ["Mid-Century Modern", "Industrial Loft", "Scandinavian Minimalist", "Bohemian (Boho)",
             "Japanese Zen (Japandi)"]
        )

        if st.button("✨ Redesign My Room", type="primary", width='stretch'):

            with st.spinner("🧠 Step 1: AI is analyzing your room's structure..."):
                b64_img = encode_image(img_file)
                full_response = analyze_room_and_draft_prompt(b64_img, target_style)

                # Robustly extract the text between <prompt> tags, OR use the fallback
                prompt_match = re.search(r"<prompt>(.*?)</prompt>", full_response, re.DOTALL | re.IGNORECASE)

                if prompt_match:
                    st.session_state['image_prompt'] = prompt_match.group(1).strip()
                    st.session_state['report'] = re.sub(r"<prompt>.*?</prompt>", "", full_response,
                                                        flags=re.DOTALL | re.IGNORECASE).strip()
                else:
                    # BULLETPROOF FALLBACK
                    lines = [line.strip() for line in full_response.split('\n') if line.strip()]
                    if len(lines) > 2:
                        st.session_state['image_prompt'] = lines[-1]
                        st.session_state['report'] = "\n\n".join(lines[:-1])
                    else:
                        st.session_state['report'] = full_response
                        st.session_state['image_prompt'] = None
                        st.session_state['image_error'] = "The AI failed to write a prompt. Please try again."

            # Only trigger image generation if the prompt successfully extracted
            if st.session_state.get('image_prompt') and not st.session_state['image_prompt'].startswith("Error"):
                with st.spinner(
                        "🎨 Step 2: Hugging Face SDXL is rendering your new furniture... (This takes about 15-30 seconds)"):
                    image_result = generate_new_room_image(st.session_state['image_prompt'])

                    if isinstance(image_result, str) and image_result.startswith("Error"):
                        st.session_state['image_error'] = image_result
                        st.session_state['new_image_data'] = None
                    else:
                        st.session_state['new_image_data'] = image_result
                        st.session_state['image_error'] = None

            st.rerun()

# --- RIGHT COLUMN: OUTPUT ---
with col2:
    st.subheader("2. Redesigned Room")

    # 🚨 DEBUG BLOCKS
    if 'report' in st.session_state and "Error:" in st.session_state['report']:
        st.error(f"Groq API Error: {st.session_state['report']}")

    if 'image_error' in st.session_state and st.session_state['image_error']:
        st.error(f"Image API Error: {st.session_state['image_error']}")

    # 1. ALWAYS show the text report if it exists
    if 'report' in st.session_state and "Error:" not in st.session_state['report']:
        with st.expander("Read the Design Report", expanded=True):
            st.markdown(st.session_state['report'])

    # 2. Show the Image ONLY if it successfully generated and downloaded
    if 'new_image_data' in st.session_state and st.session_state['new_image_data']:
        st.image(st.session_state['new_image_data'], caption=f"Your new {target_style} space", width='stretch')

    # 3. Show the image prompt ONLY if it was successfully extracted
    if 'image_prompt' in st.session_state and st.session_state['image_prompt'] and not st.session_state[
        'image_prompt'].startswith("Error"):
        with st.expander("See the Auto-Generated Prompt"):
            st.info(st.session_state['image_prompt'])

    # 4. Show the placeholder ONLY if nothing has happened yet
    if 'report' not in st.session_state and 'new_image_data' not in st.session_state:
        st.info("Awaiting image upload and style selection...")