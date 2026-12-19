def calculate_hamming_distance(hash_a: str, hash_b: str) -> int:
    differing_bits = int(hash_a, 16) ^ int(hash_b, 16)

    return bin(differing_bits).count("1")
