def reverse_score(value, min_value, max_value):
	if value < min_value or value > max_value:
		raise ValueError(f"Value {value} is out of range ({min_value}-{max_value})")

	return (max_value + min_value) - value


def build_column_map(config):
	mapped_columns = {}
	for index, item in enumerate(config['item_columns'], start=1):
		mapped_columns[item] = f"item_{index}"

	return mapped_columns