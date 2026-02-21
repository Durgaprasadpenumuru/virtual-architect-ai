# 🛋️ Virtual Interior Design Consultant 

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-Framework-red.svg)
![Groq](https://img.shields.io/badge/Groq-Llama_4_Vision-orange.svg)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Stable_Diffusion_XL-yellow.svg)

> **An autonomous, serverless AI pipeline that uses multimodal tool chaining to dynamically analyze and reimagine physical spaces.**

## 📖 Overview
This project showcases an advanced implementation of **AI Tool Chaining**—where the output of a Vision Language Model (VLM) is programmatically engineered to become the direct instruction set for an image generation model. 

Designed to be domain-agnostic, the underlying architecture demonstrates how computer vision and natural language processing can be combined to automate complex reasoning and rendering tasks without local compute limitations.



## 🏗️ System Architecture
1. **Frontend Interface:** A lightweight, reactive web application built with Streamlit.
2. **Vision & Prompt Engineering:** Integrates the Groq API running Meta’s `Llama-4-Scout-17b-Vision`. The model acts as an autonomous agent—analyzing the structural geometry of user-uploaded photos (windows, lighting, layout) and drafting a highly specific conditional text prompt.
3. **Image Generation:** The pipeline routes the engineered prompt directly into Hugging Face’s Serverless Inference API (Router). `Stable Diffusion XL` interprets the prompt to render a high-fidelity, photorealistic redesign entirely in the cloud.

## 🚀 Technical Highlights
* **Multimodal Integration:** Seamlessly bridges Vision Language Models (VLMs) with generative AI tools.
* **Bulletproof Data Extraction:** Implements robust Python regex and fallback logic to handle variable LLM output formats and extract clean command instructions.
* **Serverless Scale:** Utilizes modern inference routing and fine-grained API authentication to deliver high-end AI processing on lightweight hardware.

## 💻 Tech Stack
* **Language:** Python
* **Frontend:** Streamlit
* **APIs & Models:** Groq (Llama 4 Vision), Hugging Face (Stable Diffusion XL)
* **Libraries:** `requests`, `base64`, `re`, `python-dotenv`

## 🛠️ Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/virtual-architect-ai.git
   cd virtual-architect-ai
   ```
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Create a .env file in the root directory and add your API keys:**
   ```bash
   GROQ_API_KEY=your_groq_api_key_here
   HF_API_KEY=your_huggingface_fine_grained_token_here
   ```
4. **Run the application**
   ```bash
   streamlit run app.py
   ```
📬
Created by Durga Prasad – AI Developer & Software Engineer passionate about building scalable, multimodal AI solutions.
