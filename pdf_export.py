from fpdf import FPDF


def create_quiz_pdf(quiz, filename="quiz_output.pdf"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Practice Quiz", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "", 12)
    for i, q in enumerate(quiz, start=1):
        question_text = f"{i}. ({q['difficulty']}) {q['question']}"
        pdf.multi_cell(0, 8, question_text)
        pdf.ln(2)

    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Answer Key", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "", 12)
    for i, q in enumerate(quiz, start=1):
        answer_text = f"{i}. {q['answer']}"
        pdf.multi_cell(0, 8, answer_text)
        pdf.ln(2)

    pdf.output(filename)
    return filename
