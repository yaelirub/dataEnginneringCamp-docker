#!/usr/bin/env python
# coding: utf-8

import os 
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

def ingest_csv_in_chunks(path: str, engine, table_name: str, chunksize: int = 100000):
    print(f'Reading CSV in chunks: {path}')
    df_iter = pd.read_csv(path, chunksize=chunksize)

    first_chunk = next(df_iter)
    first_chunk.head(0).to_sql(name=table_name, con=engine, if_exists='replace')
    first_chunk.to_sql(name=table_name, con=engine, if_exists='append')
    print(f"Inserted first CSV chunk: {len(first_chunk)}")

    for chunk in tqdm(df_iter):
        chunk.to_sql(name=table_name, con=engine, if_exists='append')
        print(f"Inserted CSV chunk: {len(chunk)}")

    print(f'Done loading CSV into {table_name}')


def ingest_parquet_in_chunks(path: str, engine, table_name: str, chunksize: int = 100000):
    print(f'Reading full Parquet file: {path}')
    df = pd.read_parquet(path)

    # Create empty table schema
    df.head(0).to_sql(name=table_name, con=engine, if_exists='replace')

    # Split into chunks manually
    num_chunks = (len(df) + chunksize - 1) // chunksize
    for i in tqdm(range(num_chunks), desc='Ingesting Parquet chunks'):
        chunk = df[i * chunksize : (i + 1) * chunksize]
        chunk.to_sql(name=table_name, con=engine, if_exists='append')
        print(f"Inserted Parquet chunk {i+1}/{num_chunks}: {len(chunk)}")

    print(f'Done loading Parquet into {table_name}')


dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}

parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]

def main():
   print("Script started")

try:
    print("Reading env variables...")
    pg_user = os.getenv("PG_USER", "postgres")
    pg_pass = os.getenv("PG_PASSWORD", "postgres")
    pg_host = os.getenv("PG_HOST", "db")
    pg_port = os.getenv("PG_PORT", "5432")
    pg_db = os.getenv("PG_DB", "ny_taxi")

    print(f"Connecting to DB {pg_user}@{pg_host}:{pg_port}/{pg_db}")
    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')
    engine.connect()
    print("Connected to DB")

    parquet_url = 'https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2025-11.parquet'
    csv_url = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/misc/taxi_zone_lookup.csv'

    print("Starting Parquet ingestion")
    ingest_parquet_in_chunks(parquet_url, engine, 'green_taxi_2025_11')

    print("Starting CSV ingestion")
    ingest_csv_in_chunks(csv_url, engine, 'taxi_zone_lookup')

    print("All ingestion complete")

except Exception as e:
    print(f"Error during script execution: {e}")

    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')
    parquet_url = 'https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2025-11.parquet'
    csv_url = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/misc/taxi_zone_lookup.csv'


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")