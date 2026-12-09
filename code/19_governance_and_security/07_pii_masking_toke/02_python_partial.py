# PII: Masking, Tokenization, Anonymization: Python: partial masking

def mask_email(email):
    name, domain = email.split("@")
    return name[0] + "***@" + domain

print(mask_email("ana.silva@example.com"))

# Output: a*@example.com
