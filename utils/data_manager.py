#CSV read/write

import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '../data')

def load_csv(filename):
    path=os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        return pd.DataFrame()  # Return an empty DataFrame if the file doesn't exist
    return pd.read_csv(path)

def save_csv(df, filename):
    path=os.path.join(DATA_DIR, filename)
    df.to_csv(path, index=False)

def append_row(filename, row_dict):
    # Append a row to the CSV file
    df=load_csv(filename)
    new_row=pd.DataFrame([row_dict])
    df=pd.concat([df, new_row], ignore_index=True)
    save_csv(df, filename)
    return df

def get_next_id(filename, prefix, id_column):
    #generate the next sequential id based on the existing ids in the csv file
    df=load_csv(filename)
    if df.empty or id_column not in df.columns:
        return f"{prefix}001"  
    existing_ids=df[id_column].dropna().tolist()
    numbers =[]
    for eid in existing_ids:
        try:
            numbers.append(int(str(eid).replace(prefix, "")))
        except ValueError:
            continue
    next_num=max(numbers, default=0) +1
    return f"{prefix}{next_num:03d}"

def delete_rows(filename, id_column, id_value):
    """Delete all rows where id_column == id.value. Returns count removed"""
    df = load_csv(filename)
    if df.empty or id_column not in df.columns:
        return 0
    before = len(df)
    df = df[df[id_column]!= id_value]
    removed= before=len(df)
    if removed>0:
        save_csv(df, filename)
    return removed