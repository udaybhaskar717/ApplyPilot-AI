import httpx
import pandas as pd

url = "https://boards-api.greenhouse.io/v1/boards/stripe/jobs"

response = httpx.get(url, timeout=30)
response.raise_for_status()

data = response.json()
jobs = data["jobs"]

print(f"Total jobs discovered: {len(jobs)}")

records = []

for job in jobs:
    records.append({
        "job_id": job["id"],
        "title": job["title"],
        "location": job["location"]["name"],
        "updated_at": job.get("updated_at"),
        "url": job["absolute_url"]
    })

df = pd.DataFrame(records)

print(df.head(10).to_string(index=False))

df.to_csv("discovered_jobs.csv", index=False)