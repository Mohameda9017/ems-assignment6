"""
Name: Mohamed Mohamed Ali
Email: mohamed.mohamedali27@myhunter.cuny.edu
Resources: W3schools, chatGPT, StackOverflow, sklearn documentation """

import pandas as pd
import pandasql as psql
from datetime import datetime
import seaborn as sns
import matplotlib.pyplot as plt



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

def add_dispatch_column(df: pd.DataFrame) -> pd.DataFrame:

    if "ADD_TS" not in df.columns or "DISP_TS" not in df.columns:
        raise KeyError("DataFrame must contain 'ADD_TS' and 'DISP_TS' columns.")

    df["dispatch (in seconds)"] = df.apply(
        lambda row: compute_time_delta(row["ADD_TS"], row["DISP_TS"]),
        axis="columns",
    )
    return df


def locate_fnc(desc: str) -> int:

    if not isinstance(desc, str):
        return -1
    if "INSIDE" in desc:
        return 1
    if "OUTSIDE" in desc:
        return 0
    return -1


def add_located_column(df: pd.DataFrame) -> pd.DataFrame:

    if "TYP_DESC" not in df.columns:
        raise KeyError("DataFrame must contain 'TYP_DESC' column.")

    df["Located"] = df["TYP_DESC"].apply(locate_fnc)
    return df


def add_vis_patrol_column(df: pd.DataFrame) -> pd.DataFrame:

    if "TYP_DESC" not in df.columns:
        raise KeyError("DataFrame must contain 'TYP_DESC' column.")

    df["vis patrol"] = df["TYP_DESC"].apply(
        lambda s: 1 if isinstance(s, str) and "VISIBILITY PATROL" in s else 0
    )
    return df


def add_closing_column(df: pd.DataFrame) -> pd.DataFrame:

    if "DISP_TS" not in df.columns or "CLOSNG_TS" not in df.columns:
        raise KeyError("DataFrame must contain 'DISP_TS' and 'CLOSNG_TS' columns.")

    df["closing"] = df.apply(
        lambda row: compute_time_delta(row["DISP_TS"], row["CLOSNG_TS"]),
        axis="columns",
    )
    return df


def plot_dispatch_by_boro(df: pd.DataFrame) -> None:

    sns.stripplot(data=df, x="dispatch (in seconds)", y="BORO_NM")
    plt.title("Time to dispatch services")
    plt.tight_layout()
    plt.show()


def plot_violin_located(df: pd.DataFrame) -> None:
    sns.violinplot(
        data=df,
        x="BORO_NM",
        y="dispatch (in seconds)",
        hue="Located",
    )
    plt.title("Time to dispatch services")
    plt.tight_layout()
    plt.show()


def plot_violin_vis_patrol(df: pd.DataFrame) -> None:

    sns.violinplot(
        data=df,
        x="BORO_NM",
        y="dispatch (in seconds)",
        hue="vis patrol",
    )
    plt.title("Time to dispatch services: all calls vs. visibility patrol")
    plt.tight_layout()
    plt.show()


def plot_dispatch_vs_closing(df: pd.DataFrame) -> None:
    subset = df[
        (df["dispatch (in seconds)"] <= 60 * 60 * 2)
        & (df["closing"] <= 60 * 60 * 12)
    ]
    ax = sns.lmplot(
        data=subset,
        x="dispatch (in seconds)",
        y="closing",
        hue="BORO_NM",
    )
    plt.title("Dispatch vs. Closing Time")
    plt.show()




if __name__ == "__main__":
    # Example: using the midnight calls dataset.
    # Change the file name to one of:
    #   - "NYPD_Calls_midnight_Jan2021.csv"
    #   - "NYPD_Calls_Manhattan_4Jul2021.csv"
    #   - "NYPD_Calls_Queens_Jan2021.csv"
    #
    # Make sure the CSV is in the same folder as this script
    # or provide a full/relative path.
    csv_file = "NYPD_Calls_midnight_Jan2021.csv"

    # Load and clean data
    df = make_df(csv_file)

    # Add dispatch time column
    df = add_dispatch_column(df)

    # Print some examples matching assignment text:
    print(df[["BORO_NM", "RADIO_CODE", "TYP_DESC"]].head())
    print(df[["INCIDENT_DATE", "BORO_NM", "dispatch (in seconds)"]].head())

    # Run some SQL queries
    boros = select_boro_column(df)
    print(boros.head())

    df_bx = select_by_boro(df, "Bronx")
    print(df_bx.head())

    df_nyd_q = new_years_count(df, "Queens")
    print(df_nyd_q)

    df_inc = incident_counts(df)
    print(df_inc.head())

    df_si = top_10(df, "Staten Island")
    print("Top 10 for Staten Island:")
    print(df_si)

    df_bk = top_10(df, "Brooklyn")
    print("\nTop 10 for Brooklyn:")
    print(df_bk)

    # Plotting examples

    # df = add_located_column(df)
    # df = add_vis_patrol_column(df)
    # df = add_closing_column(df)
    #
    # plot_dispatch_by_boro(df)
    # plot_violin_located(df)
    # plot_violin_vis_patrol(df)
    # plot_dispatch_vs_closing(df)
