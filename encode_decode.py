from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

# ===============================
# ENCODE FUNCTION
# ===============================
def encode_image(img_path, secret_message):
    img = Image.open(img_path)
    img = img.convert('RGB')  # ensure RGB format
    pixels = np.array(img, dtype=np.uint8)
    encoded = np.copy(pixels)
    
    binary_message = ''.join(format(ord(i), '08b') for i in secret_message) + '1111111111111110'
    index = 0

    for row in range(pixels.shape[0]):
        for col in range(pixels.shape[1]):
            for color in range(3):
                if index < len(binary_message):
                    encoded[row, col, color] = (pixels[row, col, color] & 254) | int(binary_message[index])
                    index += 1

    encoded_img = Image.fromarray(encoded)
    encoded_img.save("encoded.png")
    print(" Message encoded successfully in encoded.png")

# ===============================
# DECODE FUNCTION
# ===============================
def decode_image(encoded_path):
    img = Image.open(encoded_path)
    img = img.convert('RGB')
    pixels = np.array(img)
    binary_data = ""

    for row in pixels:
        for pixel in row:
            for color in pixel:
                binary_data += str(color & 1)

    message = ""
    for i in range(0, len(binary_data), 8):
        byte = binary_data[i:i + 8]
        if byte == '11111110':  # stop at delimiter
            break
        message += chr(int(byte, 2))

    print(" Decoded message:", message)
    return message

# ===============================
# IMAGE ANALYSIS FUNCTION
# ===============================
def show_analysis(cover_path, stego_path):
    cover = np.array(Image.open(cover_path).convert('RGB'))
    stego = np.array(Image.open(stego_path).convert('RGB'))

    diff = np.abs(cover.astype(int) - stego.astype(int))
    mse = np.mean((cover.astype(float) - stego.astype(float)) ** 2)
    psnr = 20 * np.log10(255 / np.sqrt(mse)) if mse != 0 else float('inf')

    fig, axs = plt.subplots(2, 2, figsize=(12, 8))

    axs[0, 0].imshow(cover)
    axs[0, 0].set_title("Original Cover Image")

    axs[0, 1].imshow(stego)
    axs[0, 1].set_title("Stego Image (Encoded)")

    axs[1, 0].imshow(diff * 50)  # amplified difference
    axs[1, 0].set_title("Difference Map (Amplified)")

    for i, color in enumerate(['r', 'g', 'b']):
        axs[1, 1].hist(cover[:, :, i].flatten(), bins=50, alpha=0.5, color=color, label=f'{color.upper()} Cover')
        axs[1, 1].hist(stego[:, :, i].flatten(), bins=50, alpha=0.3, linestyle='dashed', color=color, label=f'{color.upper()} Stego')

    axs[1, 1].set_title("RGB Histogram Comparison")
    axs[1, 1].legend()
    plt.suptitle(f"Steganography Analysis | PSNR: {psnr:.2f} dB", fontsize=14)
    plt.tight_layout()
    plt.show()

# ===============================
# MAIN EXECUTION
# ===============================
if __name__ == "__main__":
    secret_message = input("Enter your secret message: ")
    encode_image("cover.png", secret_message)
    decode_image("encoded.png")
    show_analysis("cover.png", "encoded.png")
