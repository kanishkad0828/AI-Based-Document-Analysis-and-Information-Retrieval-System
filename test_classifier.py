from ai_engine.classifier import classify_document


text = """

Name: Kanishka

Education:
B.Tech Cybersecurity

Skills:
Python
Machine Learning
Artificial Intelligence

Projects:
AI based intrusion detection system

"""


result = classify_document(text)


print(result)