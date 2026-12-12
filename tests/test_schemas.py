import pandas as pd
import pytest
from pandera.errors import SchemaError, SchemaErrors

from software_jobs.schemas import RAW_COLUMNS, RAW_SCHEMA

REJECTED = (SchemaError, SchemaErrors)


def _sample_frame():
    return pd.DataFrame([{col: "x" for col in RAW_COLUMNS}], dtype=str)


def test_valid_raw_frame_passes():
    RAW_SCHEMA.validate(_sample_frame())


def test_missing_column_fails():
    df = _sample_frame().drop(columns=["salary_period"])
    with pytest.raises(REJECTED):
        RAW_SCHEMA.validate(df)


def test_extra_column_fails():
    df = _sample_frame().assign(unexpected="x")
    with pytest.raises(REJECTED):
        RAW_SCHEMA.validate(df)
