"""Shared OpenAI setup."""

from __future__ import annotations

import os

from openai import OpenAI

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise EnvironmentError("OPENAI_API_KEY is required to run this project.")

client = OpenAI(api_key=api_key)
MODEL = os.getenv("AOG_MODEL", "gpt-4o-mini")
