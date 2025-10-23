import streamlit as st
from PIL import Image
import openai
import base64
import io

# --- Configuration ---
# This line tells the app to securely find the API key you 
# will store in Replit's "Secrets" tool.
try:
    openai.api_key = st.secrets["OPENAI_API_KEY"]
except:
    # This error will show up in your app if the secret key is missing
    st.error("OpenAI API key not found. Please add it to your Replit Secrets.")


# --- Helper Functions ---

# This function takes the uploaded image and converts it to a 
# text (base64) string that the AI can read.
def encode_image(image):
    # Convert PIL Image to bytes
    buffered = io.BytesIO()
    # Save the image in PNG format to the in-memory buffer
    image.save(buffered, format="PNG")
    # Encode the bytes to base64 and make it a regular text string
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

# This function sends the image and your prompt to the AI
def summarize_image(image_base64, prompt):
    try:
        # This is the call to the OpenAI API
        response = openai.chat.completions.create(
            model="gpt-4o",  # Using the "omni" model that can see images
            messages=[
                {
                    "role": "user",
                    "content": [
                        # First, send the text prompt
                        {"type": "text", "text": prompt},
                        # Second, send the image
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500  # Set a limit on how long the summary can be
        )
        # Return only the text part of the AI's response
        return response.choices[0].message.content
    except Exception as e:
        # If something goes wrong, show the error in the app
        return f"An error occurred: {e}"

# --- The Main App Interface ---

# Set the title that appears in the browser tab and at the top of the app
st.set_page_config(page_title="Document Summarizer")
st.title("📄 My AI Document Summarizer")
st.write("Upload a photo of a letter or document, and I'll summarize it for you.")

# This is the prompt that will be sent to the AI, along with the image.
# You can change this to tell the AI to act differently.
prompt_text = """
You are an expert administrative assistant for a caregiver.
A user has uploaded an image of a document. 
Please extract all text and provide a simple, 3-bullet-point summary.
Focus on these 3 things:
1.  **What is this?** (e.g., "A bill from XYZ", "An appointment reminder")
2.  **What action is needed?** (e.g., "Pay $50 by Nov 1st", "Confirm the appointment")
3.  **Any key dates or info?** (e.g., "Appointment is Oct 25th at 3 PM")

If you cannot read the document, just say so clearly.
"""

# Create the file uploader widget
uploaded_file = st.file_uploader("Upload a letter (PNG, JPG)...", type=["jpg", "png", "jpeg"])

# This "if" statement is the main part of the app.
# The code inside it only runs *after* a file has been uploaded.
if uploaded_file is not None:
    # Open the uploaded file as an image
    image = Image.open(uploaded_file)
    
    # Display the image on the app page
    st.image(image, caption="Your Uploaded Letter", use_column_width=True)
    
    # Create a button. The code below it only runs *after* the button is clicked.
    if st.button("Summarize This Document"):
        
        # Show a "loading" spinner while the AI is thinking
        with st.spinner("Reading and summarizing..."):
            
            # 1. Encode the image to base64
            base64_image = encode_image(image)
            
            # 2. Call the AI function
            summary = summarize_image(base64_image, prompt_text)
            
            # 3. Display the result
            st.subheader("Your AI Summary:")
            # st.markdown() tells Streamlit to render formatting like **bold** text
            st.markdown(summary)
