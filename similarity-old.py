import math


def cosine_similarity(a, b):
    if len(a) != len(b):
        raise ValueError("Vectors must have the same dimensions")

    dot_product = sum(x * y for x, y in zip(a, b))

    magnitude_a = math.sqrt(sum(x ** 2 for x in a))
    magnitude_b = math.sqrt(sum(y ** 2 for y in b))

    if magnitude_a == 0 or magnitude_b == 0:
        raise ValueError("Cannot calculate for a zero vector")

    return dot_product / (magnitude_a * magnitude_b)


v1 = [3, 4]
v2 = [6, 8]
print(cosine_similarity(v1, v2))
