#!/usr/bin/env python3
"""
ftp_manager.py
--------------
Handles FTP connections and file transfers.
"""

import ftplib
import re
from pathlib import Path

MED_PATTERN = re.compile(r"^MED_DATA_\d{14}\.csv$")


class FTPClient:

    def __init__(
        self,
        host: str,
        user: str,
        passwd: str,
        port: int = 21,
        remote_dir: str = "/"
    ):
        self.host = host
        self.user = user
        self.passwd = passwd
        self.port = port
        self.remote_dir = remote_dir
        self.ftp = None

    def connect(self):
        """Connect to the FTP server."""

        self.ftp = ftplib.FTP()
        self.ftp.connect(self.host, self.port, timeout=10)
        self.ftp.login(self.user, self.passwd)

        if self.remote_dir:
            self.ftp.cwd(self.remote_dir)

    def list_med_files(self):
        """Return all MED_DATA CSV files."""

        files = self.ftp.nlst()
        return [file for file in files if MED_PATTERN.match(file)]

    def download_file(self, remote_file: str, local_dir: Path):
        """Download one file from the FTP server."""

        local_dir.mkdir(parents=True, exist_ok=True)

        local_path = local_dir / remote_file

        with local_path.open("wb") as file:
            self.ftp.retrbinary(
                f"RETR {remote_file}",
                file.write
            )

        return local_path

    def upload_file(self, local_file: Path):
        """Upload a file to the FTP server."""

        with local_file.open("rb") as file:
            self.ftp.storbinary(
                f"STOR {local_file.name}",
                file
            )

    def close(self):
        """Close the FTP connection."""

        if self.ftp is not None:
            try:
                self.ftp.quit()
            except Exception:
                self.ftp.close()