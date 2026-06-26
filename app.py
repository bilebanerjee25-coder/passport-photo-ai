import streamlit as st
from rembg import remove
from PIL import Image, ImageOps
import io
import cv2
import numpy as np

# 1. Web App Configuration
st.set_page_config(page_title="AI Passport Photo Maker", page_icon="📸", layout="wide")

# 2. Premium Minimalist Custom CSS
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    .main-title {
        text-align: center;
        font-weight: 700;
        color: #1E293B;
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        margin-bottom: 5px;
    }
    .sub-title {
        text-align: center;
        color: #64748B;
        margin-bottom: 30px;
        font-size: 1.1em;
    }
    .custom-footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #F8FAFC;
        color: #475569;
        text-align: center;
        padding: 12px;
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        font-size: 14px;
        z-index: 100;
        border-top: 1px solid #E2E8F0;
    }
    .custom-footer span {
        color: #0F172A;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

# 3. UI Header
st.markdown("<h1 class='main-title'>Professional Passport Photo Generator</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-title'>Create studio-quality photos while preserving your original skin texture and facial features 100%.</p>", unsafe_allow_html=True)

# 4. Auto-Crop Function
def auto_crop_face(image):
    img_np = np.array(image.convert('RGB'))
    img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    
    if len(faces) == 0:
        return image
    
    x, y, w, h = faces[0]
    center_x = x + w // 2
    
    crop_w = int(w * 1.7) 
    crop_h = int(crop_w * (45 / 35))
    top_margin = int(h * 0.8) 
    
    y1 = max(0, y - top_margin)
    y2 = y1 + crop_h
    x1 = max(0, center_x - crop_w // 2)
    x2 = x1 + crop_w
    
    if y2 > image.height: y2 = image.height
    if x2 > image.width: x2 = image.width
    
    cropped_img = image.crop((int(x1), int(y1), int(x2), int(y2)))
    return cropped_img

# 5. Print-Ready Layout Function
def make_print_layout(passport_img, paper_size):
    if paper_size == "4R (4x6 inch)":
        canvas_w, canvas_h = 1200, 1800
        cols, rows = 2, 4 
        img_to_paste = passport_img.rotate(-90, expand=True)
    elif paper_size == "A4 Size":
        canvas_w, canvas_h = 2480, 3508
        cols, rows = 5, 6
        img_to_paste = passport_img

    canvas = Image.new("RGB", (canvas_w, canvas_h), "white")
    gap_x = (canvas_w - (cols * img_to_paste.width)) // (cols + 1)
    gap_y = (canvas_h - (rows * img_to_paste.height)) // (rows + 1)

    for r in range(rows):
        for c in range(cols):
            x = gap_x + c * (img_to_paste.width + gap_x)
            y = gap_y + r * (img_to_paste.height + gap_y)
            canvas.paste(img_to_paste, (x, y))

    return canvas

# 6. Main User Interface
uploaded_file = st.file_uploader("Upload your photo (JPG/PNG)", type=["jpg", "jpeg", "png"])

col1, col2 = st.columns(2)
with col1:
    bg_color_name = st.selectbox("Background Color", ["White", "Deep Sky Blue", "Studio Orange"])
with col2:
    paper_size = st.selectbox("Paper Size (For Print)", ["4R (4x6 inch)", "A4 Size"])

st.markdown("---")

if uploaded_file is not None:
    img_col, btn_col = st.columns([1, 2])
    
    with img_col:
        input_image = Image.open(uploaded_file)
        st.image(input_image, caption="Your Original Photo", use_column_width=True)

    with btn_col:
        st.write("### Ready to Process")
        st.write("Your photo is uploaded. Click the button below to generate a print-ready layout.")
        
        if st.button("Generate Passport Photo"):
            with st.spinner("Processing your photo..."):
                
                cropped_image = auto_crop_face(input_image)
                output_image = remove(cropped_image)
                
                if bg_color_name == "White":
                    color = (255, 255, 255, 255)
                elif bg_color_name == "Deep Sky Blue":
                    color = (0, 164, 239, 255)
                else:
                    color = (220, 110, 70, 255) 
                    
                bg_image = Image.new("RGBA", output_image.size, color)
                bg_image.paste(output_image, (0, 0), output_image)
                final_passport = bg_image.convert("RGB")
                
                final_passport = final_passport.resize((409, 527))
                final_passport = ImageOps.expand(final_passport, border=2, fill='gray')
                
                print_ready_image = make_print_layout(final_passport, paper_size)
                
                st.success("Your studio-quality layout is ready!")
                st.image(print_ready_image, caption=f"Print Layout: {paper_size}", use_column_width=True)
                
                buf = io.BytesIO()
                print_ready_image.save(buf, format="JPEG", quality=100)
                byte_im = buf.getvalue()
                
                st.download_button(
                    label="Download High-Quality Photo",
                    data=byte_im,
                    file_name="passport_print.jpg",
                    mime="image/jpeg"
                )

# 7. Custom Footer
st.markdown('<div class="custom-footer">Made by <span>Somnath Banerjee</span></div>', unsafe_allow_html=True)