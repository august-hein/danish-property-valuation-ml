import pandas as pd
import asyncio
import aiohttp
import os

INPUT_FILE = "df_full(raw).csv"
OUTPUT_FILE = "output_with_kommune.csv"
BATCH_SIZE = 1000

# Read input CSV
df = pd.read_csv(INPUT_FILE)

# Rename column to camelCase if necessary
if "bfe_number" in df.columns:
    df = df.rename(columns={"bfe_number": "bfeNumber"})

# Create output file if it doesn't exist
if not os.path.exists(OUTPUT_FILE):
    pd.DataFrame(columns=["bfeNumber", "kommune"]).to_csv(OUTPUT_FILE, index=False)

async def fetch_kommune(session, lat, lon):
    url = f"https://api.dataforsyningen.dk/kommuner/reverse?x={lon}&y={lat}"
    try:
        async with session.get(url) as response:
            if response.status == 200:
                data = await response.json()
                return data.get("navn")
    except Exception as e:
        print(f"Error: {e}")
    return None

async def process_batch(batch_df):
    connector = aiohttp.TCPConnector(limit=100)
    timeout = aiohttp.ClientTimeout(total=30)
    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        tasks = [
            fetch_kommune(session, row.coordinates_lat, row.coordinates_lon)
            for _, row in batch_df.iterrows()
        ]
        kommune_results = await asyncio.gather(*tasks)
    return kommune_results

# Process in batches and write to file
for i in range(0, len(df), BATCH_SIZE):
    batch = df.iloc[i:i + BATCH_SIZE].copy()
    print(f"Processing rows {i} to {i + len(batch) - 1}")

    kommune_list = asyncio.run(process_batch(batch))
    batch["kommune"] = kommune_list

    # Save only bfeNumber and kommune to output file
    batch[["bfeNumber", "kommune"]].to_csv(OUTPUT_FILE, mode="a", header=False, index=False)

    print(f"Appended batch {i // BATCH_SIZE + 1} to {OUTPUT_FILE}")