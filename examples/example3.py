"""Contoh file dengan nested functions"""

def outer_function(x):
    """Outer function"""
    
    def inner_function(y):
        """Inner function"""
        return x + y
    
    result = inner_function(10)
    return result

# Test
value = outer_function(5)
print(value)
