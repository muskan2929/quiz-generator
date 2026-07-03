import re
import json
import os
import PyPDF2
from transformers import T5ForConditionalGeneration, T5Tokenizer

MODEL_NAME = "valhalla/t5-small-qg-hl"
tokenizer = T5Tokenizer.from_pretrained(MODEL_NAME)
model = T5ForConditionalGeneration.from_pretrained(MODEL_NAME)


def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def split_into_sentences(text):
    sentences = re.split(r'(?<=[.!?]) +', text)
    return [s.strip() for s in sentences if 40 < len(s) < 250]


def pick_answer_word(sentence):
    words = sentence.split()
    candidates = [w.strip(",.()") for w in words if len(w) > 5]
    return candidates[0] if candidates else words[-1]


def generate_question(context, answer):
    input_text = f"generate question: {context} answer: {answer}"
    inputs = tokenizer(input_text, return_tensors="pt")
    outputs = model.generate(**inputs, max_length=64)
    return tokenizer.decode(outputs[0], skip_special_tokens=True)


def score_difficulty(sentence):
    words = sentence.split()
    avg_word_len = sum(len(w) for w in words) / len(words) if words else 0
    length = len(words)
    score = length * 0.5 + avg_word_len * 2
    if score < 15:
        return "Easy"
    elif score < 25:
        return "Medium"
    else:
        return "Hard"


def generate_quiz(text, num_questions=5, difficulty_filter=None):
    sentences = split_into_sentences(text)
    quiz = []
    for sentence in sentences:
        difficulty = score_difficulty(sentence)
        if difficulty_filter and difficulty != difficulty_filter:
            continue
        answer = pick_answer_word(sentence)
        question = generate_question(sentence, answer)
        quiz.append({
            "question": question,
            "answer": answer,
            "difficulty": difficulty,
            "source_sentence": sentence
        })
        if len(quiz) >= num_questions:
            break
    return quiz


PROGRESS_FILE = "progress.json"


def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r") as f:
            return json.load(f)
    return {}


def save_progress(progress):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(progress, f, indent=2)


def record_result(question, was_correct):
    progress = load_progress()
    key = question.strip()
    if key not in progress:
        progress[key] = {"wrong_count": 0, "correct_count": 0}
    if was_correct:
        progress[key]["correct_count"] += 1
    else:
        progress[key]["wrong_count"] += 1
    save_progress(progress)


def prioritize_weak_questions(quiz):
    progress = load_progress()
    def weakness_score(item):
        stats = progress.get(item["question"].strip(), {"wrong_count": 0})
        return -stats["wrong_count"]
    return sorted(quiz, key=weakness_score)
