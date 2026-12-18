import hashlib

def calculate_md5(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()


if __name__ == "__main__":
    text = input("Nhap chuoi can bam: ")
    print("MD5 Hash:", calculate_md5(text))
