# Compression and Serialization: Precision lost in transit

big = 2**53 + 1
print(big, int(float(big)), big == int(float(big)))

# Output: 9007199254740993 9007199254740992 False
