import pypdf


def extract_text_from_pdf(file_path):

    text = ""

    reader = pypdf.PdfReader(file_path)


    for page in reader.pages:

        text += page.extract_text()


    return text