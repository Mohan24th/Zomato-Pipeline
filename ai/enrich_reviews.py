
import os
import json
import snowflake.connector

from openai import OpenAI, RateLimitError
from dotenv import load_dotenv


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv(override=True)

MODEL = "gpt-4o-mini"

SAMPLE_N = 5

TOPICS = [
    "food quality",
    "delivery",
    "pricing",
    "service",
    "packaging",
    "other"
]


# ==========================================
# 2. OPENAI INITIALIZATION
# ==========================================

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError(
        "OPENAI_API_KEY not found. Check your .env file."
    )

print("OpenAI API key loaded:", bool(api_key))
print("API key prefix:", api_key[:12])

client = OpenAI(api_key=api_key)


# ==========================================
# 3. SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = f"""
You classify customer reviews for a food delivery app.

For the review you are given, return:

- sentiment_label: positive, negative, or neutral
- sentiment_score: a number between -1.0 and 1.0
- topic: one of {TOPICS}
- key_issue: a short phrase of 6 words or less
  describing the main issue in the review.
  If there is no issue, return null.

Reply as JSON in this exact format:

{{
    "sentiment_label": "<sentiment_label>",
    "sentiment_score": <sentiment_score>,
    "topic": "<topic>",
    "key_issue": "<key_issue>"
}}
"""


# ==========================================
# 4. SNOWFLAKE CONNECTION
# ==========================================

def get_connection():

    return snowflake.connector.connect(

        user=os.getenv("SNOWFLAKE_USER"),

        password=os.getenv("SNOWFLAKE_PASSWORD"),

        account=os.getenv("SNOWFLAKE_ACCOUNT"),

        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),

        database=os.getenv("SNOWFLAKE_DATABASE"),

        schema=os.getenv("SNOWFLAKE_SCHEMA"),

        enable_server_session_keep_alive_auto_detection=False

    )


# ==========================================
# 5. CREATE OUTPUT TABLE
# ==========================================

def create_output_table(cursor):

    cursor.execute("""
        CREATE SCHEMA IF NOT EXISTS ZOMATO.AI
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ZOMATO.AI.REVIEW_ENRICHED (

            REVIEW_ID STRING,

            SENTIMENT_LABEL STRING,

            SENTIMENT_SCORE FLOAT,

            TOPIC STRING,

            KEY_ISSUE STRING,

            MODEL STRING,

            ENRICHED_AT TIMESTAMP_LTZ DEFAULT CURRENT_TIMESTAMP()

        )
    """)


# ==========================================
# 6. FETCH UNPROCESSED REVIEWS
# ==========================================

def get_reviews_to_enrich(cursor):

    cursor.execute(f"""
        SELECT
            R.REVIEW_ID,
            R.COMMENT

        FROM ZOMATO.RAW.REVIEWS R

        WHERE R.COMMENT IS NOT NULL

        AND NOT EXISTS (

            SELECT 1

            FROM ZOMATO.AI.REVIEW_ENRICHED E

            WHERE E.REVIEW_ID = R.REVIEW_ID

        )

        ORDER BY R.REVIEW_ID

        LIMIT {SAMPLE_N}

    """)

    return cursor.fetchall()


# ==========================================
# 7. CLASSIFY REVIEW USING OPENAI
# ==========================================

def classify_review(comment):

    response = client.chat.completions.create(

        model=MODEL,

        temperature=0,

        response_format={"type": "json_object"},

        messages=[

            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },

            {
                "role": "user",
                "content": comment
            }

        ]

    )

    answer = response.choices[0].message.content

    labels = json.loads(answer)

    # Validate model response

    if labels["sentiment_label"] not in [
        "positive", "negative", "neutral"
    ]:
        raise ValueError("Invalid sentiment label")

    if labels["topic"] not in TOPICS:
        raise ValueError("Invalid topic")

    score = float(labels["sentiment_score"])

    if not -1.0 <= score <= 1.0:
        raise ValueError("Invalid sentiment score")

    return labels


# ==========================================
# 8. SAVE RESULTS TO SNOWFLAKE
# ==========================================

def save_results(cursor, results):

    print(
        f"Saving {len(results)} enriched reviews to Snowflake..."
    )

    cursor.executemany("""

        INSERT INTO ZOMATO.AI.REVIEW_ENRICHED

        (
            REVIEW_ID,
            SENTIMENT_LABEL,
            SENTIMENT_SCORE,
            TOPIC,
            KEY_ISSUE,
            MODEL
        )

        VALUES (%s, %s, %s, %s, %s, %s)

    """, results)


# ==========================================
# 9. MAIN PIPELINE
# ==========================================

def main():

    print("\nConnecting to Snowflake...")

    with get_connection() as conn:

        with conn.cursor() as cursor:

            create_output_table(cursor)

            reviews = get_reviews_to_enrich(cursor)

            if not reviews:

                print("No new reviews to enrich.")

                return

            print(
                f"\nEnriching {len(reviews)} reviews...\n"
            )

            results = []

            for review_id, comment in reviews:

                print(
                    f"Classifying review {review_id}: {comment}"
                )

                try:

                    labels = classify_review(comment)

                    print(
                        f"Labels for review {review_id}: {labels}"
                    )

                    results.append((

                        review_id,

                        labels["sentiment_label"],

                        float(labels["sentiment_score"]),

                        labels["topic"],

                        labels["key_issue"],

                        MODEL

                    ))

                except RateLimitError as e:

                    if getattr(e, "code", None) == "insufficient_quota":

                        print("\nOpenAI API credits exhausted.")

                        print(
                            "Stopping enrichment. No more API calls."
                        )

                        break

                    print(f"API rate limit error: {e}")

                    break

                except Exception as e:

                    print(
                        f"Error classifying review {review_id}: {e}"
                    )

            # Save successfully classified reviews

            if results:

                save_results(cursor, results)

                conn.commit()

                print(
                    f"\nSuccessfully saved {len(results)} reviews."
                )

            else:

                print("\nNo reviews were successfully classified.")


# ==========================================
# 10. EXECUTION
# ==========================================

if __name__ == "__main__":

    try:

        main()

    except Exception as e:

        print(f"\nPipeline failed: {e}")
