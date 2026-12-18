import math
import struct

def left_rotate(x, amount):
    x &= 0xFFFFFFFF
    return ((x << amount) | (x >> (32 - amount))) & 0xFFFFFFFF

def md5(message):
    # Cac hang so MD5
    shifts = [
        7, 12, 17, 22, 7, 12, 17, 22,
        7, 12, 17, 22, 7, 12, 17, 22,
        5, 9, 14, 20, 5, 9, 14, 20,
        5, 9, 14, 20, 5, 9, 14, 20,
        4, 11, 16, 23, 4, 11, 16, 23,
        4, 11, 16, 23, 4, 11, 16, 23,
        6, 10, 15, 21, 6, 10, 15, 21,
        6, 10, 15, 21, 6, 10, 15, 21
    ]

    K = [
        int(abs(math.sin(i + 1)) * (2 ** 32))
        for i in range(64)
    ]

    # Khoi tao cac gia tri MD5
    a0 = 0x67452301
    b0 = 0xEFCDAB89
    c0 = 0x98BADCFE
    d0 = 0x10325476

    # Chuyen chuoi thanh byte
    message = bytearray(message.encode("utf-8"))
    original_length = len(message) * 8

    # Them bit padding
    message.append(0x80)

    while len(message) % 64 != 56:
        message.append(0)

    message += struct.pack("<Q", original_length)

    # Xu ly tung khoi 512 bit
    for offset in range(0, len(message), 64):
        chunk = message[offset:offset + 64]
        M = struct.unpack("<16I", chunk)

        A, B, C, D = a0, b0, c0, d0

        for i in range(64):
            if i < 16:
                F = (B & C) | (~B & D)
                g = i
            elif i < 32:
                F = (D & B) | (~D & C)
                g = (5 * i + 1) % 16
            elif i < 48:
                F = B ^ C ^ D
                g = (3 * i + 5) % 16
            else:
                F = C ^ (B | ~D)
                g = (7 * i) % 16

            F = (F + A + K[i] + M[g]) & 0xFFFFFFFF

            A, D, C, B = (
                D,
                C,
                B,
                (B + left_rotate(F, shifts[i])) & 0xFFFFFFFF
            )

        a0 = (a0 + A) & 0xFFFFFFFF
        b0 = (b0 + B) & 0xFFFFFFFF
        c0 = (c0 + C) & 0xFFFFFFFF
        d0 = (d0 + D) & 0xFFFFFFFF

    return struct.pack("<4I", a0, b0, c0, d0).hex()


if __name__ == "__main__":
    text = input("Nhap chuoi can bam: ")
    print("MD5 Hash:", md5(text))
