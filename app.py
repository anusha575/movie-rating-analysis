from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import plotly.express as px
import plotly.io as pio
import os

app = Flask(__name__)
BASE_DIR = os.path.dirname(__file__)


def load_sample_data():
	path = os.path.join(BASE_DIR, 'data', 'movies_sample.csv')
	return pd.read_csv(path)


def make_plots(df):
	plots = {}
	# Average rating per movie (top 10)
	avg = df.groupby('title', as_index=False)['rating'].mean()
	top_avg = avg.sort_values('rating', ascending=False).head(10)
	fig1 = px.bar(top_avg, x='rating', y='title', orientation='h', title='Top 10 Movies by Average Rating')
	plots['top_avg'] = pio.to_html(fig1, include_plotlyjs='cdn', full_html=False)

	# Rating distribution
	fig2 = px.histogram(df, x='rating', nbins=10, title='Rating Distribution')
	plots['dist'] = pio.to_html(fig2, include_plotlyjs=False, full_html=False)

	# Number of ratings per movie (top 10)
	counts = df.groupby('title', as_index=False)['rating'].count().rename(columns={'rating': 'count'})
	top_count = counts.sort_values('count', ascending=False).head(10)
	fig3 = px.bar(top_count, x='count', y='title', orientation='h', title='Top 10 Movies by Number of Ratings')
	plots['top_count'] = pio.to_html(fig3, include_plotlyjs=False, full_html=False)

	return plots


@app.route('/')
def index():
	return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
	# Use uploaded file if provided, otherwise sample
	uploaded = request.files.get('file')
	if uploaded and uploaded.filename:
		try:
			df = pd.read_csv(uploaded)
		except Exception:
			return "Failed to read uploaded CSV. Ensure it has columns 'title' and 'rating'.", 400
	else:
		df = load_sample_data()

	# Basic validation
	if 'title' not in df.columns or 'rating' not in df.columns:
		return "CSV must contain 'title' and 'rating' columns.", 400

	df = df[['title', 'rating']].dropna()
	plots = make_plots(df)

	# Summary stats
	total_ratings = len(df)
	unique_movies = df['title'].nunique()
	mean_rating = df['rating'].mean()

	return render_template('results.html', plots=plots, total_ratings=total_ratings,
						   unique_movies=unique_movies, mean_rating=round(mean_rating, 2))


if __name__ == '__main__':
	app.run(debug=True, port=5000)

