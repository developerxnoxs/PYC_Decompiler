"""Contoh file dengan operasi matematika"""

def arithmetic_operations(x, y):
    """Function dengan berbagai operasi aritmatika"""
    add = x + y
    sub = x - y
    mul = x * y
    div = x / y
    return add, sub, mul, div

def comparison_demo(a, b):
    """Function dengan operasi perbandingan"""
    is_equal = a == b
    is_greater = a > b
    is_less = a < b
    return is_equal, is_greater, is_less

# Test
result = arithmetic_operations(100, 25)
print(result)

comp_result = comparison_demo(50, 30)
print(comp_result)
