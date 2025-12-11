"""
Name: Mohamed Mohamed Ali
Email: mohamed.mohamedali27@myhunter.cuny.edu
Resources: W3schools, chatGPT, StackOverflow, sklearn documentation """

import pandas as pd
import pandasql as psql
from datetime import datetime



def make_df(file_name: str) -> pd.DataFrame:

    df = pd.read_csv(file_name)

    # drp rows with missing required fields
    required_cols =["TYP_DESC", "INCIDENT_DATE", "INCIDENT_TIME", "BORO_NM"]
    existing_required =[c for c in required_cols if c in df.columns]

    if existing_required:
        df = df.dropna(subset=existing_required)

    return df


def compute_time_delta(start: str, stop: str) -> int:
    time_format = "%m/%d/%Y %I:%M:%S %p"
    try:
        start_dt = datetime.strptime(start, time_format)
        stop_dt = datetime.strptime(stop, time_format)
        delta = stop_dt - start_dt
        return int(delta.total_seconds())
    except Exception:
        # If timestamps are malformed, just return 0 so the program doesn't crash.
        return 0



def select_boro_column(_df: pd.DataFrame) -> pd.DataFrame:

    q = """
        SELECT BORO_NM
        FROM _df
    """
    env = {"_df": _df}
    return psql.sqldf(q, env)


def select_by_boro(_df: pd.DataFrame, boro_name: str) -> pd.DataFrame:
    boro_upper = boro_name.upper()
    q = f"""
        SELECT *
        FROM _df
        WHERE BORO_NM = "{boro_upper}"
    """
    env = {"_df": _df}
    return psql.sqldf(q, env)


def new_years_count(_df: pd.DataFrame, boro_name: str) -> pd.DataFrame:

    boro_upper = boro_name.upper()
    # date string from the assignment example: "01/01/2021"
    q = f"""
        SELECT COUNT(*)
        FROM _df
        WHERE BORO_NM = "{boro_upper}"
          AND INCIDENT_DATE = "01/01/2021"
    """
    env = {"_df": _df}
    return psql.sqldf(q, env)


def incident_counts(_df: pd.DataFrame) -> pd.DataFrame:

    q = """
        SELECT TYP_DESC, COUNT(*)
        FROM _df
        GROUP BY TYP_DESC
        ORDER BY TYP_DESC ASC
    """
    env = {"_df": _df}
    return psql.sqldf(q, env)


def top_10(_df: pd.DataFrame, boro_name: str) -> pd.DataFrame:

    boro_upper = boro_name.upper()
    q = f"""
        SELECT TYP_DESC, COUNT(*)
        FROM _df
        WHERE BORO_NM = "{boro_upper}"
        GROUP BY TYP_DESC
        ORDER BY COUNT(*) DESC
        LIMIT 10
    """
    env = {"_df": _df}
    return psql.sqldf(q, env)

