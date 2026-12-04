import json
import gzip
from pathlib import Path
from typing import Any
import glob

import pandas as pd

def load_json(path:str | Path) -> Any:
    p=Path(path)
    if p.suffix == '.gz':
        with gzip.open(p,'rt',encoding='utf-8') as f:
            return json.load(f)

    with p.open(encoding='utf-8') as f:
        return json.load(f)

def extract_records(payload:Any) -> list[dict [str,Any]]:
    if not isinstance(payload,dict):
        raise TypeError("Expected the Json payload to be a dict")
    if 'data' in payload:
        records=payload["data"]
    elif 'observations' in payload:
        records=payload["observations"]
    else:
        raise KeyError(
            "Could not find records. expected key 'data' or 'observayions "
            f"Found keys: {list(payload.keys())}"
        )

    if not isinstance(records,list):
        raise TypeError("Expected record container to be list")
    if records and not isinstance(records[0],dict):
        raise TypeError("Expected records to be a list of dicts")

    return records

def record_to_frame(records:list[dict[str,Any]]) -> pd.DataFrame:
    has_nested=any(
        isinstance(v,(dict,list))
        for r in records
        for v in r.values()
    )
    if has_nested:
        return pd.DataFrame.from_records(records)
    return pd.json_normalize(records)

def normalize_colunms(columns:list[str])-> list[str]:
    out: list[str]=[]
    for c in columns:
        c=str(c)
        c=c.strip()
        c=c.lower()
        c=c.replace(" ",'_')
        c=c.replace("-","_")
        c="".join(ch for ch in c if ch.isalnum() or ch=="_")
        while "__" in c:
            c=c.replace("__","_")
        out.append(c)
    return out

def clean_financials(df:pd.DataFrame)-> pd.DataFrame:
    df2=df.copy()
    df2.columns=normalize_colunms([str(c) for c in df2.columns])
    for col in df2.columns:
        df2[col]=pd.to_numeric(df2[col],errors="coerce")
    return df2

def wrangle(path : str | Path) -> pd.DataFrame:
    payload=load_json(path)
    records=extract_records(payload)
    df_raw=record_to_frame(records)
    return clean_financials(df_raw)


