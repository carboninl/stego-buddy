# Stego-Buddy

Stego-Buddy is a small Python command-line tool for hiding UTF-8 text inside an
image. It stores the payload in the least-significant bits of RGB channels and
uses a seeded, pseudo-random pixel order. The same seed is required to recover
the message.

> [!IMPORTANT]
> Stego-Buddy is an educational steganography project, not an encryption tool.
> The seed obscures pixel placement but does not provide cryptographic security.

## Features

- Encode a literal message or the contents of a text file.
- Decode to the terminal or a text file.
- Choose from 1-8 bits per color channel (lower values alter the image less).
- Estimate the payload capacity of an image.
- Compare two images using perceptual hashes.

## Requirements

- Python 3.10 or newer
- [Pillow](https://python-pillow.org/)
- [NumPy](https://numpy.org/)
- [tqdm](https://tqdm.github.io/)
- [ImageHash](https://github.com/JohannesBuchner/imagehash)

Create and activate a virtual environment, then install the runtime packages:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install Pillow numpy tqdm ImageHash
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

The checked-in `requirements.txt` is a Windows Conda environment export used by
the accompanying notebook. It can be recreated with Conda, but the four-package
installation above is the simplest way to run the CLI.

## Quick start

Encode a message and provide your own reproducible seed:

```powershell
python main.py encode input/hills.bmp `
  -mesg_string "Meet at the observatory at 9." `
  -out output/secret.bmp `
  -seed 12345
```

Decode it with the same seed:

```powershell
python main.py decode output/secret.bmp 12345
```

If `-seed` is omitted while encoding, Stego-Buddy prints a randomly generated
seed. Save it: the message cannot be decoded correctly without it.

## Commands

### Encode

```text
python main.py encode IMAGE (-mesg_string TEXT | -mesg_file FILE)
                           [-out IMAGE] [-seed INTEGER]
                           [-bitsPerChannel 1-8]
```

Examples:

```powershell
# Hide a text file using one bit per channel
python main.py encode input/hills.bmp -mesg_file input/Interstellar.txt `
  -out output/interstellar.bmp -seed 8675309 -bitsPerChannel 1

# Let Stego-Buddy generate and print the seed
python main.py encode input/mushroom.bmp -mesg_string "hello" `
  -out output/hello.bmp
```

When no output path is supplied, the encoded image is written to
`output/out.bmp`. If the payload does not fit at the requested bit depth, the
encoder automatically increases the number of bits per channel, up to eight.

### Decode

The seed is a positional argument, not an option:

```text
python main.py decode IMAGE SEED [-out TEXT_FILE]
```

```powershell
# Print the recovered message
python main.py decode output/interstellar.bmp 8675309

# Save it to a file
python main.py decode output/interstellar.bmp 8675309 `
  -out output/interstellar.txt
```

### Inspect capacity

```powershell
python main.py info input/hills.bmp
```

This reports the image dimensions, pixel count, and approximate maximum message
size for each bit depth. Actual usable capacity is slightly lower because the
image also stores a small header.

### Compare images

```powershell
python main.py compare input/hills.bmp output/interstellar.bmp
```

This prints both perceptual hashes and whether they are identical. An identical
perceptual hash means the images are visually similar according to that hash; it
does not mean their bytes or pixels are identical.

Run `python main.py --help` or `python main.py COMMAND --help` for built-in help.

## How it works

1. The image is converted to RGB and its pixel positions are shuffled using the
   supplied seed.
2. A 32-bit header records the UTF-8 payload length and bit depth.
3. Payload bytes are XORed with a deterministic byte stream generated from the
   same seed.
4. The resulting bits are written into the low-order bits of RGB channels in
   the shuffled pixel order.
5. Decoding repeats that sequence to read the header and reconstruct the text.

## Practical guidance

- Use a lossless output format such as BMP or PNG. JPEG compression can alter
  the embedded bits and destroy the payload.
- Keep the seed with the encoded image, but share it separately if secrecy
  matters.
- Prefer one bit per channel when capacity permits. Higher values produce larger
  pixel changes and make the hidden data easier to notice.
- Encoding converts the carrier to RGB, so transparency and non-RGB image modes
  are not preserved.
- The payload must be valid UTF-8 text; arbitrary binary files are not currently
  supported.
- A wrong seed or damaged image may produce an error rather than a readable
  message.

## Project layout

```text
main.py                 CLI argument parsing and command dispatch
stego_cli/stego.py      Encoding and decoding implementation
stego_cli/utilities.py  Capacity and perceptual-hash utilities
input/                  Sample carrier images and text payloads
output/                 Generated files (ignored by Git)
static/                 Images used by the exploratory notebook
notebook.ipynb          Experiments and implementation exploration
```

## Troubleshooting

### `ModuleNotFoundError` for `PIL`, `numpy`, `tqdm`, or `imagehash`

Activate the virtual environment and repeat the runtime-package installation
from [Requirements](#requirements).

### The decoded output is corrupt or decoding fails

Confirm that the numeric seed exactly matches the one printed during encoding
and that the encoded image has not been resized, recompressed, or edited.

### The output directory does not exist

Create it before encoding or decoding:

```powershell
New-Item -ItemType Directory -Force output
```

### No image viewer is available

The encoder attempts to open the finished image with the operating system's
default viewer. In a headless environment that preview may fail even though the
output file was saved successfully.
