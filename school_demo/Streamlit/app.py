import streamlit as st
from PIL import Image
import tensorflow as tf
import numpy as np

# Load the trained model
@st.cache_resource
def load_model():
    model = tf.keras.models.load_model('C:/Users/Gulfam/Desktop/Streamlit/saved_model.h5')
    return model

model = load_model()

# Function to preprocess the image
def preprocess_image(image):
    image = image.resize((256, 256))  # Resize the image to the input shape of your model
    image = np.array(image)  # Convert the image to numpy array
    if image.shape[-1] == 4:  # Remove alpha channel if it exists
        image = image[..., :3]
    image = image / 255.0  # Normalize the image
    image = np.expand_dims(image, axis=0)  # Add batch dimension
    return image

# Front-end title
st.title("Brain Tumor X-Ray Classification")
st.write("Upload a brain X-ray image, and the model will classify it as glioma_tumor, meningioma_tumor, normal, or pituitary_tumor.")

# Image upload section
uploaded_file = st.file_uploader("Choose an X-ray image...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Load and display the image
    image = Image.open(uploaded_file)
    st.image(image, caption='Uploaded X-ray.', use_column_width=True)
    
    st.write("Classifying the image...")
    processed_image = preprocess_image(image)
    
    # Make prediction
    pred = model.predict(processed_image)
    prediction = np.argmax(pred, axis=1)
    class_label = prediction[0]
    
    # Map class label to tumor type
    class_names = ["glioma_tumor", "meningioma_tumor", "normal", "pituitary_tumor"]
    st.write(f"### The model predicts: **{class_names[class_label]}**")
