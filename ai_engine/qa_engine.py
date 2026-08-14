import re


def answer_question(document, question):

    document = document.lower()
    question = question.lower()


    keywords = {
        "contact": r"\+?\d[\d\s\-]{8,15}",
        "phone": r"\+?\d[\d\s\-]{8,15}",
        "mobile": r"\+?\d[\d\s\-]{8,15}",
        "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "linkedin": r"(https?://)?(www\.)?linkedin\.com/[^\s]+",
    }


    for key, pattern in keywords.items():

        if key in question:

            result = re.findall(pattern, document)

            if result:
                return result[0]


    # General keyword search
    for line in document.split("\n"):

        if any(word in line.lower() for word in question.split()):

            return line


    return "No answer found"