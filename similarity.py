import math
import numpy as np 
from embedding import get_embedding

def cosine_similarity(a, b):
    if len(a) != len(b):
        raise ValueError("Vectors must have the same dimensions")

    dot_product = sum(x * y for x, y in zip(a, b))

    magnitude_a = math.sqrt(sum(x ** 2 for x in a))
    magnitude_b = math.sqrt(sum(y ** 2 for y in b))

    if magnitude_a == 0 or magnitude_b == 0:
        raise ValueError("Cannot calculate for a zero vector")

    return dot_product / (magnitude_a * magnitude_b)

def cosine_similarity_np(a,b):
    v1 = np.array(a)
    v2 = np.array(b)
    return np.dot(v1,v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))



if __name__ == "__main__":
    text1 = "How many annual leave days do employees get?"
    text2 = "what is the vacation entitlement for staf members?"
    text1_vector = get_embedding(text1)
    text2_vector = get_embedding(text2)
    print(cosine_similarity_np(text1_vector, text2_vector))
