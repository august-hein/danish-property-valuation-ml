import asyncio
import aiohttp
import pandas as pd
import json

# List of datasets
datasets = [
    "address_ids_1_(0-50.000).csv",
    "address_ids_2_(50.001 - 100.000).csv",
    "address_ids_3_(100.001 - 150.000).csv",
    "address_ids_4_(150.001 - 200.000).csv",
    "address_ids_5_(200.001 - 250.000).csv",
    "address_ids_6_(250.001 - 300.000).csv",
    "address_ids_7_(+300.001).csv"
]

# API endpoint base
API_URL = 'https://api.boligsiden.dk/addresses/'

# Async function to fetch a single ID
async def fetch(session, address_id, counter, total):
    url = f"{API_URL}{address_id}"
    try:
        async with session.get(url) as response:
            response.raise_for_status()  # Raise exception for HTTP errors
            result = await response.json()
            print(f"Fetched: {address_id} ({counter[0]}/{total})")
            counter[0] += 1
            return result
    except Exception as e:
        with open('error_log2.txt', 'a') as log:
            log.write(f"Error fetching {address_id}: {e}\n")
        return None

# Main async function
async def process_dataset(dataset_name):
    print(f"Processing dataset: {dataset_name}")
    results = []
    
    try:
        data = pd.read_csv(dataset_name)
        address_ids = data['addressID'].tolist()
    except Exception as e:
        print(f"Error loading {dataset_name}: {e}")
        return

    total = len(address_ids)
    counter = [1]
    
    conn = aiohttp.TCPConnector(limit=100)  # Control concurrency
    async with aiohttp.ClientSession(connector=conn) as session:
        tasks = [fetch(session, address_id, counter, total) for address_id in address_ids]
        for future in asyncio.as_completed(tasks):
            result = await future
            if result:
                results.append(result)
    
    # Save dataset results in a separate JSON file
    output_file = dataset_name.replace('.csv', '.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"Finished processing {dataset_name}. Saved to {output_file}")

# Run all datasets sequentially
async def main():
    for dataset in datasets:
        await process_dataset(dataset)

# Execute the async function
if __name__ == '__main__':
    asyncio.run(main())