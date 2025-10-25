"""
Python Bytecode Decompiler
Mengubah bytecode Python kembali ke kode sumber menggunakan analisis dis
"""

import dis
import marshal
import struct
import sys
from types import CodeType
from typing import List, Tuple, Optional, Any


class BytecodeDecompiler:
    """Decompiler untuk mengubah bytecode Python kembali ke kode"""
    
    def __init__(self, code_obj: CodeType):
        self.code = code_obj
        self.output = []
        self.functions = []
        self.module_code = []
        self.docstring = None
        self.processed_code_objects = set()
        
    def decompile(self) -> str:
        """Decompile code object menjadi Python source code"""
        self._decompile_code(self.code, 0)
        
        final_output = []
        
        if self.docstring:
            final_output.append(self.docstring)
            final_output.append("")
        
        if self.functions:
            formatted_functions = []
            for i, line in enumerate(self.functions):
                formatted_functions.append(line)
                if line and not line.strip().startswith('def') and not line.strip().startswith('return') and line.strip():
                    if i + 1 < len(self.functions) and self.functions[i + 1].strip().startswith('def'):
                        formatted_functions.append("")
            final_output.extend(formatted_functions)
        
        if self.module_code:
            if self.functions:
                final_output.append("")
            final_output.extend(self.module_code)
        
        return '\n'.join(final_output)
    
    def _clean_expression(self, expr: str) -> str:
        """Bersihkan expression dari parentheses yang tidak perlu"""
        if not isinstance(expr, str):
            return str(expr)
        
        expr = str(expr).strip()
        
        if expr.startswith('(') and expr.endswith(')'):
            if ',' in expr:
                return expr
            else:
                inner = expr[1:-1].strip()
                if inner and not inner.startswith(('(', ')')):
                    return inner
        
        return expr
    
    def _decompile_code(self, code_obj: CodeType, indent_level: int, is_nested=False):
        """Decompile sebuah code object"""
        if id(code_obj) in self.processed_code_objects:
            return
        self.processed_code_objects.add(id(code_obj))
        
        instructions = list(dis.get_instructions(code_obj))
        is_function = code_obj.co_name != '<module>'
        
        if is_function:
            args = self._get_function_args(code_obj)
            self._add_line(f"def {code_obj.co_name}({', '.join(args)}):", indent_level, is_function=True)
            indent_level += 1
            
            for const in code_obj.co_consts:
                if isinstance(const, CodeType) and const.co_name != '<module>':
                    self._decompile_code(const, indent_level, is_nested=True)
                    self._add_line("", indent_level, is_function=True)
        
        self._decompile_instructions(instructions, indent_level, code_obj, is_function=is_function)
        
        if not is_function:
            for const in code_obj.co_consts:
                if isinstance(const, CodeType) and const.co_name != '<module>':
                    self._add_line("", indent_level, is_function=True)
                    self._decompile_code(const, indent_level, is_nested=False)
    
    def _get_function_args(self, code_obj: CodeType) -> List[str]:
        """Ekstrak nama parameter fungsi"""
        argcount = code_obj.co_argcount
        varnames = code_obj.co_varnames
        return list(varnames[:argcount])
    
    def _decompile_instructions(self, instructions: List[dis.Instruction], indent_level: int, code_obj: CodeType, is_function=False):
        """Decompile daftar instruksi bytecode dengan tracking stack yang lebih akurat"""
        i = 0
        stack = []
        skip_code_objects = set()
        first_const_is_docstring = False
        
        if code_obj.co_consts and isinstance(code_obj.co_consts[0], str) and code_obj.co_name == '<module>':
            first_const_is_docstring = True
        
        for const in code_obj.co_consts:
            if isinstance(const, CodeType):
                skip_code_objects.add(id(const))
        
        while i < len(instructions):
            instr = instructions[i]
            
            if instr.opname == 'LOAD_CONST':
                if isinstance(instr.argval, CodeType):
                    stack.append(('<CODE_OBJECT>', instr.argval.co_name))
                else:
                    stack.append(repr(instr.argval))
                    
            elif instr.opname == 'LOAD_NAME' or instr.opname == 'LOAD_GLOBAL':
                stack.append(instr.argval)
            elif instr.opname == 'LOAD_FAST':
                stack.append(instr.argval)
            elif instr.opname == 'LOAD_DEREF':
                stack.append(instr.argval)
            elif instr.opname == 'LOAD_ATTR':
                if stack:
                    obj = stack.pop()
                    stack.append(f"{obj}.{instr.argval}")
            
            elif instr.opname == 'STORE_NAME' or instr.opname == 'STORE_FAST' or instr.opname == 'STORE_DEREF':
                if stack:
                    value = stack.pop()
                    if isinstance(value, tuple) and value[0] in ('<CODE_OBJECT>', '<FUNCTION>', '<CLOSURE_TUPLE>', '<CLOSURE>'):
                        pass
                    elif instr.argval == '__doc__' and first_const_is_docstring and not is_function:
                        self.docstring = value
                    else:
                        clean_value = self._clean_expression(value)
                        self._add_line(f"{instr.argval} = {clean_value}", indent_level, is_function=is_function)
            
            elif instr.opname == 'BUILD_TUPLE':
                count = instr.argval
                items = []
                for _ in range(count):
                    if stack:
                        items.insert(0, stack.pop())
                
                is_for_make_function = False
                if i + 1 < len(instructions):
                    next_instr = instructions[i + 1]
                    if next_instr.opname == 'MAKE_FUNCTION':
                        is_for_make_function = True
                    elif i + 2 < len(instructions):
                        next_next = instructions[i + 2]
                        if next_next.opname == 'MAKE_FUNCTION':
                            is_for_make_function = True
                
                if is_for_make_function:
                    stack.append(('<CLOSURE_TUPLE>', count))
                else:
                    if count == 1:
                        tuple_expr = f"({items[0]},)"
                    elif count == 0:
                        tuple_expr = "()"
                    else:
                        tuple_expr = f"({', '.join(str(item) for item in items)})"
                    stack.append(tuple_expr)
            
            elif instr.opname == 'LOAD_CLOSURE':
                stack.append(('<CLOSURE>', instr.argval))
            
            elif instr.opname == 'MAKE_CELL':
                pass
            
            elif instr.opname == 'MAKE_FUNCTION':
                if stack and isinstance(stack[-1], tuple) and stack[-1][0] == '<CLOSURE_TUPLE>':
                    stack.pop()
                if stack and isinstance(stack[-1], tuple) and stack[-1][0] == '<CODE_OBJECT>':
                    func_name = stack.pop()[1]
                    stack.append(('<FUNCTION>', func_name))
                elif stack:
                    stack.pop()
            
            elif instr.opname == 'BINARY_OP':
                if len(stack) >= 2:
                    right = stack.pop()
                    left = stack.pop()
                    op = instr.argrepr
                    stack.append(f"{left} {op} {right}")
                    
            elif instr.opname == 'BINARY_ADD':
                if len(stack) >= 2:
                    right = stack.pop()
                    left = stack.pop()
                    stack.append(f"{left} + {right}")
            elif instr.opname == 'BINARY_SUBTRACT':
                if len(stack) >= 2:
                    right = stack.pop()
                    left = stack.pop()
                    stack.append(f"{left} - {right}")
            elif instr.opname == 'BINARY_MULTIPLY':
                if len(stack) >= 2:
                    right = stack.pop()
                    left = stack.pop()
                    stack.append(f"{left} * {right}")
            elif instr.opname == 'BINARY_TRUE_DIVIDE':
                if len(stack) >= 2:
                    right = stack.pop()
                    left = stack.pop()
                    stack.append(f"{left} / {right}")
            
            elif instr.opname == 'COMPARE_OP':
                if len(stack) >= 2:
                    right = stack.pop()
                    left = stack.pop()
                    stack.append(f"{left} {instr.argval} {right}")
            
            elif instr.opname == 'CALL':
                argc = instr.argval if instr.argval else 0
                args = []
                for _ in range(argc):
                    if stack:
                        arg = stack.pop()
                        args.insert(0, self._clean_expression(arg))
                if stack:
                    func = stack.pop()
                    call = f"{func}({', '.join(str(a) for a in args)})"
                    stack.append(call)
                    
            elif instr.opname == 'CALL_FUNCTION':
                argc = instr.argval if instr.argval else 0
                args = []
                for _ in range(argc):
                    if stack:
                        arg = stack.pop()
                        args.insert(0, self._clean_expression(arg))
                if stack:
                    func = stack.pop()
                    call = f"{func}({', '.join(str(a) for a in args)})"
                    stack.append(call)

            elif instr.opname == 'PRECALL':
                pass
            
            elif instr.opname == 'RESUME':
                pass
            
            elif instr.opname == 'KW_NAMES':
                pass
            
            elif instr.opname == 'PUSH_NULL':
                stack.append('<NULL>')
            
            elif instr.opname == 'PRINT_EXPR':
                if stack:
                    expr = stack.pop()
                    clean_expr = self._clean_expression(expr)
                    self._add_line(f"print({clean_expr})", indent_level, is_function=is_function)
            elif instr.opname == 'RETURN_VALUE':
                if stack:
                    value = stack.pop()
                    if value != 'None':
                        self._add_line(f"return {value}", indent_level, is_function=is_function)
            
            elif instr.opname == 'POP_TOP':
                if stack:
                    expr = stack.pop()
                    if isinstance(expr, str) and '(' in expr and '<' not in expr:
                        if i + 1 < len(instructions):
                            next_instr = instructions[i + 1]
                            if next_instr.opname not in ['STORE_NAME', 'STORE_FAST', 'BINARY_OP', 
                                                          'BINARY_ADD', 'BINARY_SUBTRACT', 
                                                          'BUILD_TUPLE', 'COMPARE_OP']:
                                self._add_line(str(expr), indent_level, is_function=is_function)
                        else:
                            self._add_line(str(expr), indent_level, is_function=is_function)
            
            elif instr.opname.startswith('JUMP') or instr.opname.startswith('POP_JUMP'):
                pass  
            
            i += 1
        

        if code_obj.co_name != '<module>':
            recent_lines = self.functions[-10:] if len(self.functions) > 10 else self.functions
            has_body = any(line.strip() and not line.strip().startswith('def') 
                          for line in recent_lines)
            if not has_body:
                self._add_line("pass", indent_level, is_function=True)
    
    def _add_line(self, line: str, indent_level: int, is_function=False):
        """Tambahkan line dengan indentasi yang tepat"""
        if '<NULL>' in line:
            line = line.replace('<NULL>', '').replace('  ', ' ').strip()
        if line or line == "":
            indent = "    " * indent_level
            formatted_line = f"{indent}{line}" if line else ""
            
            if is_function:
                self.functions.append(formatted_line)
            else:
                self.module_code.append(formatted_line)


def read_pyc_file(filename: str) -> CodeType:
    """Membaca file .pyc dan return code object - mendukung berbagai format Python"""
    with open(filename, 'rb') as f:               
        magic = f.read(4)
        flags = f.read(4)
        
        field1 = f.read(4)
        field2 = f.read(4)
        
        try:
            code = marshal.load(f)
            return code
        except Exception as e:
            raise ValueError(f"Failed to unmarshal code object: {e}")


def decompile_pyc(filename: str) -> str:
    """Decompile file .pyc menjadi Python source code"""
    code_obj = read_pyc_file(filename)
    decompiler = BytecodeDecompiler(code_obj)
    return decompiler.decompile()


def analyze_bytecode(filename: str) -> str:
    """Analisis bytecode dengan detail menggunakan dis"""
    code_obj = read_pyc_file(filename)
    output = []
    output.append("=" * 60)
    output.append(f"Bytecode Analysis: {filename}")
    output.append("=" * 60)
    output.append(f"\nCode Object: {code_obj.co_name}")
    output.append(f"Arguments: {code_obj.co_argcount}")
    output.append(f"Variables: {code_obj.co_varnames}")
    output.append(f"Constants: {code_obj.co_consts}")
    output.append(f"\nDisassembly:")
    output.append("-" * 60)
    
    import io
    from contextlib import redirect_stdout
    
    f = io.StringIO()
    with redirect_stdout(f):
        dis.dis(code_obj)
    output.append(f.getvalue())
    
    return '\n'.join(output)