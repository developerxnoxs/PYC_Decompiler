#!/usr/bin/env python3
"""
Demo Python Bytecode Decompiler
Mendemonstrasikan kemampuan alat decompiler
"""

import os
import sys
from pathlib import Path
from decompiler import decompile_pyc, analyze_bytecode


def print_header(title):
    """Print header yang menarik"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def print_section(title):
    """Print section header"""
    print(f"\n{'-' * 70}")
    print(f"  {title}")
    print(f"{'-' * 70}\n")


def demo_decompile(pyc_file, original_file):
    """Demo decompilasi file .pyc"""
    print_section(f"Decompiling: {pyc_file}")
    
    # Tampilkan kode asli
    print("📄 Kode Python Asli:")
    print("-" * 40)
    if original_file.exists():
        print(original_file.read_text())
    
    # Decompile
    print("\n🔧 Hasil Decompilasi dari Bytecode:")
    print("-" * 40)
    try:
        decompiled = decompile_pyc(str(pyc_file))
        print(decompiled)
        print("\n✅ Decompilasi berhasil!")
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_analyze(pyc_file):
    """Demo analisis bytecode"""
    print_section(f"Analyzing Bytecode: {pyc_file}")
    
    try:
        analysis = analyze_bytecode(str(pyc_file))
        # Hanya tampilkan bagian penting
        lines = analysis.split('\n')
        for i, line in enumerate(lines[:30]):  # Tampilkan 30 baris pertama
            print(line)
        
        if len(lines) > 30:
            print("\n... (output dipotong untuk demo) ...\n")
        
        print("\n✅ Analisis selesai!")
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main demo function"""
    print_header("🔍 Python Bytecode Decompiler - Demo")
    
    print("Alat ini mengubah bytecode Python (.pyc) kembali ke kode yang dapat dibaca.")
    print("Menggunakan C untuk parsing dan Python dis module untuk analisis.\n")
    
    # Pastikan ada file .pyc yang bisa di-demo
    pycache_dir = Path("examples/__pycache__")
    
    if not pycache_dir.exists():
        print("❌ Belum ada file .pyc. Membuat file .pyc dari contoh...")
        os.system("python -m py_compile examples/example1.py examples/example2.py examples/example3.py")
        print("✅ File .pyc dibuat!\n")
    
    # Demo 1: Decompile example1.py
    example1_pyc = list(pycache_dir.glob("example1*.pyc"))[0]
    example1_py = Path("examples/example1.py")
    demo_decompile(example1_pyc, example1_py)
    
    # Demo 2: Decompile example2.py
    example2_pyc = list(pycache_dir.glob("example2*.pyc"))[0]
    example2_py = Path("examples/example2.py")
    demo_decompile(example2_pyc, example2_py)
    
    # Demo 3: Analisis bytecode detail
    demo_analyze(example1_pyc)
    
    # Demo 4: Test C extension
    print_section("Testing C Extension Module")
    try:
        import pyc_parser
        info = pyc_parser.parse_pyc_file(str(example1_pyc))
        print(f"✅ C Extension berhasil dimuat!")
        print(f"\nInformasi file .pyc:")
        print(f"  Magic Number: 0x{info['magic_number']:08x}")
        print(f"  Timestamp: {info['timestamp']}")
        print(f"  File Size: {info['file_size']} bytes")
        print(f"  Filename: {info['filename']}")
    except ImportError as e:
        print(f"⚠️  C Extension tidak tersedia: {e}")
        print("   (Tidak masalah, decompiler tetap berfungsi tanpa C extension)")
    
    # Kesimpulan
    print_header("📝 Kesimpulan")
    print("✅ Decompiler dapat mengubah bytecode Python kembali ke kode")
    print("✅ Mendukung fungsi, operasi matematika, dan nested functions")
    print("✅ Menyediakan analisis bytecode detail dengan dis module")
    print("✅ C extension untuk parsing .pyc file header")
    print("\n💡 Keterbatasan:")
    print("   - Komentar asli tidak dapat dipulihkan")
    print("   - Beberapa nama variabel mungkin berbeda")
    print("   - Formatting asli tidak tersimpan dalam bytecode")
    print("\n🚀 Untuk menggunakan:")
    print("   python main.py <file.pyc>                # Decompile")
    print("   python main.py <file.pyc> --analyze      # Analisis")
    print("   python main.py <file.pyc> -o output.py   # Simpan ke file")
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
