import pandas as pd
import aiohttp
import asyncio
import csv

async def fetch(session, url, bfe_number, count, retries=3):
    payload = {
        "query": {
            "bool": {
                "must": [
                    {"match": {"bfeNumbers": str(bfe_number)}}
                ]
            }
        }
    }
    headers = {
        "Accept": "/",
        "Content-Type": "application/json",
        "Origin": "https://www.vurderingsportalen.dk",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
    }
    for attempt in range(retries):
        try:
            async with session.post(url, json=payload, headers=headers) as response:
                print(f"Request {count} sent for BFE number: {bfe_number}, Attempt: {attempt + 1}")
                if response.status != 200:
                    print(f"Error: {response.status} for BFE number: {bfe_number}")
                    continue
                data = await response.json()
                hits = data.get("hits", {}).get("hits", [])
                selected = None
                for hit in hits:
                    source = hit.get("_source", {})
                    vurderingsaar = source.get("vurderingsaar", "")
                    propertyValue = source.get("propertyValue", "")
                    groundValue = source.get("groundValue", "")
                    juridiskKategori = source.get("juridiskKategori", "")
                    juridiskUnderkategori = source.get("juridiskUnderkategori", "")
                    if vurderingsaar == "2022":
                        selected = (vurderingsaar, propertyValue, groundValue, juridiskKategori, juridiskUnderkategori)
                        break
                    elif vurderingsaar == "2023" and selected is None:
                        selected = (vurderingsaar, propertyValue, groundValue, juridiskKategori, juridiskUnderkategori)
                return selected
        except Exception as e:
            print(f"Request failed for BFE number: {bfe_number} - {e}")
        print(f"Retrying BFE number: {bfe_number}, Attempt: {attempt + 2}")
    print(f"Failed after {retries} attempts for BFE number: {bfe_number}")
    return None

async def process_bfe_numbers(bfe_numbers):
    url = "https://api-fs.vurderingsportalen.dk/preliminaryproperties/_search"
    async with aiohttp.ClientSession() as session:
        tasks = []
        for count, bfe_number in enumerate(bfe_numbers, start=1):
            tasks.append(fetch(session, url, bfe_number, count))
        responses = await asyncio.gather(*tasks)
        return responses

async def main():
    input_file = "ejendomsdata_bfeNumbers.csv"
    output_file = "property_values.csv"
    log_file = "missing_bfe_numbers.txt"

    df = pd.read_csv(input_file)
    bfe_number_list = [str(row[0]) for row in df.values]
    bfe_numbers = [str(row[0]).split(",")[0] for row in df.values]

    responses = await process_bfe_numbers(bfe_numbers)

    with open(output_file, mode="w", newline="") as file, open(log_file, mode="w") as log:
        writer = csv.writer(file)
        writer.writerow(["bfeNumber", "vurderingsaar", "propertyValue", "groundValue", "juridiskKategori", "juridiskUnderkategori"])
        for bfe_full, response in zip(bfe_number_list, responses):
            if response:
                writer.writerow([bfe_full] + list(response))
                print(f"Saved: {[bfe_full] + list(response)}")
            else:
                log.write(f"BFE number {bfe_full} not found or invalid response\n")
                print(f"Logged missing BFE number: {bfe_full}")

    print(f"Results saved to {output_file}")

if __name__ == "__main__":
    asyncio.run(main())