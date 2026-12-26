#!/usr/bin/env python3
"""
Clickdy automatic news publisher.

Every run it reads configured RSS/Atom feeds, skips seen/duplicate items,
uses Gemini or Groq to prepare a short factual brief, and writes eligible
articles directly to posts/<slug>.json for the blog builder to publish.
"""
import difflib
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, read_json, sanitize_html, slugify, write_json  # noqa: E402

CONFIG_PATH = os.path.join(ROOT, "scripts", "feeds.json")
POSTS_DIR = os.path.join(ROOT, "posts")
SEEN_PATH = os.path.join(ROOT, "data", "seen.json")
USER_AGENT = "Mozilla/5.0 (compatible; ClickdyNewsBot/1.0)"


class AuthError(Exception):
    """Every configured AI key was rejected (or none is set)."""