import os
import re
import time
from pathlib import Path

import dotenv
import openai
import whisper

# Set your OpenAI API key - replace with your actual key or use environment variable
# You can set it in your environment with: export OPENAI_API_KEY='your-api-key'
dotenv.load_dotenv()
# Load the OpenAI API key from environment variable
openai.api_key = os.environ.get('OPENAI_API_KEY')



def clean_filename(filename):
    """Clean filename to be universally compatible across Windows, Linux, and Mac."""
    # Remove special characters and punctuation
    cleaned = filename
    for char in "''＂＂.,:;!？\"'\"\"()[]{}":
        cleaned = cleaned.replace(char, '')

    # Replace spaces with underscores
    cleaned = cleaned.replace(' ', '_')

    # Remove any other non-alphanumeric characters
    cleaned = re.sub(r'[^\w\-]', '', cleaned)

    # Ensure it's not too long
    if len(cleaned) > 200:
        cleaned = cleaned[:200]

    return cleaned

def get_theme_tag(transcription):
    """Use OpenAI API to identify the main biblical theme/tag from the transcription."""
    try:
        response = openai.chat.completions.create(
            model='gpt-4o-mini',
            messages=[
                {
                    'role': 'system',
                    'content': "You are an expert in biblical studies with an academic perspective."
                               "Analyze the following transcription about the Bible and identify the single most "
                               "prominent theme or tag. Choose from categories like: 'theology', 'translation', 'Paul', 'Jesus',"
                               "'general ethics', 'sexual ethics', 'slavery', 'gender', 'lgbtq', 'textual criticism', "
                               "'authority', 'prophecy', 'creation', etc. "
                               "for example, 'sermon on the mount', or 'exodus', or 'archeology', or 'gospel of thomas', or 'council of nicea.'"
                               "THESE ARE EXAMPLES. SPECIFIC EVENTS SHOULD BE CONSIDERED as canidates for tags as well. Return ONLY the tag, nothing else."
                               "Specifically do not choose an overly general theme like 'bible', 'God', or 'history'."
                               "The purpose of this exercise is to develop a corpus of many biblical studies perspectives and categorize them relevantly within the topics of biblical studies.",
                },
                {
                    'role': 'user',
                    'content': transcription,
                },
            ],
            temperature=0.3,
            max_tokens=20,
        )
        tag = response.choices[0].message.content.strip().lower()
        # Remove any quotes or periods that might be in the response
        tag = tag.replace('"', '').replace("'", '').replace('.', '')
        return tag
    except Exception as e:
        print(f'Error getting theme tag: {e}')
        return 'biblical_studies'  # Default tag if API call fails

def clean_transcript(transcription):
    """
    Use OpenAI API to clean up the transcription text
    """
    try:
        response = openai.chat.completions.create(
            model='gpt-4o-mini',
            messages=[
                {
                    'role': 'system',
                    'content': """
# IDENTITY and PURPOSE

You are an expert at cleaning up broken and, malformatted, text, for example: line breaks in weird places, etc. 

# Steps

- Read the entire document and fully understand it.
- Remove any strange line breaks that disrupt formatting.
- Add capitalization, punctuation, line breaks, paragraphs and other formatting where necessary.
- Do NOT change any content or spelling whatsoever.

# OUTPUT INSTRUCTIONS

- Output the full, properly-formatted text.
- Do not output warnings or notes—just the requested sections.

# INPUT:
""",
                },
                {
                    'role': 'user',
                    'content': transcription,
                },
            ],
            temperature=0.2,
            max_tokens=4000,
        )
        return response.choices[0].message.content.strip()
        time.sleep(15)
    except Exception as e:
        print(f'Error cleaning transcript: {e}')
        return transcription  # Return original if API call fails


def main():
    # 1) Where are we looking?
    downloads = Path('downloads')

    # 2) Load your model of choice. "small" is a reasonable trade-off.
    #    Change to "tiny", "base", "medium", "large", or e.g. "small.en" as you like.
    model = whisper.load_model('tiny')  # Load the model

    # Check if OpenAI API key is set
    if not openai.api_key:
        print('Warning: OPENAI_API_KEY environment variable not set. Tag generation and transcript cleaning will be skipped.')

    # 3) Loop through all .mp3 files
    for mp3 in downloads.glob('*.mp3'):
        stem = mp3.stem  # filename without .mp3
        clean_stem = clean_filename(stem)
        out_md = downloads / 'Dan McClellan' / f'{clean_stem}.md'

        # skip if we already did this one
        if out_md.exists():
            print(f'→ Skipping {mp3.name}, {out_md.name} already exists.')
            continue

        print(f'→ Transcribing {mp3.name} ...')
        res = model.transcribe(str(mp3), fp16=False)  # Explicitly use FP32 to avoid warnings
        transcription = res['text'].strip()

        # Only proceed with OpenAI calls if API key is set
        if openai.api_key:
            # Get the main theme/tag
            print(f'→ Identifying theme for {mp3.name} ...')
            tag = get_theme_tag(transcription)

            # Clean up the transcription
            print(f'→ Cleaning up transcription for {mp3.name} ...')
            cleaned_transcription = clean_transcript(transcription)
        else:
            tag = 'biblical_studies'  # Default tag if no API key
            cleaned_transcription = transcription

        # Format the output with YAML frontmatter
        output = f"""---
video: {stem}
creator: Dan McClellan
tags: [[{tag}]], [[dan_mcclellan]]
---

{cleaned_transcription}
"""

        # 4) Write the formatted output
        with open(out_md, 'w', encoding='utf-8') as f:
            f.write(output)

        print(f'✔ Saved {out_md.name}')

if __name__ == '__main__':
    main()
