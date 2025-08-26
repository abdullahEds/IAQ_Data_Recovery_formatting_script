import pandas as pd

# Define the path to your CSV file
file_path = 'airveda_1212230160_missing_data.csv'

# Read the CSV file into a pandas DataFrame, using the first column as the index.
df = pd.read_csv(file_path, index_col=0)

# Convert the index to datetime objects. This is a key step.
# If an original timestamp string is missing the seconds component (e.g., 'YYYY-MM-DD HH:MM'),
# pandas will automatically set the seconds to '00' upon conversion.
# The `errors='coerce'` argument will handle any rows that can't be converted
# by turning them into 'NaT' (Not a Time).
df.index = pd.to_datetime(df.index, errors='coerce')

# Format the datetime index into the desired 'YYYY-MM-DD HH:MM:SS' string format.
# The `%S` directive is added to include the seconds.
df.index = df.index.strftime('%Y-%m-%d %H:%M:%S')

# Rename the index to 'datetime' for clarity.
df.index.name = 'datetime'

# Display the first 5 rows of the modified DataFrame to verify the change.
print("Data with standardized datetime format (YYYY-MM-DD HH:MM:SS):")
print(df.head())
output_file = 'airveda_1212230160_missing_data_formatted.csv'
df.to_csv(output_file)
print(f"Formatted data saved to {output_file}")
