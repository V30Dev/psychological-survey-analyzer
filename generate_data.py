import csv
import random
from pathlib import Path
from datetime import datetime, timedelta
from config import SCALE_CONFIG

METADATA_COLUMNS = ['Faculty', 'Semester']
FACULTIES = ['Engineering', 'Medicine', 'Law', 'Arts']
SEMESTERS = range(1, 11)
START_DATE = datetime(2026, 3, 1, 0, 0, 0)
END_DATE = datetime(2026, 4, 22, 23, 59, 0)
SEED = 42
ERROR_RATE = 0.04
EMPTY_ROW_RATE = 0.02
ERROR_TYPES = ['empty_cell', 'number_response', 'number_out_of_range', 'messy_text']



def build_header(config):
	return ['Marca temporal'] + METADATA_COLUMNS + config['item_columns']



def format_google_timestamp(moment):
	is_am = moment.hour < 12
	formatted_moment = moment.strftime("%Y/%m/%d %I:%M:%S")
	return formatted_moment + (' a. m.' if is_am else ' p. m.') + ' GMT-5'



def random_moment(start, end):
	difference = end - start
	random_seconds = random.randint(0, int(difference.total_seconds()))
	moment = start + timedelta(seconds=random_seconds)

	return moment



def generate_row(config):
	faculty = random.choice(FACULTIES)
	semester = str(random.choice(SEMESTERS))
	item_count = len(config['item_columns'])
	options = list(config['response_map'].keys())
	row = [faculty, semester]

	for _ in range(item_count):
		answer = random.choice(options)
		row.append(answer)

	return row



def write_csv(path, header, rows):
	with open(path, 'w', newline='', encoding='utf-8') as file:
		writer = csv.writer(file, quoting=csv.QUOTE_ALL)
		writer.writerow(header)
		writer.writerows(rows)



def corrupt_row(row):
	cells_affected = {}
	new_row = []
	
	if random.random() <= EMPTY_ROW_RATE:		
		return [''] * len(row), {'empty_row': 1}

	for index, item in enumerate(row):
		if index < len(METADATA_COLUMNS) or random.random() > ERROR_RATE:
			new_row.append(item)
			continue

		error = random.choice(ERROR_TYPES)
		new_item = item

		match error:
			case 'empty_cell':
				new_item = ''
			case 'number_response':
				new_item = SCALE_CONFIG['response_map'].get(item)
			case 'number_out_of_range':
				new_item = random.choice([0, 5])
			case 'messy_text':
				options = [item.upper(), " " + item + " "]
				new_item = random.choice(options)

		cells_affected[error] = cells_affected.get(error, 0) + 1
		new_row.append(new_item)

	return new_row, cells_affected



def add_errors_counts(affected, errors):
	for error, count in errors.items():
		affected[error] = affected.get(error, 0) + count



def main():
	random.seed(SEED)
	row_count = 200
	header = build_header(SCALE_CONFIG)
	timestamps = []
	rows = []
	affected = {}

	for _ in range(row_count):
		timestamps.append(random_moment(START_DATE, END_DATE))

	timestamps.sort()

	for moment in timestamps:
		row, errors = corrupt_row(generate_row(SCALE_CONFIG))
		add_errors_counts(affected, errors)
		rows.append([format_google_timestamp(moment)] + row)

	folder = Path('data')
	path = folder / 'synthetic_responses.csv'
	folder.mkdir(exist_ok=True)

	write_csv(path, header, rows)

	empty_rows = affected.get('empty_row', 0)
	damaged_cells = sum(affected.values()) - empty_rows

	print(f"Generated {len(rows)} rows in {path}")
	print(f"Cells damaged: {damaged_cells} | Empty rows: {empty_rows}")
	print(affected)



if __name__ == '__main__':
	main()