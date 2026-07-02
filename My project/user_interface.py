#!/usr/bin/env python3
"""
user_interface.py
-----------------
Main menu for the MED_DATA project.
"""

from pathlib import Path

from data_validator import handle_file
from sample_generator import (
    build_valid_file,
    generate_empty_file,
    generate_duplicate_ids
)
from ftp_manager import FTPClient

SAMPLE_DIR = Path("sample_data")
DOWNLOAD_DIR = Path("tmp_downloads")


# ---------------------------------------------------------
# Generate sample files
# ---------------------------------------------------------

def create_sample_files():

    SAMPLE_DIR.mkdir(exist_ok=True)

    build_valid_file(
        SAMPLE_DIR / "MED_DATA_20230603140104.csv"
    )

    generate_empty_file(
        SAMPLE_DIR / "MED_DATA_20230603140105.csv"
    )

    generate_duplicate_ids(
        SAMPLE_DIR / "MED_DATA_20230603140106.csv"
    )

    print("\n✅ Sample files created successfully.")


# ---------------------------------------------------------
# Validate local folder
# ---------------------------------------------------------

def validate_local_folder():

    if not SAMPLE_DIR.exists():
        print("\n❌ sample_data folder does not exist.")
        return

    files = list(SAMPLE_DIR.glob("*.csv"))

    if not files:
        print("\n❌ No CSV files found.")
        return

    print("\n===== Validation Results =====\n")

    for file in files:

        errors = handle_file(file)

        if errors:

            print(f"❌ {file.name}")

            for error in errors:
                print("   -", error)

        else:

            print(f"✅ {file.name} is valid")

    print("\nValidation complete.\n")


# ---------------------------------------------------------
# Download files from FTP
# ---------------------------------------------------------

def download_from_ftp():

    print("\n===== FTP Download =====")

    host = input("Host: ")
    user = input("Username: ")
    password = input("Password: ")

    ftp = FTPClient(
        host=host,
        user=user,
        passwd=password,
        remote_dir="/"
    )

    try:

        ftp.connect()

        files = ftp.list_med_files()

        if not files:
            print("\nNo MED_DATA files found.")
            ftp.close()
            return

        DOWNLOAD_DIR.mkdir(exist_ok=True)

        for filename in files:

            downloaded = ftp.download_file(
                filename,
                DOWNLOAD_DIR
            )

            print("Downloaded:", downloaded.name)

        ftp.close()

        print("\n✅ FTP download completed.")

    except Exception as e:

        print("\nFTP Error:", e)


# ---------------------------------------------------------
# Main Menu
# ---------------------------------------------------------

def main():

    while True:

        print("\n==============================")
        print(" MED_DATA Processing System")
        print("==============================")
        print("1. Generate Sample Files")
        print("2. Validate Sample Files")
        print("3. Download Files From FTP")
        print("4. Exit")

        choice = input("\nChoose an option: ")

        if choice == "1":

            create_sample_files()

        elif choice == "2":

            validate_local_folder()

        elif choice == "3":

            download_from_ftp()

        elif choice == "4":

            print("\nGoodbye!")
            break

        else:

            print("\nInvalid choice.")


if __name__ == "__main__":
    main()