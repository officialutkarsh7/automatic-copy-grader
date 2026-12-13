import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageOps

def perform_ocr(image_path):
    with Image.open(image_path) as image:
        gray = np.asarray(ImageOps.exif_transpose(image).convert("L"))
    gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
    if gray.shape[1] < 1400:
        scale = 1400 / gray.shape[1]
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    text = pytesseract.image_to_string(gray, lang="eng", config="--psm 3", timeout=60).strip()
    if not text:
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        text = pytesseract.image_to_string(binary, lang="eng", config="--psm 6", timeout=60).strip()
    return text
