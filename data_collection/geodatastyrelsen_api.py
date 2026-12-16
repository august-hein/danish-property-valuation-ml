import aiohttp
import asyncio
import pandas as pd
import csv
from itertools import count
import time
import os

# API URL and Headers
url = "https://services.datafordeler.dk/Matriklen2/Matrikel/1.0.0/rest/BestemtFastEjendom"
headers = {
    "Content-Type": "application/json; charset=UTF-8"
}

# Counter for completed requests
request_count = count(1)

# Async function to fetch data with retry
async def fetch_bfe(session, bfenr, max_retries=3):
    params = {
        "format": "json",
        "username": os.environ["DATAFORDELER_USERNAME"],
        "password": os.environ["DATAFORDELER_PASSWORD"],
        "bfenr": str(bfenr),
        "status": "Gældende"
    }
    for attempt in range(max_retries):
        try:
            async with session.get(url, params=params, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    jordstykker = data['SamletFastEjendom']['features'][0]['properties']['jordstykke']
                    for jordstykke in jordstykker:
                        matrikelnummer = jordstykke['properties'].get('matrikelnummer', 'N/A')
                        registreret_areal = jordstykke['properties'].get('registreretAreal', 'N/A')
                        print(f"Request {next(request_count)} - Success: BFE {bfenr} - Matrikelnummer: {matrikelnummer}, Areal: {registreret_areal}")
                        return bfenr, matrikelnummer, registreret_areal
                print(f"Retry {attempt+1} for BFE {bfenr} - Status: {response.status}")
        except Exception as e:
            print(f"Error: BFE {bfenr} - Attempt {attempt+1} - {e}")
    return bfenr, "N/A", "N/A"

# Process a single batch of BFE numbers
async def process_batch(session, bfe_batch, output_filename):
    with open(output_filename, mode='a', newline='') as file:
        writer = csv.writer(file)
        tasks = [fetch_bfe(session, bfenr) for bfenr in bfe_batch]
        for task in asyncio.as_completed(tasks):
            result = await task
            writer.writerow(result)

# Main async function to process BFE numbers in batches
async def main():
    input_filename = "ejendomsdata_bfeNumbers_cleaned.csv"
    batch_size = 50000  # Adjust batch size as needed
    delay_between_batches = 20  # Delay between batches in seconds

    # Read BFE numbers from CSV
    bfe_numbers = pd.read_csv(input_filename)['bfenr'].tolist()
    print(f"Starting to process {len(bfe_numbers)} BFE numbers in batches...")

    # Process BFE numbers in batches
    async with aiohttp.ClientSession() as session:
        for i in range(0, len(bfe_numbers), batch_size):
            batch = bfe_numbers[i:i + batch_size]
            output_filename = f"geodatastyrelsen_areal_batch_{i//batch_size+1}.csv"
            print(f"Processing batch {i//batch_size+1} with {len(batch)} BFE numbers...")
            
            # Write header only if the file does not exist
            with open(output_filename, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["bfenr", "matrikelnummer", "registreret_areal"])
            
            await process_batch(session, batch, output_filename)
            
            print(f"Batch {i//batch_size+1} processed. Pausing for {delay_between_batches} seconds to avoid rate limit...")
            time.sleep(delay_between_batches)

    print("All batches processed.")

# Run the async main function
asyncio.run(main())
