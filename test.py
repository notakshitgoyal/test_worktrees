"""Password Manager Application

This script provides a simple graphical password manager that stores credentials
in an encrypted SQLite database. It uses the `cryptography` library to encrypt
passwords with a symmetric key stored in ``key.key``. The GUI is built with
Tkinter and offers functionality to add, retrieve, and delete credentials.
"""

import sqlite3
from cryptography.fernet import Fernet
import os
import tkinter as tk
from tkinter import messagebox, simpledialog


def generate_key() -> None:
    """Generate a symmetric encryption key and save it to ``key.key``.

    The key is generated only if the file does not already exist. This function
    is intended to be run once during the first execution of the program.
    """
    if not os.path.exists("key.key"):
        key = Fernet.generate_key()
        with open("key.key", "wb") as key_file:
            key_file.write(key)

# Ensure the encryption key exists before loading it.
generate_key()


def load_key() -> bytes:
    """Load the symmetric encryption key from ``key.key``.

    Returns:
        bytes: The raw key used for encryption and decryption.
    """
    with open("key.key", "rb") as key_file:
        return key_file.read()

# Load the key and create a Fernet cipher instance.
encryption_key = load_key()
cipher = Fernet(encryption_key)


def initialize_db() -> None:
    """Create the ``credentials`` table in ``passwords.db`` if it does not exist.

    The table stores an auto‑incrementing ``id``, the ``website`` name, the
    ``username`` and the encrypted ``password``.
    """
    connection = sqlite3.connect("passwords.db")
    cursor = connection.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS credentials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            website TEXT NOT NULL,
            username TEXT NOT NULL,
            password TEXT NOT NULL
        )
        """
    )
    connection.commit()
    connection.close()

# Ensure the database schema is ready.
initialize_db()


def add_password_to_db(website: str, username: str, password: str) -> None:
    """Encrypt and store a new credential in the database.

    Args:
        website: The website or service name.
        username: The username associated with the credential.
        password: The plaintext password to encrypt and store.
    """
    encrypted_password = cipher.encrypt(password.encode())
    connection = sqlite3.connect("passwords.db")
    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT INTO credentials (website, username, password) VALUES (?, ?, ?)
        """,
        (website, username, encrypted_password),
    )
    connection.commit()
    connection.close()


def retrieve_password_from_db(website: str):
    """Fetch the stored username and encrypted password for a given website.

    Args:
        website: The website to look up.

    Returns:
        tuple[str, bytes] | None: ``(username, encrypted_password)`` if found,
        otherwise ``None``.
    """
    connection = sqlite3.connect("passwords.db")
    cursor = connection.cursor()
    cursor.execute(
        """
        SELECT username, password FROM credentials
        WHERE website = ?
        """,
        (website,),
    )
    result = cursor.fetchone()
    connection.close()
    return result


def delete_password_from_db(website: str) -> None:
    """Remove all credentials associated with the specified website.

    Args:
        website: The website whose credentials should be deleted.
    """
    connection = sqlite3.connect("passwords.db")
    cursor = connection.cursor()
    cursor.execute(
        """
        DELETE FROM credentials
        WHERE website = ?
        """,
        (website,),
    )
    connection.commit()
    connection.close()


def add_password() -> None:
    """Prompt the user for credential details and store them.

    This function is bound to the "Add Password" button in the GUI.
    """
    website = simpledialog.askstring("Add Password", "Enter website:")
    username = simpledialog.askstring("Add Password", "Enter username:")
    password = simpledialog.askstring("Add Password", "Enter password:")

    if website and username and password:
        add_password_to_db(website, username, password)
        messagebox.showinfo("Success", f"Password for {website} added successfully!")
    else:
        messagebox.showerror("Error", "All fields are required!")


def retrieve_password() -> None:
    """Prompt for a website and display the stored credentials.

    Decrypts the password before showing it to the user.
    """
    website = simpledialog.askstring("Retrieve Password", "Enter website:")

    if website:
        result = retrieve_password_from_db(website)
        if result:
            username, encrypted_password = result
            decrypted_password = cipher.decrypt(encrypted_password).decode()
            messagebox.showinfo(
                "Password Retrieved",
                f"Website: {website}\nUsername: {username}\nPassword: {decrypted_password}",
            )
        else:
            messagebox.showerror("Error", f"No credentials found for {website}!")
    else:
        messagebox.showerror("Error", "Website is required")


def delete_password() -> None:
    """Prompt for a website and delete its stored credentials if they exist.
    """
    website = simpledialog.askstring("Delete Password", "Enter website:")

    if website:
        result = retrieve_password_from_db(website)
        if result:
            delete_password_from_db(website)
            messagebox.showinfo("Success", f"Credentials for {website} deleted.")
        else:
            messagebox.showerror("Error", f"No credentials found for {website}!")
    else:
        messagebox.showerror("Error", "Website is required!")


def main() -> None:
    """Create and run the Tkinter GUI for the password manager.
    """
    root = tk.Tk()
    root.title("Password Manager")
    root.geometry("300x200")

    tk.Label(root, text="Password Manager", font=("Helvetica", 16)).pack(pady=10)

    tk.Button(root, text="Add Password", width=20, command=add_password).pack(pady=5)
    tk.Button(root, text="Retrieve Password", width=20, command=retrieve_password).pack(pady=5)
    tk.Button(root, text="Delete Password", width=20, command=delete_password).pack(pady=5)
    tk.Button(root, text="Exit", width=20, command=root.quit).pack(pady=10)

    root.mainloop()


if __name__ == "__main__":
    main()