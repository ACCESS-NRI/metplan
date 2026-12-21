import numpy as np
import pandas as pd
import pytest
import xarray as xr

from metplan.accu import daily_to_record_acc


class TestDailyToRecordAcc:
    """Test cases for daily_to_record_acc function."""

    @pytest.fixture
    def overlap_day_data(self):
        """Create simple hourly data that overlaps into the next day, accumulating over the day.
        Rainfall increasing by an increasing amount every hour"""
        time = pd.date_range("2024-01-01T20:00:00", periods=9, freq="h")
        # Simulate daily accumulation
        data = xr.DataArray(
            [0,1,3,6,10,15,21,28,36],
            coords={"time": time},
            dims=["time"],
            name="Rainf",
            attrs={"units": "mm"},
        )
        return data

    @pytest.fixture
    def record_acc_data(self):
        """Create simple hourly data that overlaps into the next day. Accumulating over the hour.
        Rainfall increasing by an increasing amount every hour"""
        time = pd.date_range("2024-01-01T20:00:00", periods=9, freq="h")
        # Simulate hourly accumulation resetting daily
        data = xr.DataArray(
            [0,1,2,3,4,15,6,7,8],
            coords={"time": time},
            dims=["time"],
            name="Rainf",
            attrs={"units": "mm hr**-1"},
        )
        return data

    # TODO: Multiday data

    def test_daily_to_record_acc(self, overlap_day_data, record_acc_data):
        """Test basic daily to record accumulation conversion."""
        result = daily_to_record_acc(overlap_day_data)

        xr.testing.assert_identical(result, record_acc_data)
