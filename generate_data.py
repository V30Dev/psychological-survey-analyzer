import csv
import random
from pathlib import Path
from config import SCALE_CONFIG

FACULTIES = ['Engineering', 'Medicine', 'Law', 'Arts']
SEMESTERS = range(1, 11)
SEED = 42



def build_header(config):	 
	return ['Faculty', 'Semester'] + config['item_columns']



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
	row_count = 200
	random.seed(SEED)
	header = build_header(SCALE_CONFIG)
	rows = []

	for _ in range(row_count):
		rows.append(generate_row(SCALE_CONFIG))

	folder = Path('data')
	path = folder / 'synthetic_responses.csv'
	folder.mkdir(exist_ok=True)
	
	write_csv(path, header, rows)
	print(f"Generated {len(rows)} rows in {path}")



if __name__ == '__main__':
	main()