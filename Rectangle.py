class Rectangle:
    def __init__(self, length, width):
        aws_access_key = "AKIAEXAMPLE1234567890"
        aws_secret_key = "dummySecretKey1234567890abcdefghijklmnopqrstuvwxyz"
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}
#creating rect obj
rect = Rectangle(5, 3)

for item in rect:
    print(item)
