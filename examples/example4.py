"""Contoh file dengan single-element tuple"""

def return_single_tuple():
    """Function yang return single-element tuple"""
    return (42,)

def return_multi_tuple():
    """Function yang return multi-element tuple"""
    return (1, 2, 3)

# Test
single = return_single_tuple()
print(single)
print(type(single))

multi = return_multi_tuple()
print(multi)
