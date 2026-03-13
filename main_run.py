
import sys
from opticallyshallowdeep.run_L2R import run


file_L2R = '/Volumes/DATA/Sentinel-2/Raleigh/2025-08-03/S2A_MSI_2025_08_03_14_48_11_21UWT_L2R_GEE_2025-08-03.nc'
folder_out = '/Volumes/DATA/Sentinel-2/Raleigh/2025-08-03/output-osw'
run(folder_out, file_L2R, to_log=False)









