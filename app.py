import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO
from ultralytics import YOLO
import os

# -------------------------------
# Roboflow API Settings
# -------------------------------
API_KEY = "cIn1w7HuP3Ow7phE94aF"  # replace with your Roboflow private API key
ROBOS_URLS = {
    "trashclass": "https://detect.roboflow.com/trashclass-zuu3r/1",
    "wastebasket": "https://detect.roboflow.com/wastebasket_trash_detecation/1"
}

# -------------------------------
# Load YOLOv8n model
# -------------------------------
yolo_model = YOLO("yolov8n.pt")

# -------------------------------
# Non-disposable / filtered items
# -------------------------------
non_disposable_items = [
    "person", "bird", "cat", "dog", "horse", "sheep", "cow",
    "elephant", "bear", "zebra", "giraffe", "pet", "people",
    "bicycle", "car", "motorcycle", "airplane", "bus",
    "train", "truck", "boat",
    "bench", "chair", "couch", "potted plant", "bed", "dining table",
    "toilet", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
    "skis", "snowboard", "sports ball", "kite", "baseball bat",
    "baseball glove", "skateboard", "surfboard", "tennis racket"
]

# -------------------------------
# Hardcoded disposal instructions
# -------------------------------
disposal_instructions = {
    # Plastics
    "bottle": ["Recycle: plastic bottles and jugs, rinse and reattach lid."],
    "bottled-drinks": ["Recycle: beverage bottles, rinse and reattach lid."],
    "plastic-bottles": ["Recycle: plastic bottles and jugs, rinse and reattach lid."],
    "plasticbottle": ["Recycle: plastic bottles and jugs, rinse and reattach lid."],
    "tetrapack": ["Recycle: aseptic cartons like soy milk or juice boxes, rinse if possible."],
    "LDPE": ["Recycle if accepted by your local program; otherwise trash."],
    "plastic_cup": ["Trash: plastic cups are not accepted in recycling."],
    "cup": [
        "If plastic, throw away.",
        "If paper and clean, recycle.",
        "If paper and dirty, compost.",
        "If glass, recycle."
    ],
    "plastic tubs": ["Recycle: yogurt containers, butter tubs, rinse and reattach lid."],
    "food containers": ["Recycle if plastic tubs, otherwise trash if Styrofoam or contaminated."],

    # Paper and Cardboard
    "Box": ["Recycle: corrugated cardboard boxes, flatten first."],
    "CARDBOARD": ["Recycle: corrugated cardboard boxes, flatten first."],
    "paper": ["Recycle if clean; compost if contaminated with food/grease."],
    "PAPER": ["Recycle if clean; compost if contaminated with food/grease."],
    "pizza": ["If unsoiled, recycle.", "If soiled with food/cheese, compost."],
    "junk mail": ["Recycle: office paper, printer paper, junk mail."],
    "magazines": ["Recycle: magazines, remove non-paper inserts."],
    "newspapers": ["Recycle: newspapers."],
    "manila folders": ["Recycle: manila folders, remove metal clips if possible."],
    "brown paper bags": ["Recycle: paper bags if clean."],
    "Post-it notes": ["Recycle: paper notes, small quantities."],

    # Glass
    "glass": ["Recycle: bottles and jars only; no heat-resistant, chemically contaminated, or broken glass."],
    "wine glass": ["Trash: heat-resistant or drinking glasses are not recyclable."],

    # Metal
    "CAN": ["Recycle: aluminum or tin/steel cans, rinse first."],
    "Can": ["Recycle: aluminum or tin/steel cans, rinse first."],
    "can": ["Recycle: aluminum or tin/steel cans, rinse first."],
    "canned-drinks": ["Recycle: aluminum or tin/steel cans, rinse first."],
    "metal": ["Recycle: aluminum or tin/steel cans, rinse first."],

    # Trash / general waste
    "bin": ["Trash: standard trash bins."],
    "Trash-Can": ["Trash: standard trash bins."],
    "trashcan": ["Trash: standard trash bins."],
    "trash": ["Trash: standard trash bins."],
    "wastebin": ["Trash: standard trash bins."],
    "white bag": ["Trash: standard trash bags."],
    "fake bag": ["Trash: plastic bags not accepted in recycling."],
    "green bag": ["Trash: plastic bags not accepted in recycling."],
    "litter-bins": ["Trash: standard trash bins."],
    "Tempat-sampah": ["Trash: standard trash bins."],
    "wastebasket": ["Trash: standard trash bins."],

    # Compost / biodegradable
    "BIODEGRADABLE": ["Compost: biodegradable items like food scraps."],
    "biodegradable": ["Compost: biodegradable items like food scraps."],
    "banana": ["Compost: fruit waste."],
    "apple": ["Compost: fruit waste."],
    "orange": ["Compost: fruit waste."],
    "broccoli": ["Compost: vegetable waste."],
    "carrot": ["Compost: vegetable waste."],
    "sandwich": ["Compost: food waste."],
    "hot dog": ["Compost: food waste."],
    "donut": ["Compost: food waste."],
    "cake": ["Compost: food waste."],

    # Other kitchen items
    "fork": ["Trash: plastic cutlery not accepted in recycling."],
    "knife": ["Trash: plastic cutlery not accepted in recycling."],
    "spoon": ["Trash: plastic cutlery not accepted in recycling."],
    "bowl": ["Trash: disposable bowls, unless compostable."],

    # Electronics
    "laptop": ["Recycle electronics at the Ohio Drop Off Recycling Center 533 N Nelson Rd, Columbus, OH 43219 (614) 478-0808."],
    "cell phone": ["Recycle electronics at the Ohio Drop Off Recycling Center 533 N Nelson Rd, Columbus, OH 43219 (614) 478-0808."],
    "remote": ["Recycle electronics at the Ohio Drop Off Recycling Center 533 N Nelson Rd, Columbus, OH 43219 (614) 478-0808."],
    "tv": ["Recycle electronics at the Ohio Drop Off Recycling Center 533 N Nelson Rd, Columbus, OH 43219 (614) 478-0808."],
    "keyboard": ["Recycle electronics at the Ohio Drop Off Recycling Center 533 N Nelson Rd, Columbus, OH 43219 (614) 478-0808."],
    "mouse": ["Recycle electronics at the Ohio Drop Off Recycling Center 533 N Nelson Rd, Columbus, OH 43219 (614) 478-0808."]
}

# -------------------------------
# Picture mapping for bins
# -------------------------------
picture_map = {
    "Trash": "pictures/trash.png",
    "Compost": "pictures/compost.png",
    "Recycle: plastic": "pictures/Recycle plastic.png",
    "Recycle: glass": "pictures/recycle glass.png",
    "Recycle: metal": "pictures/recycle metal.png",
    "Recycle: paper": "pictures/recycle paper.png",
    "Recycle: electronics": "pictures/recycle electronics.png"
}

# -------------------------------
# Streamlit UI
# -------------------------------
st.title("♻️ SmartBin @ Ohio State")
st.write("Upload a photo of your trash item and we'll tell you how to dispose of it!")

uploaded_file = st.file_uploader("Upload image", type=["jpg", "jpeg", "png"])

if uploaded_file:
    img = Image.open(uploaded_file).convert("RGB")
    st.image(img, caption="Uploaded Image", use_container_width=True)

    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    st.subheader("Detected Items & Disposal Instructions:")

    all_predictions = []

    # Roboflow inference
    for url in ROBOS_URLS.values():
        buffered = BytesIO()
        img.save(buffered, format="JPEG")
        buffered.seek(0)
        response = requests.post(
            f"{url}?api_key={API_KEY}&confidence=0.3&overlap=0.5",
            files={"file": buffered}
        ).json()
        if "predictions" in response:
            for obj in response["predictions"]:
                all_predictions.append({
                    "x": obj["x"], "y": obj["y"],
                    "width": obj["width"], "height": obj["height"],
                    "label": obj["class"], "confidence": obj["confidence"]
                })

    # YOLOv8n inference
    yolo_results = yolo_model(img)
    for result in yolo_results:
        for box in result.boxes:
            cls_id = int(box.cls[0])
            label = yolo_model.names[cls_id]
            x_center = box.xywh[0][0].item()
            y_center = box.xywh[0][1].item()
            width = box.xywh[0][2].item()
            height = box.xywh[0][3].item()
            all_predictions.append({
                "x": x_center, "y": y_center,
                "width": width, "height": height,
                "label": label, "confidence": box.conf[0].item()
            })

    # Merge overlapping predictions
    IOU_THRESHOLD = 0.5
    def iou(box1, box2):
        x1_min, y1_min = box1['x'] - box1['width']/2, box1['y'] - box1['height']/2
        x1_max, y1_max = box1['x'] + box1['width']/2, box1['y'] + box1['height']/2
        x2_min, y2_min = box2['x'] - box2['width']/2, box2['y'] - box2['height']/2
        x2_max, y2_max = box2['x'] + box2['width']/2, box2['y'] + box2['height']/2
        inter_x = max(0, min(x1_max, x2_max) - max(x1_min, x2_min))
        inter_y = max(0, min(y1_max, y2_max) - max(y1_min, y2_min))
        inter_area = inter_x * inter_y
        area1 = box1['width'] * box1['height']
        area2 = box2['width'] * box2['height']
        union = area1 + area2 - inter_area
        return 0 if union == 0 else inter_area / union

    merged_predictions = []
    for pred in all_predictions:
        keep = True
        for m in merged_predictions:
            if iou(pred, m) > IOU_THRESHOLD:
                if pred['confidence'] > m['confidence']:
                    merged_predictions.remove(m)
                else:
                    keep = False
        if keep:
            merged_predictions.append(pred)

    # Draw boxes + show disposal info
    colors = {"Trash": "red", "Recycle": "green", "Compost": "brown", "Unknown": "blue"}

    for obj in merged_predictions:
        label = obj['label'].lower()
        if label in non_disposable_items:
            continue

        instructions = disposal_instructions.get(label.lower(), ["Check local disposal rules"])
        first = instructions[0].lower()

        # Determine category
        category = "Unknown"
        if "recycle" in first:
            category = "Recycle"
        elif "compost" in first:
            category = "Compost"
        elif "trash" in first:
            category = "Trash"

        color = colors.get(category, "blue")
        left, top = obj['x'] - obj['width']/2, obj['y'] - obj['height']/2
        right, bottom = obj['x'] + obj['width']/2, obj['y'] + obj['height']/2
        draw.rectangle([left, top, right, bottom], outline=color, width=3)
        draw.text((left, top - 15), f"{obj['label']}", fill=color, font=font)

        conf = obj['confidence'] * 100
        st.markdown(f"### Detected **{label}** ({conf:.1f}% confidence):")
        for instr in instructions:
            st.write(instr)

        # Image mapping logic
        matched_image = None
        if "recycle" in first:
            if any(word in first for word in ["electronic", "tv", "laptop", "keyboard", "mouse", "phone", "remote"]):
                matched_image = picture_map.get("Recycle: electronics")
            elif "plastic" in first:
                matched_image = picture_map.get("Recycle: plastic")
            elif "glass" in first:
                matched_image = picture_map.get("Recycle: glass")
            elif any(word in first for word in ["metal", "can", "tin", "aluminum", "steel"]):
                matched_image = picture_map.get("Recycle: metal")
            elif any(word in first for word in ["paper", "cardboard", "box"]):
                matched_image = picture_map.get("Recycle: paper")
            else:
                matched_image = picture_map.get("Recycle: plastic")
        elif "trash" in first:
            matched_image = picture_map.get("Trash")
        elif "compost" in first:
            matched_image = picture_map.get("Compost")

        if matched_image and os.path.exists(matched_image):
            st.image(matched_image, width=350)

        st.markdown("---")

    # Final annotated image + bins
    st.image(img, caption="Detected Items with Bounding Boxes", use_container_width=True)
    bins_path = "pictures/Bins.png"
    if os.path.exists(bins_path):
        st.markdown("### ♻️ OSU Bin Guide")
        st.image(bins_path, use_container_width=True)

    # -------------------------------
    # OSU Recycling Guide link
    # -------------------------------
    st.markdown("---")  # horizontal divider
    st.markdown(
        "🔗 **If you are unsure, please check the [OSU Recycle Guide](https://fod.osu.edu/sites/default/files/what_to_recycle_1.pdf)!**"
    )