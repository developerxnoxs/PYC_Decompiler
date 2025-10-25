"""
Setup script untuk compile C extension module
"""

from setuptools import setup, Extension

pyc_parser_module = Extension(
    'pyc_parser',
    sources=['pyc_parser.c'],
)

setup(
    name='python-bytecode-decompiler',
    version='1.0',
    description='Python Bytecode Decompiler dengan C extension',
    ext_modules=[pyc_parser_module],
    py_modules=['decompiler', 'main'],
    entry_points={
        'console_scripts': [
            'pydecompile=main:main',
        ],
    },
)
