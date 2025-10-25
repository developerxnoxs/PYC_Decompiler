#!/usr/bin/env python3
"""
Python Bytecode Decompiler - CLI Interface
Command-line tool untuk decompile file .pyc
"""

import sys
import argparse
from pathlib import Path
from decompiler import decompile_pyc, analyze_bytecode


def main():
    parser = argparse.ArgumentParser(
        description='Python Bytecode Decompiler - Mengubah .pyc kembali ke kode Python',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s input.pyc                    # Decompile dan tampilkan ke stdout
  %(prog)s input.pyc -o output.py       # Decompile dan simpan ke file
  %(prog)s input.pyc --analyze          # Tampilkan analisis bytecode detail
  %(prog)s input.pyc -a -o analysis.txt # Simpan analisis ke file
        """
    )
    
    parser.add_argument('input_file', 
                       help='File .pyc yang akan di-decompile')
    parser.add_argument('-o', '--output',
                       help='File output (default: tampilkan ke stdout)')
    parser.add_argument('-a', '--analyze',
                       action='store_true',
                       help='Tampilkan analisis bytecode detail')
    parser.add_argument('-v', '--verbose',
                       action='store_true',
                       help='Mode verbose')
    
    args = parser.parse_args()
    
    # Validasi input file
    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"Error: File tidak ditemukan: {args.input_file}", file=sys.stderr)
        return 1
    
    if not input_path.suffix == '.pyc':
        print(f"Warning: File bukan .pyc file: {args.input_file}", file=sys.stderr)
    
    try:
        if args.verbose:
            print(f"Reading bytecode dari: {args.input_file}", file=sys.stderr)
        
        # Pilih mode: analyze atau decompile
        if args.analyze:
            result = analyze_bytecode(args.input_file)
        else:
            result = decompile_pyc(args.input_file)
        
        # Output hasil
        if args.output:
            output_path = Path(args.output)
            output_path.write_text(result)
            print(f"✓ Berhasil disimpan ke: {args.output}")
            if args.verbose:
                print(f"  Total baris: {len(result.splitlines())}")
        else:
            print(result)
        
        return 0
        
    except Exception as e:
        print(f"Error saat memproses file: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
