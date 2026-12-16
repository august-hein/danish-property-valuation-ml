import aiohttp
import asyncio
import csv

# API base URL
BASE_URL = "https://api.boligsiden.dk/search/list/addresses"

# CSV output file
OUTPUT_CSV = "address_ids_price2.csv"

# Query parameters (excluding priceMin, priceMax, and page)
BASE_PARAMS = {
    "per_page": 1000,
    "addressTypes": "villa",
    "sold": "true",
    "sortAscending": "false",
    "sortBy": "soldDate",
    "yearSoldFrom": 2016,
    "yearSoldTo": 2021,
    "registrationTypes": "normal",
    "latestRegistrationType": "normal"
}

# Async function to fetch address IDs by price intervals
async def fetch_interval(session, price_min, price_max, all_address_ids):
    page = 1

    while True:
        params = BASE_PARAMS.copy()
        params["priceMin"] = price_min
        params["priceMax"] = price_max
        params["page"] = page

        async with session.get(BASE_URL, params=params) as response:
            if response.status != 200:
                print(f"Error {response.status}: {await response.text()}")
                break

            data = await response.json()
            addresses = data.get("addresses")

            if not addresses:
                break

            address_ids = {entry["addressID"] for entry in addresses}
            all_address_ids.update(address_ids)

            print(f"Fetched {len(address_ids)} IDs for price {price_min}-{price_max} DKK, page {page}")

            if len(addresses) < BASE_PARAMS["per_page"]:
                break

            page += 1

async def fetch_address_ids():
    all_address_ids = set()

    async with aiohttp.ClientSession() as session:
        tasks = []
        for price in range(0, 250000000, 10000):
            task = asyncio.create_task(
                fetch_interval(session, price, price + 9999, all_address_ids)
            )
            tasks.append(task)

        await asyncio.gather(*tasks)

    with open(OUTPUT_CSV, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["addressID"])
        for addr_id in sorted(all_address_ids):
            writer.writerow([addr_id])

    print(f"Saved {len(all_address_ids)} unique address IDs to {OUTPUT_CSV}")

# Async function to handle interval fetching
async def fetch_address_ids_for_interval(session, price_min, price_max, all_address_ids):
    page = 1

    while True:
        params = BASE_PARAMS.copy()
        params["priceMin"] = price_min
        params["priceMax"] = price_max
        params["page"] = page

        async with session.get(BASE_URL, params=params) as response:
            if response.status != 200:
                print(f"Error {response.status}: {await response.text()}")
                break

            data = await response.json()
            addresses = data.get("addresses")

            if not addresses:
                break

            address_ids = {entry["addressID"] for entry in addresses}
            all_address_ids.update(address_ids)

            if len(addresses) < BASE_PARAMS["per_page"]:
                break

            page += 1

# Run the extraction process
asyncio.run(fetch_address_ids())