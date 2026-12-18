import hashlib

def calculate_blake2(text):
    return hashlib.blake2b(
        text.encode("utf-8"),
        digest_size=64
    ).hexdigest()


if __name__ == "__main__":
    text = input("Nhap chuoi can bam: ")
    print("Blake2 Hash:", calculate_blake2(text))
