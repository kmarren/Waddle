import json

# Load the JSON file
input_file = 'mapapp/fixtures/april_events_synced.json'
output_file = 'mapapp/fixtures/april_events_deduplicated.json'

with open(input_file, 'r') as file:
    events = json.load(file)

# Use a set to track unique titles
unique_titles = set()
deduplicated_events = []

for event in events:
    title = event['fields']['title']
    if title not in unique_titles:
        unique_titles.add(title)
        deduplicated_events.append(event)

# Save the deduplicated JSON file
with open(output_file, 'w') as file:
    json.dump(deduplicated_events, file, indent=4)

print(f"Deduplicated events saved to {output_file}")