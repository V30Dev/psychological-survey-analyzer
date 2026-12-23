import pandas as pd

from config import validate_config, SCALE_CONFIG


EXCEL_ROW_OFFSET = 2
STATS = ['mean', 'std', 'min', 'max', 'count']



def build_column_map(config):
	return {
		item: f"item_{index}"
		for index, item in enumerate(config['item_columns'], start=1)
	}



def build_normalized_map(config):
	return {key.lower(): points for key, points in config['response_map'].items()}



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



def clean_items(df, item_columns, normalized_map, config):
	scores = df.copy()
	scores[item_columns] = float('nan')
	issues = []

	for column in item_columns:
		for index, value in df[column].items():
			if pd.isna(value):
				continue

			number, status = normalize_answer(value, normalized_map, config)
			if number is not None:
				scores.at[index, column] = number

			if status != 'ok':
				issues.append({
					'row': index + EXCEL_ROW_OFFSET,
					'column': column,
					'value': value,
					'status': status
				})

	return scores, issues



def find_empty_rows(df, item_columns):
	empty_mask = df[item_columns].isna().all(axis=1)
	some_empty = df[item_columns].isna().any(axis=1)
	partial = some_empty & ~empty_mask

	empty_rows = (df.index[empty_mask] + EXCEL_ROW_OFFSET).tolist()
	partial_rows = (df.index[partial] + EXCEL_ROW_OFFSET).tolist()

	return empty_rows, partial_rows



def reverse_items(scores, config):
	min_value = config['min_value']
	max_value = config['max_value']
	reversed_columns = [f"item_{number}" for number in config['reversed_items']]

	for column in reversed_columns:
		scores[column] = (max_value + min_value) - scores[column]



def add_total(scores, item_columns):
	scores['total'] = scores[item_columns].sum(axis=1, min_count=len(item_columns))



def describe_scores(complete, group_column):
	return complete.groupby(group_column)['total'].agg(STATS).round(2)



def main():
	validate_config(SCALE_CONFIG)
	df = pd.read_csv('data/synthetic_responses.csv', dtype=str)

	column_map = build_column_map(SCALE_CONFIG)
	df = df.rename(columns=column_map)

	normalized_map = build_normalized_map(SCALE_CONFIG)
	item_columns = list(column_map.values())

	scores, issues = clean_items(df, item_columns, normalized_map, SCALE_CONFIG)
	reverse_items(scores, SCALE_CONFIG)
	add_total(scores, item_columns)

	valid_mask = scores['total'].notna()
	invalid_mask = ~valid_mask

	valid_scores = scores[valid_mask].copy()
	excluded_count = invalid_mask.sum()
	valid_scores['Semester'] = valid_scores['Semester'].astype(int)

	print(f"Excluded participants: {excluded_count}")

	global_stats = valid_scores['total'].agg(STATS).round(2)
	stats_by_faculty = describe_scores(valid_scores, 'Faculty')
	stats_by_semester = describe_scores(valid_scores, 'Semester')
	print(global_stats)
	print(stats_by_faculty)
	print(stats_by_semester)



if __name__ == '__main__':
	main()