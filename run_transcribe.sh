#!/bin/bash

# Check if API key is provided
if [ "$#" -ne 1 ]; then
    echo "Usage: $0 YOUR_OPENAI_API_KEY"
    echo "Example: $0 sk-abcdefg123456"
    exit 1
fi

# Set the OpenAI API key
export OPENAI_API_KEY=$1

# Run the transcription script
python transcribe.py

# Unset the API key when done
unset OPENAI_API_KEY
