import json

# File paths
updated_file = 'mapapp/fixtures/april_events.json'
original_file = 'mapapp/fixtures/april_events_updated.json'
output_file = 'mapapp/fixtures/april_events_synced.json'

# Load the updated and original JSON files
with open(updated_file, 'r') as updated:
    updated_events = json.load(updated)

with open(original_file, 'r') as original:
    original_events = json.load(original)

# Create a mapping of pk to latitude/longitude from the original file
pk_coordinates = {
    event['pk']: {
        'latitude': event['fields']['latitude'],
        'longitude': event['fields']['longitude']
    }
    for event in original_events if 'pk' in event and 'fields' in event
}

# Update the latitude and longitude in the updated events
for event in updated_events:
    pk = event['pk']
    if pk in pk_coordinates:
        event['fields']['latitude'] = pk_coordinates[pk]['latitude']
        event['fields']['longitude'] = pk_coordinates[pk]['longitude']
        print(f"Updated PK {pk} -> ({event['fields']['latitude']}, {event['fields']['longitude']})")
    else:
        print(f"PK {pk} not found in original file.")

# Save the updated JSON file
with open(output_file, 'w') as output:
    json.dump(updated_events, output, indent=4)

print(f"Latitude and longitude updated successfully. Output saved to {output_file}")