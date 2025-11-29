
import sys
from opticallyshallowdeep.run_L2R import run


file_L2R = '/Volumes/DATA/Sentinel-2/Anegada/2025-01-18/S2B_MSI_2025_01_18_14_57_23_20QLF_L2R_GEE_2025-01-18.nc'
folder_out = '/Volumes/DATA/Sentinel-2/Anegada/2025-01-18/output-osw'
run(folder_out, file_L2R, to_log=True)









