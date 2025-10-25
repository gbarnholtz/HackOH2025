import streamlit as st
from ultralytics import YOLO
from PIL import Image

# -------------------------------
# Load YOLOv8 model
# -------------------------------
# Use your fine-tuned model if you trained it:
# model = YOLO("runs/detect/train/weights/best.pt")

# start by "streamlit run app.py"

# Or use base YOLOv8 for a quick test
model = YOLO("yolov8n.pt")  

# -------------------------------
# Streamlit UI
# -------------------------------
st.title("♻️ SmartBin @ Ohio State")
st.write("Upload a photo of your trash item and we'll tell you how to dispose of it!")

uploaded_file = st.file_uploader("Upload image", type=["jpg", "jpeg", "png"])

if uploaded_file:
    img = Image.open(uploaded_file)
    st.image(img, caption="Uploaded Image", use_container_width=True)

    # Run YOLOv8 detection
    results = model(img)

    # Map YOLO classes to categories
    recycle = {"plastic_bottle", "can", "cardboard"}
    compost = {"banana_peel", "food_waste"}

    st.subheader("Detected Items & Disposal Instructions:")
    for result in results:
        for box in result.boxes:
            cls_id = int(box.cls[0])
            label = model.names[cls_id]

            if label in recycle:
                st.success(f"{label}: ♻️ Recyclable")
            elif label in compost:
                st.info(f"{label}: 🌱 Compostable")
            else:
                st.warning(f"{label}: 🗑️ Trash")
