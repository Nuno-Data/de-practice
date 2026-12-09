# PII: Masking, Tokenization, Anonymization: Python: generalization

people = [{"age": 23, "postcode": "4050-123"}, {"age": 37, "postcode": "4100-321"}]
print([{"age_band": f"{p['age'] // 10 * 10}-{p['age'] // 10 * 10 + 9}", "area": p["postcode"][:2]} for p in people])

# Output: [{'age_band': '20-29', 'area': '40'}, {'age_band': '30-39', 'area': '41'}]
