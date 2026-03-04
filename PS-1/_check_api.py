import requests

# Check what districts the GOI API returns for AP
raw = requests.get(
    "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070",
    params={
        "api-key": "579b464db66ec23bdd00000174914d59b46245e37f67ea2541780526",
        "format": "json",
        "limit": 500,
        "filters[state]": "Andhra Pradesh"
    },
    timeout=15
)
data = raw.json()
total = data.get("total", "?")
records = data.get("records", [])

print(f"GOI API total for AP: {total}")
print(f"Records fetched: {len(records)}")

districts = sorted(set(r["district"] for r in records))
print(f"\nDistricts found ({len(districts)}):")
for d in districts:
    print(f"  - {d}")
