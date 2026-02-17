import os
import ollama
import numpy as np

ROLE_DIR = "backend/roles"

def load_roles():
    docs = {}
    for f in os.listdir(ROLE_DIR):
        with open(os.path.join(ROLE_DIR,f)) as file:
            docs[f] = file.read()
    return docs

def embed(text):
    return np.array(
        ollama.embeddings(
            model="nomic-embed-text",
            prompt=text
        )["embedding"]
    )

def detect_role(jd_text):
    roles = load_roles()
    jd_vec = embed(jd_text)

    best = None
    best_score = -1

    for name,doc in roles.items():
        sim = np.dot(jd_vec, embed(doc))
        if sim > best_score:
            best = name
            best_score = sim

    return best.replace(".txt","")
