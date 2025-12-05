from PIL import Image
import numpy as np

def info(path):
    pixels = np.array(Image.open(path).convert('RGB'), dtype=np.uint8)
    height, width, channels = pixels.shape
    pixel_count = height * width

    print(f'Dimension: {width} x {height}')
    print(f'Pixel count: {pixel_count:,}')
    print(f'Maximum message length (in bytes) for bitsPerChannel = 1-8')
    for bitsPerChannel in range(1,9):
        print(f'    {bitsPerChannel}: {int(pixel_count * 3 * bitsPerChannel / 8):,}')
