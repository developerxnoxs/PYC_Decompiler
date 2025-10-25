"""Contoh file Python sederhana untuk testing decompiler"""

def greet(name):
    """Function untuk menyapa"""
    message = "Hello, " + name
    return message

def calculate(x, y):
    """Function untuk kalkulasi"""
    result = x + y
    return result

def main():
    """Main function"""
    name = "World"
    greeting = greet(name)
    print(greeting)
    
    a = 10
    b = 20
    total = calculate(a, b)
    print(total)

if __name__ == "__main__":
    main()
