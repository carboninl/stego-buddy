from PIL import Image
import numpy as np
from tqdm import tqdm


def advanced_encode(path, mesg_string = None, mesg_file = None, output_path = None, seed = None, bitsPerPixelChannel = 1):
    mesg = ''
   
    if mesg_file is not None:
        with open(mesg_file, 'r', encoding='utf-8') as file:
            mesg = file.read()
    elif mesg_string is not None:
        mesg = mesg_string
    else:
        raise ValueError("No message or message file provided")

    mesg = mesg.encode('utf-8')
    
    # 1. open and reshape pixels array
    pixels = np.array(Image.open(path).convert('RGB'), dtype=np.uint8)
    height, width, channels = pixels.shape
    pixels = np.reshape(pixels, (height * width, 3))

    # 2. generate seed if not provided, this should be a random int32
    if seed is None:
        seed = np.random.default_rng().integers(0, np.iinfo(np.int32).max, dtype=np.int32)
    rng = np.random.default_rng(seed)
    
    # 3. generate shuffled array of pixel indices
    index = 0
    shuffled_indices = np.arange(width * height)
    rng.shuffle(shuffled_indices)

    # 4. create uint32 header
    header = np.uint32(len(mesg)) << 3

    #   while # bytes that we can support is less than message length, increase bitsPerPixelChanne;
    while height * width * 3 * bitsPerPixelChannel / 8 <= len(mesg):
        bitsPerPixelChannel += 1
        if bitsPerPixelChannel > 8:
             ValueError(f'Value bitsPerPixelChannel = {bitsPerPixelChannel} is too large, must be >0 and <=8')
    header = header | np.uint8(bitsPerPixelChannel - 1)

    # 5. encode header
    for i in range(11):
        # R channel
        pixels[shuffled_indices[index], 0] = pixels[shuffled_indices[index], 0] & 0xFE
        pixels[shuffled_indices[index], 0] = pixels[shuffled_indices[index], 0] | (header & 0x1)
        header = header >> 1
        
        # G channel
        pixels[shuffled_indices[index], 1] = pixels[shuffled_indices[index], 1] & 0xFE
        pixels[shuffled_indices[index], 1] = pixels[shuffled_indices[index], 1] | (header & 0x1)
        header = header >> 1

        # B channel
        if i == 10: # 33rd bit does not exist
            index += 1
            break
        pixels[shuffled_indices[index], 2] = pixels[shuffled_indices[index], 2] & 0xFE
        pixels[shuffled_indices[index], 2] = pixels[shuffled_indices[index], 2] | (header & 0x1)
        header = header >> 1
        index += 1

    # 6. generate whitening sequence/bytes, XOR it with the mesg bytes
    whitening_bytes = rng.integers(
        low=0,
        high=256,
        size=len(mesg),
        dtype=np.uint8
    ).tobytes()

    whitened_data = bytes(
        a ^ b for a, b in zip(mesg, whitening_bytes)
    )

    print(f'Encoding into image of dimension {width} x {height}')
    print(f'Seed: {seed}')
    print(f'Message length: {len(mesg)}')
    print(f'bitsPerChannel: {bitsPerPixelChannel}')

    # 7. encode the rest
    bit_stream = []
    byte_index = 0
    with tqdm(total=len(whitened_data), bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} bytes encoded") as pbar:

        while byte_index < len(whitened_data):
            
            # add next byte to the bit stream
            bit_stream.extend(list(format(whitened_data[byte_index], '08b')))

            # if this is the last byte, add some padding
            if byte_index == len(whitened_data) - 1:
                bit_stream += ('0' * 24)

            # if we have enough bits, encode into the next pixel
            while len(bit_stream) >= bitsPerPixelChannel * 3:
                for offset in range(bitsPerPixelChannel):
                    # R channel
                    pixels[shuffled_indices[index], 0] = pixels[shuffled_indices[index], 0] & ((0x01 << offset) ^ 0xFF)
                    pixels[shuffled_indices[index], 0] = pixels[shuffled_indices[index], 0] | (np.uint8(int(bit_stream.pop(0))) << offset)

                    # G channel
                    pixels[shuffled_indices[index], 1] = pixels[shuffled_indices[index], 1] & ((0x01 << offset) ^ 0xFF)
                    pixels[shuffled_indices[index], 1] = pixels[shuffled_indices[index], 1] | (np.uint8(int(bit_stream.pop(0))) << offset)

                    # B channel
                    pixels[shuffled_indices[index], 2] = pixels[shuffled_indices[index], 2] & ((0x01 << offset) ^ 0xFF)
                    pixels[shuffled_indices[index], 2] = pixels[shuffled_indices[index], 2] | (np.uint8(int(bit_stream.pop(0))) << offset)
                index += 1
            byte_index += 1
            pbar.update(1)
        
    pixels = np.reshape(pixels, (height, width, 3))
    new_img = Image.fromarray(pixels.astype(np.uint8))
    if output_path:
        new_img.save(output_path)
    else:
        new_img.save('out.bmp')
    new_img.show()
    return

def advanced_decode(path, seed, output_path = None):
    # 1. open and reshape pixels array
    pixels = np.array(Image.open(path).convert('RGB'), dtype=np.uint8)
    height, width, channels = pixels.shape
    pixels = np.reshape(pixels, (height * width, 3))

    # 2. create rng via provided seed
    rng = np.random.default_rng(np.uint32(seed))
    
    # 3. generate shuffled array of pixel indices
    index = 0
    shuffled_indices = np.arange(width * height)
    rng.shuffle(shuffled_indices)

    # 4. decode header
    header = np.uint32(0)

    for i in range(11):
        # extract R LSB
        header = header >> 1
        header = header | (np.uint32(pixels[shuffled_indices[index], 0] & 0x1) << 31)

        # extract G LSB
        header = header >> 1
        header = header | (np.uint32(pixels[shuffled_indices[index], 1] & 0x1) << 31)

        if i == 10: # the 11th pixel's blue LSB is not needed (it would be the 33rd bit)
            index += 1
            break
        
        # extract B 
        header = header >> 1
        header = header | (np.uint32(pixels[shuffled_indices[index], 2] & 0x1) << 31)
        index += 1

    mesg_length = header >> 3
    bitsPerPixelChannel = ((header << 29) >> 29) + 1

    # 5. generate whitening sequence/bytes, XOR it with the mesg bytes
    whitening_bytes = rng.integers(
        low=0,
        high=256,
        size=mesg_length,
        dtype=np.uint8
    ).tobytes()

    print(f'Decoding image of dimension {width} x {height}')
    print(f'Seed: {seed}')
    print(f'Message length: {mesg_length}')
    print(f'bitsPerChannel: {bitsPerPixelChannel}')


    # 6. decode the rest
    whitened_data = []
    current_byte = np.uint8(0)
    bit_count = 0
    with tqdm(total=mesg_length, bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} bytes decoded") as pbar:
        while len(whitened_data) < mesg_length:
            for offset in range(bitsPerPixelChannel):
                for channel in range(3):
                    # extract bit from R, G, B
                    current_byte = current_byte << 1
                    current_byte = current_byte | ((pixels[shuffled_indices[index], channel] >> offset) & 0x1)
                    bit_count += 1
                    
                    if bit_count == 8: #build a byte when possible
                        whitened_data.append(current_byte)
                        current_byte = np.uint8(0)
                        bit_count = 0
                        pbar.update(1)
            index += 1
    mesg = bytes(
        a ^ b for a, b in zip(whitened_data, whitening_bytes)
    ).decode('utf-8')

    if output_path:
        with open(output_path, 'w', encoding='utf-8') as file:
            file.write(mesg)
        print(f'Decoded message saved to {output_path}')
        return
    else:
        print(f'Decoded message: {mesg}')
        return