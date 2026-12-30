import streamlit as st
import pandas as pd

from analyzer import analyze, find_missing_columns
from config import SCALE_CONFIG, validate_config


validate_config(SCALE_CONFIG)

st.title('Survey Analyzer')
st.caption('This is a descriptive tool, not a diagnostic one.')

uploaded = st.file_uploader('Upload CSV', type='csv')

if uploaded is None:
	st.write('Upload a CSV to start')
	st.stop()

try:
	df = pd.read_csv(uploaded, dtype=str)
except pd.errors.EmptyDataError:
	st.error('The file is empty.')
	st.stop()

missing = find_missing_columns(df, SCALE_CONFIG)

if missing:
	st.error('Missing columns in the file:\n\n' + '\n'.join(f"- {c}" for c in missing))
	st.stop()

analysis = analyze(df, SCALE_CONFIG)

st.metric('Total participants', analysis['metrics']['total_rows'])
st.metric('Participants analyzed', analysis['metrics']['analyzed'])
st.metric('Excluded participants', analysis['metrics']['excluded'])

st.subheader('Report')
st.code(analysis['report'])

st.subheader('Global')
st.dataframe(analysis['global_stats'])
st.subheader('By faculty')
st.dataframe(analysis['stats_by_faculty'])
st.subheader('By semester')
st.dataframe(analysis['stats_by_semester'])