# Azure Databricks: When Photon pays

base_hours, vm, dbu = 10, 4.0, 3.0
photon_dbu = dbu * 2
base = base_hours * (vm + dbu)
for speedup in (1.2, 1.5, 2.0):
    print(speedup, round(base_hours / speedup * (vm + photon_dbu), 1), base)

# Output: 1.2 83.3 70.0, 1.5 66.7 70.0, 2.0 50.0 70.0. Below a speedup of about 1.43 it costs more in this example.
