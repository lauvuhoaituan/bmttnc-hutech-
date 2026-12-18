import hashlib

def calculate_sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


if __name__ == "__main__":
    text = input("Nhap chuoi can bam: ")
    print("SHA-256 Hash:", calculate_sha256(text))
