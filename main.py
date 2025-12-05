import argparse
from stego_cli.stego import advanced_encode, advanced_decode
from stego_cli.utilities import info, compare

def main():
    # Create the top-level parser
    parser = argparse.ArgumentParser(description="Steganography Command Line Tool")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # --- 1. Encode Command ---
    # python main.py encode 'input/hills.bmp' -mesg 'input/Interstellar.txt' -mesg_from_path -out 'output/out.bmp' -seed 123 -bitsPerChannel 1
    parser_ae = subparsers.add_parser("encode", help="Encode into the LSB(s) of pseudo-random sequence of pixels")
    parser_ae.add_argument("path", help="Path to input image")
    # This ensures EITHER -mesg_string OR -mesg_file is provided, but not both.
    group = parser_ae.add_mutually_exclusive_group(required=True) 
    group.add_argument("-mesg_string", type=str, help="Message string to hide directly.")
    group.add_argument("-mesg_file", type=str, help="Path to text file containing message to hide.")
    parser_ae.add_argument("-out", type=str, default=None, help="Path location to save output image")
    parser_ae.add_argument("-seed", type=int, default=None, help="uint32 used as seed for encoding. Random seed will be generated if not provided.")
    parser_ae.add_argument("-bitsPerChannel", type=int, default=1, help="Number of bits encoded per channel per pixel. Default to 1, can be 1-8; note that 8 means all image bits will be used for encoding.")

    # --- 2. Decode Command ---
    # python main.py decode 'output/out.bmp' -out 'output/secret.txt' -seed 123 
    parser_ad = subparsers.add_parser("decode", help="Decode from LSB(s) of pseudo-random sequence of pixels")
    parser_ad.add_argument("path", help="Path to input image")
    parser_ad.add_argument("seed",type=int, help="uint32 used as seed for encoding.")
    parser_ad.add_argument("-out", type=str, default=None, help="Path location to save output text")

    # --- 3. Info Command ---
    # python main.py info 'input/hills.bmp'
    parser_info = subparsers.add_parser("info", help="Get information about an image, and how many bytes can be encoded into it")
    parser_info.add_argument("path", help="Path to input image")

    # --- 4. Compare Command ---
    # python main.py compare 'input/hills.bmp' 'output/out.bmp'
    parser_compare = subparsers.add_parser("compare", help="Compare the perceptual hashes of two images.")
    parser_compare.add_argument("path1", help="Path to first image")
    parser_compare.add_argument("path2", help="Path to second image")

    # Parse the arguments
    args = parser.parse_args()

    # Route to the correct function based on the command
    if args.command == "encode":
        advanced_encode(path=args.path,
                        mesg_string=args.mesg_string,
                        mesg_file=args.mesg_file,
                        output_path=args.out,
                        seed=args.seed,
                        bitsPerPixelChannel=args.bitsPerChannel)
        
    elif args.command == "decode":
        advanced_decode(path=args.path,
                        output_path=args.out,
                        seed=args.seed)
        
    elif args.command == "info":
        info(path=args.path)

    elif args.command == "compare":
        compare(path1=args.path1, 
                 path2=args.path2)

    else:
        # If no command is provided, print help
        parser.print_help()

if __name__ == "__main__":
    main()  