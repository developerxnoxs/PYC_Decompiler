# Python Bytecode Decompiler

Alat untuk mengubah bytecode Python (.pyc files) kembali ke kode Python yang dapat dibaca. Menggunakan kombinasi C untuk parsing dan Python dengan modul `dis` untuk analisis bytecode.

## Fitur

- ✅ Parser file .pyc menggunakan C
- ✅ Disassembly bytecode dengan modul `dis`
- ✅ Rekonstruksi kode Python dari bytecode
- ✅ Analisis bytecode detail
- ✅ Interface command-line yang mudah digunakan

## Instalasi

```bash
# Compile C extension module
python setup.py build_ext --inplace

# Atau install sebagai package
pip install -e .
```

## Cara Penggunaan

### 1. Compile file Python ke .pyc

```bash
python -m py_compile examples/example1.py
```

### 2. Decompile file .pyc

```bash
# Tampilkan hasil ke stdout
python main.py examples/__pycache__/example1.*.pyc

# Simpan ke file
python main.py examples/__pycache__/example1.*.pyc -o output.py

# Mode analisis detail
python main.py examples/__pycache__/example1.*.pyc --analyze

# Mode verbose
python main.py examples/__pycache__/example1.*.pyc -v
```

### 3. Menggunakan sebagai library

```python
from decompiler import decompile_pyc, analyze_bytecode

# Decompile
source_code = decompile_pyc('file.pyc')
print(source_code)

# Analisis bytecode
analysis = analyze_bytecode('file.pyc')
print(analysis)
```

## Contoh

```bash
# Compile contoh file
python -m py_compile examples/example1.py

# Decompile
python main.py examples/__pycache__/example1.*.pyc

# Output:
# def greet(name):
#     message = ('Hello, ' + name)
#     return message
# 
# def calculate(x, y):
#     result = (x + y)
#     return result
# ...
```

## Output Quality

Decompiler menghasilkan kode yang:
- ✅ **Fully executable** - Bisa langsung dijalankan tanpa error
- ✅ **Output identik** - Menghasilkan hasil yang sama persis dengan kode asli
- ✅ **Clean formatting** - Docstring di atas, functions terkelompok, module code di bawah
- ✅ **Proper structure** - Nested functions didefinisikan dalam urutan yang benar

## Keterbatasan

Bytecode Python tidak menyimpan:
- Komentar dalam kode asli
- Formatting dan whitespace asli  
- Beberapa nama variabel lokal
- Docstrings di dalam fungsi (hanya module docstring yang tersimpan)

Decompiler akan menghasilkan kode yang **fungsional** dan **executable**, tetapi mungkin tidak sama persis dengan kode asli dalam hal formatting.

## Struktur Project

```
.
├── main.py           # CLI interface
├── decompiler.py     # Decompiler engine
├── pyc_parser.c      # C extension untuk parsing .pyc
├── setup.py          # Build script
└── examples/         # Contoh file untuk testing
```

## Teknologi

- **Python 3.11+**: Runtime dan modul dis
- **C (Clang)**: Parser bytecode cepat
- **Python C API**: Bridge antara C dan Python
