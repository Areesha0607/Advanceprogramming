#!/usr/bin/env python3
"""
storage_file.py
---------------
Stores processed files, hashes and validation logs.
"""

from pathlib import Path
import sqlite3
import hashlib
import shutil
from datetime import datetime


class FileStore:

    def __init__(self, db_name="meddata.db", archive_dir="archive"):

        self.db_path = Path(db_name)
        self.archive_dir = Path(archive_dir)

        self.conn = sqlite3.connect(self.db_path)

        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS records(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            filehash TEXT UNIQUE,
            processed_time TEXT
        )
        """)

        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS log_entries(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            filehash TEXT,
            issues TEXT,
            guid TEXT,
            log_time TEXT
        )
        """)

        self.conn.commit()

        self.archive_dir.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------------------

    def generate_hash(self, file_path: Path):

        md5 = hashlib.md5()

        with file_path.open("rb") as file:

            while True:

                chunk = file.read(8192)

                if not chunk:
                    break

                md5.update(chunk)

        return md5.hexdigest()

    # -------------------------------------------------------

    def verify_hash(self, file_hash):

        cursor = self.conn.execute(

            "SELECT * FROM records WHERE filehash=?",

            (file_hash,)
        )

        return cursor.fetchone() is not None

    # -------------------------------------------------------

    def record_entry(self, filename, file_hash):

        self.conn.execute(

            """
            INSERT OR IGNORE INTO records
            (filename,filehash,processed_time)
            VALUES (?,?,?)
            """,

            (
                filename,
                file_hash,
                datetime.now().isoformat()
            )
        )

        self.conn.commit()

    # -------------------------------------------------------

    def backup_entry(self, source_file: Path):

        timestamp = datetime.now().strftime("%Y/%m/%d/%H%M%S")

        destination = self.archive_dir.joinpath(*timestamp.split("/"))

        destination.mkdir(parents=True, exist_ok=True)

        archived_file = destination / source_file.name

        shutil.copy2(source_file, archived_file)

        file_hash = self.generate_hash(archived_file)

        self.record_entry(
            archived_file.name,
            file_hash
        )

        return archived_file

    # -------------------------------------------------------

    def log_data(self, source_file: Path, issues, guid=None):

        file_hash = None

        if source_file.exists():

            file_hash = self.generate_hash(source_file)

        issue_text = "\n".join(issues)

        self.conn.execute(

            """
            INSERT INTO log_entries
            (filename,filehash,issues,guid,log_time)
            VALUES (?,?,?,?,?)
            """,

            (
                source_file.name,
                file_hash,
                issue_text,
                guid,
                datetime.now().isoformat()
            )
        )

        self.conn.commit()

        log_file = source_file.with_suffix(".log")

        with log_file.open("w", encoding="utf-8") as file:

            file.write(f"GUID: {guid or 'N/A'}\n\n")

            file.write("Issues:\n")

            for issue in issues:

                file.write(f"- {issue}\n")

        return log_file

    # -------------------------------------------------------

    def close(self):

        self.conn.close()