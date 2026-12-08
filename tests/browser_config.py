"""Portable Chromium executable selection for local simulation scripts."""
import os
from pathlib import Path

def browser_options():
    custom = os.environ.get('TEST_BROWSER_PATH')
    if custom:
        return {'executable_path': custom}
    if Path('/usr/bin/chromium').is_file():
        return {'executable_path': '/usr/bin/chromium'}
    return {}  # Playwright-managed Chromium (including macOS).
