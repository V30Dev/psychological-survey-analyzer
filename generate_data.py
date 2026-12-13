import csv
import random
from pathlib import Path
from datetime import datetime, timedelta
from config import SCALE_CONFIG


FACULTIES = ['Engineering', 'Medicine', 'Law', 'Arts']
SEMESTERS = range(1, 11)
START_DATE = datetime(2026, 3, 1, 0, 0, 0)
END_DATE = datetime(2026, 4, 22, 23, 59, 0)
SEED = 42



def build_header(config):
	return ['Marca temporal', 'Faculty', 'Semester'] + config['item_columns']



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



def main():
	random.seed(SEED)
	row_count = 200
	header = build_header(SCALE_CONFIG)
	timestamps = []
	rows = []

	for _ in range(row_count):
		timestamps.append(random_moment(START_DATE, END_DATE))

	timestamps.sort()

	for moment in timestamps:
		rows.append([format_google_timestamp(moment)] + generate_row(SCALE_CONFIG))

	folder = Path('data')
	path = folder / 'synthetic_responses.csv'
	folder.mkdir(exist_ok=True)

	write_csv(path, header, rows)
	print(f"Generated {len(rows)} rows in {path}")



if __name__ == '__main__':
	main()