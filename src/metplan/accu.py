import numpy as np
import pandas as pd
import xarray as xr
from xarray import DataArray


def daily_to_record_acc(da: DataArray) -> DataArray:
    """Convert daily-reset running totals to per-step amounts.

    00:00 is treated as the end of the previous day. The first step after
    midnight is taken as-is; every other step is the difference from the
    previous step.

    Parameters
    ----------
    da : DataArray
        Accumulated variable with a sorted `time` coordinate.

    Returns
    -------
    DataArray
        Per-step values, with the same time coordinate and chunking as `da`.
    """

    # Get the time coordinate data
    time = da["time"]

    # Adjust time where it is exactly 00:00:00 to the previous day
    # (used only to work out which day each step belongs to; da's time is unchanged)
    is_midnight = time == time.dt.floor("D")
    adjusted = time.where(~is_midnight, time - np.timedelta64(1, "s"))

    # Work out the first step of the day
    day = adjusted.dt.floor("D")
    first_of_day = day != day.shift(time=1)

    # Subtract previous step
    da_diff = da - da.shift(time=1)

    # First step of the day as-is, otherwise the difference from the previous step
    da_out = xr.where(first_of_day, da, da_diff, keep_attrs=True)
    da_out.attrs["units"] = f"{da.attrs['units']} hr**-1"

    # Renamed due to floor renaming adjusted name as floor
    da_out = da_out.rename(da.name)
    return da_out
