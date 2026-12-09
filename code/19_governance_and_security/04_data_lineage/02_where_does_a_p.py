# Data Lineage: Where does a personal column flow

col_edges = {"crm.email": ["stg.customer_email"], "stg.customer_email": ["mart.customer_contact", "ml.features_hash"], "mart.customer_contact": ["export.partner_file"]}

def flows(c):
    return [x for n in col_edges.get(c, []) for x in [n] + flows(n)]

print(flows("crm.email"))

# Output: ['stg.customer_email', 'mart.customer_contact', 'export.partner_file', 'ml.features_hash']. The partner export also needs erasure handling.
