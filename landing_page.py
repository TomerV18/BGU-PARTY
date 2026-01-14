# existing content (if any)
"""Landing page for BGU Party Matcher.

This Streamlit app presents a professional landing page and a questionnaire
for students to sign up for the party-matching service. It validates input,
saves submissions locally to `subscribers.csv`, and forwards data to a
configured webhook with the required API key header.

UI and styling requirements:
- Black background (#000000)
- Orange headers/labels (#FF8C00)
- Centered layout using `st.columns([1, 2, 1])`
- Left/right columns contain placeholder images
- All main content lives in the middle column

Security note:
This file contains placeholder values for `WEBHOOK_URL` and `API_KEY`.
Replace them with secure values in production and avoid committing secrets.
"""

from datetime import date, timedelta
import csv
import json
import os
import re
from typing import Dict, Tuple

import requests
import streamlit as st

# Configuration variables - replace with real values in a secure way.
WEBHOOK_URL = "https://hook.eu1.make.com/5ahuyyj8nso4cmld5stjbtnchoq04fc2"
API_KEY = "BGU2026"

SUBSCRIBERS_CSV = "subscribers.csv"


def validate_email(email: str) -> bool:
	"""Validate email using a regular expression.

	Args:
		email: Email address to validate.

	Returns:
		True if email looks valid, False otherwise.
	"""
	if not email:
		return False
	# Simple but practical regex for typical email validation.
	pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
	return re.match(pattern, email) is not None


def save_to_csv(record: Dict[str, str], filename: str = SUBSCRIBERS_CSV) -> None:
	"""Append a record to a CSV file; create the file with headers if needed.

	Args:
		record: Dictionary mapping column names to values.
		filename: CSV filename to append to.
	"""
	file_exists = os.path.isfile(filename)
	with open(filename, mode="a", newline='', encoding='utf-8') as csvfile:
		writer = csv.DictWriter(csvfile, fieldnames=list(record.keys()))
		if not file_exists:
			writer.writeheader()
		writer.writerow(record)


def send_data_to_sheets(data_dict):
    headers = {"x-make-apikey": API_KEY, "Content-Type": "application/json"}
    response = requests.post(WEBHOOK_URL, json=data_dict, headers=headers)
    response.raise_for_status()


def _local_format_date_range(drange) -> str:
	"""Format a (start, end) date tuple into DD/MM/YYYY - DD/MM/YYYY string.

	Args:
		drange: tuple or list with two date objects.

	Returns:
		Formatted string representation.
	"""
	if not drange or not isinstance(drange, (tuple, list)) or len(drange) != 2:
		return ""
	start, end = drange
	return f"{start.strftime('%d/%m/%Y')} - {end.strftime('%d/%m/%Y')}"


def main() -> None:
	"""Render the Streamlit landing page and handle form submissions.

	The UI follows the provided theme: blue background, black labels,
	centered layout with placeholder images on left and right.
	"""
	st.set_page_config(page_title="B7 Party Matcher", layout="wide")

	# Custom CSS for theme and form styling
	st.markdown(
		"""
		<style>
		/* Page background */
		.stApp, .reportview-container, .main {
			background-color: #BED6F7;
			color: #000000;
		}
		/* Headings and labels */
		h1, h2, h3, h4, label, .stTextInput > label, .stMultiSelect > label {
			color: #000000 !important;
		}
		/* Form container styling */
		.form-container {
			border-radius: 12px;
			padding: 16px;
			box-shadow: 0 0 18px rgba(0,0,0,0.18);
			background: rgba(255,255,255,0.6);
		}
		/* Buttons */
		div.stButton > button {
			background: #FF8C00;
			color: #000000;
			border-radius: 8px;
		}
		/* Input labels */
		label {
			color: #000000 !important;
		}
		/* Remove borders and shadows from inputs */
		div[data-baseweb="input"] {
			border: none !important;
			box-shadow: none !important;
		}
		div[data-baseweb="select"] {
			border: none !important;
			box-shadow: none !important;
		}
		div[data-baseweb="input"]:focus {
			border: none !important;
			box-shadow: none !important;
			outline: none !important;
		}
		div[data-baseweb="select"]:focus {
			border: none !important;
			box-shadow: none !important;
			outline: none !important;
		}
		</style>
		""",
		unsafe_allow_html=True,
	)

	# (Title moved into the centered middle column for better alignment)

	# Centered layout with placeholder images on sides
	left_col, middle_col, right_col = st.columns([1, 2, 1])
	left_img = "Party.jpg"
	right_img = "Party2.jpg"
	with left_col:
		st.image(left_img, use_container_width=True)
	with right_col:
		st.image(right_img, use_container_width=True)

	# Main content inside middle column (title centered here)
	with middle_col:
		st.markdown("<h1 style='text-align:center;color:#000000;margin-bottom:4px;'>B7 Party Matcher</h1>", unsafe_allow_html=True)
		st.markdown("<p style='text-align:center;color:#000000;margin-top:0;'>Find the right party and people to go with.</p>", unsafe_allow_html=True)
		st.markdown("<div class='form-container'>", unsafe_allow_html=True)
		st.markdown("<h2 style='color:#000000;text-align:center;'>Join the Match</h2>", unsafe_allow_html=True)

		# Build the questionnaire form
		with st.form("party_questionnaire"):
			full_name = st.text_input("Full Name", max_chars=30, help="Enter your full name (2-30 characters)")
			email = st.text_input("Email Address", help="We'll use this to notify you when a match is found")
			venue = st.multiselect("Type of Venue", options=["Bar/Pub", "Club", "House/Yard Party", "Event Space/Loft"], default=None)
			music = st.multiselect("Music Style", options=["Techno", "Mainstream", "Hip-Hop", "Trance"], default=None)
			budget = st.selectbox("Budget", options=["Free", "Up to 50 NIS", "50-100 NIS", "Over 100 NIS"])
			location = st.multiselect("Location", options=["University", "Old City", "Industrial Area", "City Center", "Everything goes - I have a car/taxi"], default=None)

			# Date range input - require start and end
			today = date.today()
			default_end = today + timedelta(days=7)
			date_range = st.date_input("Date Range (select start and end)", value=(today, default_end))

			submitted = st.form_submit_button("Create Profile")

			if submitted:
				# Validate name length
				name_ok = isinstance(full_name, str) and 2 <= len(full_name.strip()) <= 30
				email_ok = validate_email(email)
				# Validate date_range is a tuple/list of two dates
				date_ok = isinstance(date_range, (tuple, list)) and len(date_range) == 2 and date_range[0] <= date_range[1]

				errors = []
				if not name_ok:
					errors.append("Full Name must be 2-30 characters.")
				if not email_ok:
					errors.append("Please enter a valid email address.")
				if not date_ok:
					errors.append("Please select a valid start and end date.")

				if errors:
					for e in errors:
						st.error(e)
				else:
					# Prepare record
					record = {
						"full_name": full_name.strip(),
						"email": email.strip(),
						"venue": ";".join(venue) if venue else "",
						"music": ";".join(music) if music else "",
						"budget": budget,
						"location": ";".join(location) if location else "",
						"date_range": _local_format_date_range(date_range),
					}

					# Persist locally
					try:
						save_to_csv(record)
					except Exception as e:
						st.warning(f"Failed to save locally: {e}")

					# Send to webhook
					try:
						send_data_to_sheets(record)
						st.success("Awesome! Your profile is created. We'll email you when a match is found.")
						st.info("We've forwarded your submission for processing.")
					except Exception as e:
						st.success("Awesome! Your profile is created. We'll email you when a match is found.")
						st.warning(f"Webhook not sent: {e}")

		st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
	main()

