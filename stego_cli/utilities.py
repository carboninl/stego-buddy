from PIL import Image
import numpy as np
import imagehash

def info(path):
    pixels = np.array(Image.open(path).convert('RGB'), dtype=np.uint8)
    height, width, channels = pixels.shape
    pixel_count = height * width

    print(f'Dimension: {width} x {height}')
    print(f'Pixel count: {pixel_count:,}')
    print(f'Maximum message length (in bytes) for bitsPerChannel = 1-8')
    for bitsPerChannel in range(1,9):
        print(f'    {bitsPerChannel}: {int(pixel_count * 3 * bitsPerChannel / 8):,}')

def compare(path1, path2):
    phash1 = imagehash.phash(Image.open(path1))
    phash2 = imagehash.phash(Image.open(path2))

    if phash1 == phash2:
        print(f'Identical perceptual hashes!')
    else:
        print(f'Distinct perceptual hashes!')
    print(f'Perceptual hash of first image: {phash1}')
    print(f'Perceptual hash of second image: {phash2}')
    return
