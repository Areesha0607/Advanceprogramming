#!/usr/bin/env python3
"""
log_manager.py
--------------
Handles logging of validation errors.
"""

import requests


class LogHandler:

    ENDPOINT = "https://www.uuidtools.com/api/generate/v1"

    def __init__(self, store):
        self.store = store

    def get_guid(self):
        """Get a GUID from the API. Returns None if unavailable."""

        try:
            response = requests.get(self.ENDPOINT, timeout=5)

            if response.status_code == 200:
                data = response.json()

                if isinstance(data, list) and len(data) > 0:
                    return data[0]

        except Exception:
            pass

        return None

    def log_entry(self, file_path, issues, use_api=False):
        """
        Save a validation log and return the GUID used.
        """

        guid = None

        if use_api:
            guid = self.get_guid()

        self.store.log_data(file_path, issues, guid)

        if guid:
            return guid

        return f"LOCAL-{file_path.stem}" 
        