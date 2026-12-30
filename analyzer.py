import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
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



def plot_distribution(scores, config):
	min_total = config['min_value'] * len(config['item_columns'])
	max_total = config['max_value'] * len(config['item_columns'])

	fig, ax = plt.subplots()
	ax.hist(scores['total'], bins=range(min_total, max_total + 2), align='left')
	ax.yaxis.set_major_locator(MaxNLocator(integer=True))
	ax.set_title('Total scores')
	ax.set_xlabel('Total score')
	ax.set_ylabel('Participants')

	return fig



def plot_group_means(stats, column, title, xlabel):
	fig, ax = plt.subplots()
	bars = ax.bar(stats[column].index.astype('str'), stats[column].values)

	ax.bar_label(bars)
	ax.set_title(title)
	ax.set_xlabel(xlabel)
	ax.set_ylabel('Average total score')

	return fig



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



def parse_args():
	parser = argparse.ArgumentParser(description='Analyze psychological survey responses.')
	parser.add_argument(
		'csv_path',
		help='Path to the CSV exported from Google Forms'
	)
	parser.add_argument(
		'--output',
		default='output',
		help='Folder where results and charts are saved (default: output)'
	)
	return parser.parse_args()



def load_csv(path):
	try:
		return pd.read_csv(path, dtype=str)
	except FileNotFoundError:
		print(f"File not found: {path}")
	except pd.errors.EmptyDataError:
		print(f"The file is empty: {path}")
	return None



def find_missing_columns(df, config):
	expected = ['Marca temporal', 'Faculty', 'Semester'] + config['item_columns']
	return sorted(set(expected) - set(df.columns))



def analyze(df, config):
	column_map = build_column_map(config)
	df = df.rename(columns=column_map)
	item_columns = list(column_map.values())
	normalized_map = build_normalized_map(config)

	scores, issues = clean_items(df, item_columns, normalized_map, config)
	reverse_items(scores, config)
	add_total(scores, item_columns)

	valid_mask = scores['total'].notna()
	valid_scores = scores[valid_mask].copy()
	excluded = int((~valid_mask).sum())

	valid_scores['Semester'] = pd.to_numeric(valid_scores['Semester'], errors='coerce').astype('Int64')

	global_stats = valid_scores['total'].agg(STATS).round(2)
	stats_by_faculty = describe_scores(valid_scores, 'Faculty')
	stats_by_semester = describe_scores(valid_scores, 'Semester')

	report = build_validation_report(df, scores, valid_scores, item_columns, issues)
	results = build_results(scores, valid_mask)

	return {
		'report': report,
		'results': results,
		'valid_scores': valid_scores,
		'global_stats': global_stats,
		'stats_by_faculty': stats_by_faculty,
		'stats_by_semester': stats_by_semester,
		'metrics': {
			'total_rows': len(results),
			'analyzed': len(valid_scores),
			'excluded': excluded,
		},
	}



def save_figure(fig, path):
	fig.savefig(path)
	plt.close(fig)



def main():
	validate_config(SCALE_CONFIG)

	args = parse_args()
	df = load_csv(args.csv_path)

	if df is None:
		return

	missing = find_missing_columns(df, SCALE_CONFIG)

	if missing:
		print('Missing columns in the file:')
		for column in missing:
			print(f"  - {column}")
		return

	analysis = analyze(df, SCALE_CONFIG)
	print(analysis['report'])

	output_folder = Path(args.output)
	output_folder.mkdir(exist_ok=True)

	fig_distribution = plot_distribution(analysis['valid_scores'], SCALE_CONFIG)
	fig_faculty_mean = plot_group_means(
		analysis['stats_by_faculty'],
		'mean',
		'Mean by Faculty',
		'Faculty'
	)
	fig_semester_mean = plot_group_means(
		analysis['stats_by_semester'],
		'mean',
		'Mean by Semester',
		'Semester'
	)

	save_figure(fig_distribution, output_folder / 'totals.png')
	save_figure(fig_faculty_mean, output_folder / 'mean_by_faculty.png')
	save_figure(fig_semester_mean, output_folder / 'mean_by_semester.png')

	export_results(
		analysis['results'],
		analysis['global_stats'],
		analysis['stats_by_faculty'],
		analysis['stats_by_semester'],
		output_folder
	)



if __name__ == '__main__':
	main()