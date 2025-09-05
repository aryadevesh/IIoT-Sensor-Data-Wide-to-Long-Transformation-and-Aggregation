import pandas as pd

# Read metadata (all rows before data header)
metadata = pd.read_csv("/Users/macbookpro/pythonAssignment/Sample Input.csv", nrows=20)
# Read data, using correct header row (line 20, zero-indexed)
data = pd.read_csv("/Users/macbookpro/pythonAssignment/Sample Input.csv", header=20)

# Create timestamp
data['timestamp'] = pd.to_datetime(data['Date'] + ' ' + data['Time']) + pd.to_timedelta(data['Milli Sec'], unit='ms')
data.drop(columns=['Date', 'Time', 'Milli Sec'], inplace=True)



# Melt to long format
df_long = data.melt(id_vars=['timestamp'], var_name='tag_name', value_name='tag_value')

# Create mapping from metadata, including description
tag_meta = metadata[['ItemId', 'ItemName', 'Comment', 'Unit']].copy()
tag_meta.rename(columns={
    'ItemId': 'tag__id',
    'ItemName': 'tag__name',
    'Comment': 'tag__desc',
    'Unit': 'tag__unit'
}, inplace=True)

# Debug: print unique tag names from metadata and data
print('Unique tag names in metadata:', set(tag_meta['tag__name']))
print('Unique tag names in data:', set(data.columns) - {'timestamp'})

# Merge metadata
df_long = df_long.merge(tag_meta, left_on='tag_name', right_on='tag__name', how='left')

# Fill missing units with default values
def infer_unit(row):
    # Example: assign 'mps' for tags with 'SPD' or 'SPEED' in name/desc, else 'unknown'
    name = str(row['tag__name']).lower()
    desc = str(row['tag__desc']).lower()
    if 'spd' in name or 'speed' in name or 'spd' in desc or 'speed' in desc:
        return 'mps'
    elif 'gap' in name or 'gap' in desc:
        return 'mm'
    elif 'cur' in name or 'current' in desc:
        return '%'
    elif 'id' in name:
        return ''
    else:
        return 'unknown'
    
df_long['tag__unit'] = df_long['tag__unit'].fillna('').replace('', pd.NA)
df_long['tag__unit'] = df_long.apply(lambda row: row['tag__unit'] if pd.notna(row['tag__unit']) else infer_unit(row), axis=1)

# Drop rows where tag__id is NaN (no metadata match)
df_long = df_long[~df_long['tag__id'].isna()]

# Debug: print head of merged DataFrame and row counts
print('Merged DataFrame sample:')
print(df_long.head())
print('Rows after merge and drop:', len(df_long))

# Floor timestamp to 10s interval
df_long['event_timestamp'] = df_long['timestamp'].dt.floor('10s')

# Aggregate: max value per tag per interval
df_agg = df_long.groupby([
    'event_timestamp', 'tag__id', 'tag__name', 'tag__desc', 'tag__unit'
])['tag_value'].max().reset_index()

# Format timestamp as in sample output (e.g., 05/08/2021 21:30:39)
df_agg['event_timestamp'] = df_agg['event_timestamp'].dt.strftime('%d/%m/%Y %H:%M:%S')

# Reorder columns
df_agg = df_agg[['event_timestamp', 'tag__id', 'tag__name', 'tag__desc', 'tag_value', 'tag__unit']]

# Debug: print head of final output
print('Final output sample:')
print(df_agg.head())
print('Rows in final output:', len(df_agg))

# Write to required output file
df_agg.to_csv("/Users/macbookpro/pythonAssignment/Sample Output Generated.csv", index=False)

# Aggregate: max value per tag per interval
df_agg = df_long.groupby([
    'event_timestamp', 'tag__id', 'tag__name', 'tag__desc', 'tag__unit'
])['tag_value'].max().reset_index()

# Format timestamp as in sample output (e.g., 05/08/2021 21:30:39)
df_agg['event_timestamp'] = df_agg['event_timestamp'].dt.strftime('%d/%m/%Y %H:%M:%S')

# Reorder columns
df_agg = df_agg[['event_timestamp', 'tag__id', 'tag__name', 'tag__desc', 'tag_value', 'tag__unit']]

# Write to required output file
df_agg.to_csv("/Users/macbookpro/pythonAssignment/Sample Output Generated.csv", index=False)