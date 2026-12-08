import pandas as pd
import xarray as xr
from xarray import DataArray


def daily_to_record_acc(da: DataArray) -> DataArray:
    '''Convert accumulation data resetting daily to accumulation resetting at each record.
    
    Assumptions
    -----------
    The input DataArray has a time coordinate and the time for each record represents 
    the end of the record period.
    
    The daily accumulation resets each day, so the first value of each day is the correct value for that time span. 
    For the other values, we need to take the difference with the previous value.
    
    The midnight value is the last of the previous day, while it is counted as part of the next day in xarray. 
    To deal with this correctly, we subtract a second to the time coordinate before any other operation. 
    Then add it back at the end.

    Parameters
    ----------
    da : DataArray
        DataArray with a "time" coordinate. Contains accumulation values, resetting daily.
    '''
    
    # Add new time coordinate that is shift by 1 second to deal with midnight values
    time2 = da["time"] - pd.Timedelta(seconds=1)
    da = da.assign_coords({"time2":time2})
    
    # Group by date and take the difference with the previous value
    gpd = da.groupby("time2.date")
    diff_da = gpd.map(lambda x: x.diff("time"))
    
    # Get the original values for the first value of each day
    index_first_daily_val = [ gpd.groups[key][0] for key in gpd.groups.keys()]
    first_values = da.isel(time=index_first_daily_val)
    
    # Concatenate all the values together
    diff_da = xr.concat(
        [
            first_values,
            diff_da,
        ],
        dim="time",
    )

    # Add one second to the time coordinate to restore the original time values
    diff_da = diff_da.reset_coords("time2", drop=True)
    da = da.reset_coords("time2", drop=True)

    # TODO: this is the only place where we assume the timestep is hourly. We should make this more general.
    diff_da.attrs["units"] = f"{diff_da.attrs['units']} hr**-1"

    # Sort along time
    diff_da = diff_da.sortby("time")
    
    return diff_da
