from functools import lru_cache
from threading import Lock
from sentence_transformers import SentenceTransformer, util
from recog import perform_ocr

_model_lock = Lock()

@lru_cache(maxsize=1)
def get_model():
    return SentenceTransformer("all-MiniLM-L6-v2")

def chunks(text, model):
    tokens = model.tokenizer.encode(text, add_special_tokens=False)
    size = model.max_seq_length - 2
    return [model.tokenizer.decode(tokens[i:i+size], skip_special_tokens=True)
            for i in range(0, len(tokens), size)]

def calculate_similarity(text1, text2):
    with _model_lock:
        model = get_model()
        a = model.encode(chunks(text1, model), convert_to_tensor=True, normalize_embeddings=True)
        b = model.encode(chunks(text2, model), convert_to_tensor=True, normalize_embeddings=True)
        scores = util.cos_sim(a, b)
        score = (scores.max(dim=1).values.mean() + scores.max(dim=0).values.mean()).item() / 2
    return round(max(0.0, min(1.0, score)) * 100, 2)

def compare_texts(teacher_text, student_text):
    if not teacher_text.strip() or not student_text.strip():
        raise ValueError("No readable text in one or both documents.")
    return {"teacher_text": teacher_text, "student_text": student_text,
            "similarity_percentage": calculate_similarity(teacher_text, student_text)}

def process_images(original_image_path, student_image_path):
    return compare_texts(perform_ocr(original_image_path), perform_ocr(student_image_path))
