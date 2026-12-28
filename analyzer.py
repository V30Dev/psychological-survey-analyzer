import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from pathlib import Path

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
					'number': number,
					'status': status,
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



def plot_distribution(scores, path, config):
	min_total = config['min_value'] * len(config['item_columns'])
	max_total = config['max_value'] * len(config['item_columns'])

	fig, ax = plt.subplots()
	ax.hist(scores['total'], bins=range(min_total, max_total + 2), align='left')
	ax.yaxis.set_major_locator(MaxNLocator(integer=True))
	ax.set_title('Total scores')
	ax.set_xlabel('Total score')
	ax.set_ylabel('Participants')

	fig.savefig(path)
	plt.close(fig)



def plot_group_means(stats, column, title, xlabel, path):
	fig, ax = plt.subplots()
	bars = ax.bar(stats[column].index.astype('str'), stats[column].values)

	ax.bar_label(bars)
	ax.set_title(title)
	ax.set_xlabel(xlabel)
	ax.set_ylabel('Average total score')

	fig.savefig(path)
	plt.close(fig)



def build_validation_report(df, scores, valid_scores, item_columns, issues):
	lines = []
	invalid_mask = scores['total'].isna()
	excluded_count = invalid_mask.sum()
	empty_rows, partial_rows = find_empty_rows(df, item_columns)

	lines.append('VALIDATION REPORT')
	lines.append('=================')
	lines.append(f"Rows in file: {len(df)}")
	lines.append(f"Participants analyzed: {len(valid_scores)}")
	lines.append(f"Participants excluded: {excluded_count}")
	lines.append('')

	empty_join = ', '.join(str(row) for row in empty_rows)
	partial_join = ', '.join(str(row) for row in partial_rows)

	lines.append(f"Empty rows ({len(empty_rows)}): {empty_join}")
	lines.append(f"Rows with empty cells ({len(partial_rows)}): {partial_join}")
	lines.append('')

	fixed_issues = [issue for issue in issues if issue['status'] == 'fixed']
	fixed_issues = sorted(fixed_issues, key=lambda issue: issue['row'])
	invalid_values = [issue for issue in issues if issue['status'] == 'invalid']
	invalid_values = sorted(invalid_values, key=lambda issue: issue['row'])

	lines.append(f"Invalid values ({len(invalid_values)}):")
	for value in invalid_values:
		lines.append(f"  - Row {value['row']}, {value['column']}: {value['value']!r}")

	lines.append('')
	lines.append(f"Auto-fixed values ({len(fixed_issues)}):")
	for fix in fixed_issues:
		lines.append(f"  - Row {fix['row']}, {fix['column']}: {fix['value']!r} → {fix['number']}")

	return '\n'.join(lines)



def build_results(scores, valid_mask):
	results = scores.copy()

	results['status'] = 'included'
	results.loc[~valid_mask, 'status'] = 'excluded'
	results['source_row'] = results.index + EXCEL_ROW_OFFSET
	results['total'] = results['total'].astype('Int64')

	return results[['source_row', 'Marca temporal', 'Faculty', 'Semester', 'total', 'status']]



def export_results(results, global_stats, stats_by_faculty, stats_by_semester, output_folder):
	results.to_csv(output_folder / 'results.csv', index=False, encoding='utf-8-sig')
	global_stats.to_frame(name='total').to_csv(output_folder / 'stats_global.csv', encoding='utf-8-sig')
	stats_by_faculty.to_csv(output_folder / 'stats_by_faculty.csv', encoding='utf-8-sig')
	stats_by_semester.to_csv(output_folder / 'stats_by_semester.csv', encoding='utf-8-sig')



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
	valid_scores = scores[valid_mask].copy()

	valid_scores['Semester'] = valid_scores['Semester'].astype(int)

	global_stats = valid_scores['total'].agg(STATS).round(2)
	stats_by_faculty = describe_scores(valid_scores, 'Faculty')
	stats_by_semester = describe_scores(valid_scores, 'Semester')

	output_folder = Path('output')
	output_folder.mkdir(exist_ok=True)

	plot_distribution(valid_scores, output_folder / 'totals.png', SCALE_CONFIG)
	plot_group_means(stats_by_faculty, 'mean', 'Mean by Faculty', 'Faculty', output_folder / 'mean_by_faculty.png')
	plot_group_means(stats_by_semester, 'mean', 'Mean by Semester', 'Semester', output_folder / 'mean_by_semester.png')

	report = build_validation_report(df, scores, valid_scores, item_columns, issues)
	print(report)

	results = build_results(scores, valid_mask)
	export_results(results, global_stats, stats_by_faculty, stats_by_semester, output_folder)



if __name__ == '__main__':
	main()