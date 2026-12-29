import os
import time
import requests
import pandas as pd
import json
from dotenv import load_dotenv
# ==========================================
# CONFIGURATION
# ==========================================
load_dotenv()
BASE_URL = "https://api.scrapeatlas.com"

# Read API key from environment or prompt user
API_KEY = os.environ.get("SCRAPEATLAS_API_KEY", "").strip()
if not API_KEY:
    API_KEY = input("Enter your API key: ").strip()

if not API_KEY:
    raise ValueError("API key is required.")

HEADERS = {
    "x-api-key": API_KEY
}

SEARCH_QUERY = "Hospitals"
LOCATION = "Bangalore, Karnataka, India"

MAX_RESULTS = 10

OUTPUT_FILE = "google_maps_businesses13.xlsx"

# ==========================================
# API REQUEST FUNCTION
# ==========================================

def api_get(endpoint, params):

    url = f"{BASE_URL}{endpoint}"

    response = requests.get(
        url,
        headers=HEADERS,
        params=params,
        timeout=60
    )

    print("\\nEndpoint:", endpoint)
    print("HTTP Status:", response.status_code)

    response.raise_for_status()

    data = response.json()

    print("Response keys:", list(data.keys()))

    return data


# ==========================================
# SEARCH BUSINESSES
# ==========================================

def search_businesses():

    businesses = []
    cursor = None

    print("\\nSearching Google Maps...")

    while len(businesses) < MAX_RESULTS:

        params = {
            "query": SEARCH_QUERY,
            "location": LOCATION,
            "language": "en",
            "country": "in",
            "limit": min(20, MAX_RESULTS - len(businesses))
        }

        if cursor:
            params["cursor"] = cursor

        try:

            data = api_get(
                "/v1/google/business/search",
                params
            )

        except requests.RequestException as error:

            print("Search API error:", error)
            break

        # Save response for inspection
        with open("search_response.json", "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        if data.get("status") not in ("success", "partial"):

            print("Search failed:", data.get("failure"))
            break

        # Expected response structure
        places = data.get("places", [])

        if not places:

            print("No places found in expected 'places' field.")
            print("Inspect search_response.json for actual response structure.")
            break

        businesses.extend(places)

        cursor = data.get("nextCursor")

        if not cursor:
            break

        time.sleep(1)

    return businesses[:MAX_RESULTS]


# ==========================================
# GET BUSINESS DETAILS
# ==========================================

def get_business_details(business):

    params = {}

    if business.get("placeId"):

        params["place_id"] = business["placeId"]

    elif business.get("id"):

        params["cid"] = str(business["id"])

    elif business.get("dataId"):

        params["data_id"] = business["dataId"]

    elif business.get("mapsUrl"):

        params["url"] = business["mapsUrl"]

    else:

        print("No valid business identifier found.")
        print(business)
        return None

    params["language"] = "en"
    params["country"] = "in"

    data = api_get(
        "/v1/google/business/info",
        params
    )

    # Save one details response for inspection
    with open("details_response.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    if data.get("status") not in ("success", "partial"):

        print("Details request failed:", data.get("failure"))
        return None

    # Expected response structure
    details = data.get("place", {})

    if not details:
        print("No data under expected 'place' field.")
        print("Inspect details_response.json.")
        return None

    return details


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    print("\\n================================")
    print(" GOOGLE MAPS BUSINESS SCRAPER")
    print("================================")

    print("API key loaded:", bool(API_KEY))

    businesses = search_businesses()

    print("\\nBusinesses found:", len(businesses))

    results = []

    for index, business in enumerate(businesses, start=1):

        print(f"\\nFetching business {index}/{len(businesses)}")

        try:

            details = get_business_details(business)

            if details:

                owner = details.get("owner") or {}

                results.append({

                    "Business Name": details.get("name"),
                    "Category": details.get("category"),
                    "Address": details.get("address"),
                    "Phone": details.get("phone"),
                    "Website": details.get("website"),
                    "Rating": details.get("rating"),
                    "Reviews Count": details.get("reviewsCount"),
                    "Business Status": details.get("businessStatus"),
                    "Opening Status": details.get("openState"),
                    "Latitude": details.get("latitude"),
                    "Longitude": details.get("longitude"),
                    "Google Maps URL": details.get("mapsUrl"),
                    "Place ID": details.get("placeId"),
                    "CID": details.get("id"),
                    "Owner": owner.get("name")

                })

        except requests.RequestException as error:

            print("API error:", error)

        except Exception as error:

            print("Unexpected error:", error)

        time.sleep(1)

    # ======================================
    # EXPORT TO EXCEL
    # ======================================

    if results:

        df = pd.DataFrame(results)

        if "CID" in df.columns:
            df.drop_duplicates(
                subset=["CID"],
                keep="first",
                inplace=True
            )

        df.to_excel(
            OUTPUT_FILE,
            index=False
        )

        print("\\n================================")
        print("EXCEL EXPORT COMPLETED")
        print("================================")

        print("Total records:", len(df))
        print("File:", os.path.abspath(OUTPUT_FILE))

    else:

        print("\\nNo business details collected.")

        print("Check search_response.json and details_response.json if generated.")


# ==========================================
# EXECUTION
# ==========================================

if __name__ == "__main__":
    main()
