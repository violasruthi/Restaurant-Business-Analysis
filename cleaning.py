
import pandas as pd
import numpy as np
import csv
import re


# --------------------------------
# 1. Normalize column names
# --------------------------------

def normalize_column(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


# --------------------------------
# 2. Safely get dataset columns
# --------------------------------

def get_column(df, possible_names, default=None):

    wanted_names = [
        normalize_column(name)
        for name in possible_names
    ]

    for wanted in wanted_names:

        for index, column in enumerate(df.columns):

            if normalize_column(column) == wanted:
                return df.iloc[:, index].copy()

    return pd.Series(default, index=df.index)


# --------------------------------
# 3. Read CSV file safely
# --------------------------------

def load_dataset(path):

    try:
        # First try normal CSV reading
        df = pd.read_csv(
            path,
            encoding="utf-8-sig",
            low_memory=False
        )

        print("CSV loaded successfully!")
        print("Total records:", len(df))

        return df

    except (pd.errors.ParserError, UnicodeDecodeError):

        print("CSV formatting problem detected.")
        print("Trying to recover valid records...")

    # Fallback: read the file one physical line at a time.
    # This helps skip records containing malformed quotation marks.

    rows = []

    with open(
        path,
        "r",
        encoding="utf-8-sig",
        errors="replace",
        newline=""
    ) as file:

        first_line = file.readline()

        headers = next(
            csv.reader([first_line], strict=False),
            None
        )

        if not headers:
            raise ValueError("CSV file is empty.")

        expected_columns = len(headers)
        skipped_rows = 0

        for line_number, line in enumerate(file, start=2):

            if not line.strip():
                continue

            try:
                row = next(
                    csv.reader(
                        [line],
                        delimiter=",",
                        quotechar='"',
                        strict=False
                    )
                )

                if len(row) != expected_columns:
                    skipped_rows += 1
                    continue

                rows.append(row)

            except csv.Error:
                skipped_rows += 1

    if not rows:
        raise ValueError(
            "No valid records found. Please download the CSV again."
        )

    df = pd.DataFrame(rows, columns=headers)

    print("CSV recovery completed!")
    print("Valid records:", len(df))
    print("Skipped records:", skipped_rows)

    return df


# --------------------------------
# 4. Clean restaurant dataset
# --------------------------------

def clean_data(df):

    df = df.copy()

    # Remove duplicate column headings
    df = df.loc[:, ~df.columns.duplicated()].copy()

    # Remove extra spaces in column headings
    df.columns = [
        str(column).strip().lower()
        for column in df.columns
    ]

    # Get restaurant columns
    name = get_column(
        df,
        ["name", "restaurant_name"],
        "Unknown"
    )

    location = get_column(
        df,
        ["location"],
        "Unknown"
    )

    cuisines = get_column(
        df,
        ["cuisines", "cuisine"],
        "Unknown"
    )

    rate = get_column(
        df,
        ["rate", "rating"],
        np.nan
    )

    cost = get_column(
        df,
        [
            "approx_cost(for two people)",
            "approx_cost",
            "cost"
        ],
        np.nan
    )

    votes = get_column(
        df,
        ["votes"],
        0
    )

    online = get_column(
        df,
        ["online_order"],
        "No"
    )

    booking = get_column(
        df,
        ["book_table"],
        "No"
    )

    # Create cleaned dataset
    cleaned = pd.DataFrame()

    # --------------------------------
    # 5. Handle missing text values
    # --------------------------------

    text_columns = {
        "name": name,
        "location": location,
        "cuisines": cuisines
    }

    for column, values in text_columns.items():

        values = values.astype("string").str.strip()

        values = values.replace(
            ["", "nan", "None"],
            pd.NA
        )

        cleaned[column] = values.fillna("Unknown")

    # --------------------------------
    # 6. Clean restaurant ratings
    # --------------------------------

    rate = rate.astype("string")

    rate = rate.str.extract(
        r"(\d+(?:\.\d+)?)",
        expand=False
    )

    cleaned["rate"] = pd.to_numeric(
        rate,
        errors="coerce"
    )

    # --------------------------------
    # 7. Clean restaurant cost
    # --------------------------------

    cost = cost.astype("string")

    cost = cost.str.replace(
        ",",
        "",
        regex=False
    )

    cost = cost.str.extract(
        r"(\d+(?:\.\d+)?)",
        expand=False
    )

    cleaned["cost"] = pd.to_numeric(
        cost,
        errors="coerce"
    )

    # --------------------------------
    # 8. Clean votes
    # --------------------------------

    cleaned["votes"] = pd.to_numeric(
        votes,
        errors="coerce"
    )

    # --------------------------------
    # 9. Handle missing numeric values
    # --------------------------------

    for column in ["rate", "cost", "votes"]:

        median_value = cleaned[column].median()

        if pd.isna(median_value):
            median_value = 0

        cleaned[column] = cleaned[column].fillna(
            median_value
        )

    # --------------------------------
    # 10. Encode Yes / No values
    # --------------------------------

    def encode_yes_no(values):

        values = values.astype("string").str.strip().str.lower()

        return values.map({
            "yes": 1,
            "y": 1,
            "true": 1,
            "1": 1,
            "no": 0,
            "n": 0,
            "false": 0,
            "0": 0
        }).fillna(0).astype(int)

    cleaned["online_order"] = encode_yes_no(online)

    cleaned["book_table"] = encode_yes_no(booking)

    # --------------------------------
    # 11. Handle invalid ratings
    # --------------------------------

    cleaned["rate"] = cleaned["rate"].clip(
        lower=0,
        upper=5
    )

    # --------------------------------
    # 12. Handle outliers using IQR
    # --------------------------------

    for column in ["cost"]:

        q1 = cleaned[column].quantile(0.25)

        q3 = cleaned[column].quantile(0.75)

        iqr = q3 - q1

        if iqr > 0:

            lower = max(0, q1 - 1.5 * iqr)

            upper = q3 + 1.5 * iqr

            cleaned[column] = cleaned[column].clip(
                lower=lower,
                upper=upper
            )

    # --------------------------------
    # 13. Remove duplicate records
    # --------------------------------

    cleaned = cleaned.drop_duplicates()

    # --------------------------------
    # 14. Reset index
    # --------------------------------

    cleaned = cleaned.reset_index(drop=True)

    print("Data cleaning completed!")
    print("Final records:", len(cleaned))

    return cleaned
