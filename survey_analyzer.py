SCALE_CONFIG = {
	'name': 'Rosenberg Self-Esteem Scale (RSES)',
	'source': 'https://www.uv.es/uipd/cuestionarios/accesolibre/EAR',
	'min_value': 1,
	'max_value': 4,
	'reversed_items': {2, 5, 8, 9, 10},
	'response_map': {
		'Strongly disagree': 1,
		'Disagree': 2,
		'Agree': 3,
		'Strongly agree': 4,
	},
	'item_columns': [
		"I feel that I am a person as worthy as others.",
		"I generally tend to think that I am a failure.",
		"I believe I have some good qualities.",
		"I am able to do things as well as most other people.",
		"I believe I don't have much to be proud of.",
		"I have a positive attitude toward myself.",
		"On the whole, I feel satisfied with myself.",
		"I wish I had more respect for myself.",
		"I really feel useless at times.",
		"Sometimes I think I'm no good at all.",
	],
}


def validate_config(config):
	min_value = config['min_value']
	max_value = config['max_value']
	items_amount = len(config['item_columns'])
	seen = set()	

	for score in config['response_map'].values():
		if score < min_value or score > max_value:
			raise ValueError(f"{score} value is not between min and max value ({min_value} - {max_value})")

	for column in config['item_columns']:
		if column in seen:
			raise ValueError(f"This item '{column}' appears twice in item_columns")
		
		seen.add(column)

	for item in config['reversed_items']:
		if item < 1 or item > items_amount:
			raise ValueError(f"Item {item} in reversed_items is out of range (1 - {items_amount})")


def reverse_score(value, min_value, max_value):
	if value < min_value or value > max_value:
		raise ValueError(f"Value {value} is out of range ({min_value}-{max_value})")

	return (max_value + min_value) - value


def build_column_map(config):
	mapped_columns = {}
	for index, item in enumerate(config['item_columns'], start=1):
		mapped_columns[item] = f"item_{index}"

	return mapped_columns



validate_config(SCALE_CONFIG)