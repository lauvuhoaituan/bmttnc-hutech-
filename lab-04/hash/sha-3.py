import hashlib

def calculate_sha3(text):
    return hashlib.sha3_256(text.encode("utf-8")).hexdigest()


if __name__ == "__main__":
    text = input("Nhap chuoi can bam: ")
    print("SHA-3 Hash:", calculate_sha3(text))
