import pandas as pd

from config import validate_config, SCALE_CONFIG


INDEX_DISPLACEMENT = 2



def reverse_score(value, min_value, max_value):
	if value < min_value or value > max_value:
		raise ValueError(f"Value {value} is out of range ({min_value}-{max_value})")

	return (max_value + min_value) - value



def build_column_map(config):
	mapped_columns = {}
	for index, item in enumerate(config['item_columns'], start=1):
		mapped_columns[item] = f"item_{index}"

	return mapped_columns



def main():
	validate_config(SCALE_CONFIG)
	df = pd.read_csv('data/synthetic_responses.csv', dtype=str)

	column_map = build_column_map(SCALE_CONFIG)
	df = df.rename(columns=column_map)

	item_columns = list(column_map.values())

	empty_rows = df[item_columns].isna().all(axis=1)
	some_empty = df[item_columns].isna().any(axis=1)
	partial = some_empty & ~empty_rows

	print(df.index[partial].tolist())
	print(df.index[empty_rows].tolist())



if __name__ == '__main__':
	main()