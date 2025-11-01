#!/usr/bin/env python3
import argparse
import sys
import cv2
import zxingcpp

def decode_maxicode_image(path: str):
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Cannot read image: {path}")

    # Try single read first (fast path)
    try:
        result = zxingcpp.read_barcode(img)
        if result is not None and result.format == zxingcpp.BarcodeFormat.MAXICODE:
            return [result]
    except Exception:
        pass

    # Fallback: scan for all barcodes and filter MaxiCode
    results = zxingcpp.read_barcodes(img)
    maxi_results = [r for r in results if r.format == zxingcpp.BarcodeFormat.MAXICODE]
    return maxi_results

def main():
    ap = argparse.ArgumentParser(description="Decode MaxiCode from an image using zxing-cpp")
    ap.add_argument("image", help="Path to input image (PNG/JPG)")
    ap.add_argument("--quiet", action="store_true", help="Only print decoded payloads")
    args = ap.parse_args()

    try:
        maxi_results = decode_maxicode_image(args.image)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(2)

    if not maxi_results:
        if not args.quiet:
            print("No MaxiCode found.")
        sys.exit(1)

    for i, r in enumerate(maxi_results, 1):
        if not args.quiet:
            print(f"[{i}] Format: {r.format.name}")
            if r.position:
                pts = [(p.x, p.y) for p in r.position]
                print(f"    Position: {pts}")
        print(r.text)

if __name__ == "__main__":
    main()