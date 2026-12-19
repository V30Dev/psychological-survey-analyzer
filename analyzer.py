import pandas as pd

from config import validate_config, SCALE_CONFIG


EXCEL_ROW_OFFSET = 2



def reverse_score(value, min_value, max_value):
	if value < min_value or value > max_value:
		raise ValueError(f"Value {value} is out of range ({min_value}-{max_value})")

	return (max_value + min_value) - value



def build_column_map(config):
	return {item: f"item_{index}" for index, item in enumerate(config['item_columns'], start=1) }



def build_normalized_map(config):
	return {key.lower(): points for key, points in config['response_map'].items() }	



def normalize_answer(value, normalized_map, config):
	cleaned = value.strip().lower()
	min_value = config['min_value']
	max_value = config['max_value']

	if value in config['response_map']:
		return config['response_map'][value], 'ok'

	if cleaned in normalized_map:
		return normalized_map[cleaned], 'fixed'

	if cleaned.isdigit():
		int_value = int(cleaned)
		if int_value >= min_value and int_value <= max_value:
			return int_value, 'fixed'

	return None, 'invalid'



def main():
	validate_config(SCALE_CONFIG)
	df = pd.read_csv('data/synthetic_responses.csv', dtype=str)

	column_map = build_column_map(SCALE_CONFIG)
	df = df.rename(columns=column_map)

	normalized_map = build_normalized_map(SCALE_CONFIG)
	item_columns = list(column_map.values())

	empty_rows = df[item_columns].isna().all(axis=1)
	some_empty = df[item_columns].isna().any(axis=1)
	partial = some_empty & ~empty_rows

	print(df.index[partial].tolist())
	print(df.index[empty_rows].tolist())

	print(normalize_answer('Agree', normalized_map, SCALE_CONFIG))
	print(normalize_answer(' agree ', normalized_map, SCALE_CONFIG))
	print(normalize_answer('AGREE', normalized_map, SCALE_CONFIG))
	print(normalize_answer('3', normalized_map, SCALE_CONFIG))
	print(normalize_answer('5', normalized_map, SCALE_CONFIG))
	print(normalize_answer('0', normalized_map, SCALE_CONFIG))
	print(normalize_answer(' 2 ', normalized_map, SCALE_CONFIG))
	print(normalize_answer('blbla', normalized_map, SCALE_CONFIG))



if __name__ == '__main__':
	main()