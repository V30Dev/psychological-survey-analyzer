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


def reverse_score(value, min_value, max_value):
	if not min_value <= value <= max_value:
		raise ValueError(f"Value {value} is out of range ({min_value}-{max_value})")

	return (max_value + min_value) - value


def build_column_map(config):
	mapped_columns = {}
	for index, item in enumerate(config['item_columns'], start=1):
		mapped_columns[item] = f"item_{index}"

	return mapped_columns


print(build_column_map(SCALE_CONFIG))