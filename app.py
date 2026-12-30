import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from analyzer import analyze, find_missing_columns, plot_distribution, plot_group_means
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
results = analysis['results']

st.metric('Total participants', analysis['metrics']['total_rows'])
st.metric('Participants analyzed', analysis['metrics']['analyzed'])
st.metric('Excluded participants', analysis['metrics']['excluded'])

st.download_button(
	label='Download results (CSV)',
	data=results.to_csv(index=False).encode('utf-8-sig'),
	file_name='results.csv',
	mime='text/csv'
)

st.subheader('Report')
st.code(analysis['report'])

st.subheader('Global')
st.dataframe(analysis['global_stats'])
fig_distribution = plot_distribution(analysis['valid_scores'], SCALE_CONFIG)
st.pyplot(fig_distribution)
plt.close(fig_distribution)

st.subheader('By faculty')
st.dataframe(analysis['stats_by_faculty'])
fig_faculty = plot_group_means(analysis['stats_by_faculty'], 'mean', 'Mean by Faculty', 'Faculty')
st.pyplot(fig_faculty)
plt.close(fig_faculty)

st.subheader('By semester')
st.dataframe(analysis['stats_by_semester'])
fig_semester = plot_group_means(analysis['stats_by_semester'], 'mean', 'Mean by Semester', 'Semester')
st.pyplot(fig_semester)
plt.close(fig_semester)


