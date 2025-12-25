"""
Pulse Coding Assignment
Review Scraper (G2 / Capterra)

Author: Aaditya Singh
"""

import requests
from bs4 import BeautifulSoup
import argparse
import json
from datetime import datetime

def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Scrape app reviews from G2 or Capterra"
    )

    parser.add_argument(
        "--company",
        type=str,
        required=True,
        help="Company name (e.g., Slack, Zoom)"
    )

    parser.add_argument(
        "--source",
        type=str,
        choices=["g2", "capterra"],
        required=True,
        help="Review source: g2 or capterra"
    )

    parser.add_argument(
        "--start_date",
        type=str,
        required=True,
        help="Start date in YYYY-MM-DD format"
    )

    parser.add_argument(
        "--end_date",
        type=str,
        required=True,
        help="End date in YYYY-MM-DD format"
    )

    return parser.parse_args()

def validate_dates(start_date, end_date):
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Dates must be in YYYY-MM-DD format")

    if start > end:
        raise ValueError("Start date cannot be after end date")

    return start, end

def build_g2_url(company):
    company_slug = company.lower().replace(" ", "-")
    return f"https://www.g2.com/products/{company_slug}/reviews"

def fetch_html(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }

    response = requests.get(url, headers=headers, timeout=10)

    if response.status_code != 200:
        print(f"Failed to fetch page. Status code: {response.status_code}")
        return ""

    return response.text


def parse_g2_reviews(html, start_date, end_date):
    soup = BeautifulSoup(html, "html.parser")
    reviews = []

    review_cards = soup.find_all("div", class_="paper__content")

    for card in review_cards:
        try:
            title_tag = card.find("h3")
            title = title_tag.text.strip() if title_tag else "No title"

            rating_tag = card.find("span", class_="fw-semibold")
            rating = rating_tag.text.strip() if rating_tag else "N/A"

            body_tag = card.find("div", class_="js-truncate")
            body = body_tag.text.strip() if body_tag else "No review text"

            reviews.append({
                "title": title,
                "rating": rating,
                "review": body
            })

        except Exception:
            continue

    return reviews

if __name__ == "__main__":
    args = parse_arguments()
    start_date, end_date = validate_dates(args.start_date, args.end_date)

    if args.source == "g2":
        url = build_g2_url(args.company)
        print("Fetching URL:", url)

        html = fetch_html(url)

        if not html:
            print("No HTML fetched. Exiting gracefully.")
            exit(0)

        reviews = parse_g2_reviews(html, start_date, end_date)

        output_file = f"{args.company.lower()}_g2_reviews.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(reviews, f, indent=2, ensure_ascii=False)

        print(f"Reviews saved to {output_file}")
        print(f"Total reviews scraped: {len(reviews)}")
        print(json.dumps(reviews[:3], indent=2))



