import tkinter
import base64, os
from tkinter import messagebox
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
from cryptography.fernet import Fernet

window = tkinter.Tk()
window.title("Secret Notes")
window.geometry("300x500")

image = tkinter.PhotoImage(file="image.png")
small_img = image.subsample(7, 7)
image_label = tkinter.Label(window, image=small_img)
image_label.pack()

title_label = tkinter.Label(text="Enter Your Title", font=("Arial", 10))
title_label.pack(pady=5)

title_entry = tkinter.Entry(width=30)
title_entry.pack(pady=5)

secret_label = tkinter.Label(text="Enter Your Secret", font=("Arial", 10))
secret_label.pack(pady=5)

secret_text = tkinter.Text(width=30, height=10)
secret_text.pack(pady=5)

key_label = tkinter.Label(text="Enter Your Key", font=("Arial", 10))
key_label.pack(pady=5)

key_entry = tkinter.Entry(width=30, show="*")
key_entry.pack(pady=5)

def generate_key_from_password(password: str , salt: bytes)-> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=390000,
        backend=default_backend()
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))

def save():
    title = title_entry.get()
    secret = secret_text.get("1.0", "end").strip()
    key_text = key_entry.get()

    if not title or not secret or not key_text:
        messagebox.showerror("No Title or Secret or Key entered")
        return

    salt = os.urandom(16)
    key = generate_key_from_password(key_text, salt)
    fernet = Fernet(key)

    content = f"Title: {title}\nSecret: {secret}"
    password = fernet.encrypt(content.encode())

    with open("secret.txt","ab") as file:
        file.write(salt + b"::" + password + b"\n")

    messagebox.showinfo("Success!", "The data was encrypted and saved.")

def file_read():
    password = key_entry.get()

    if not password:
        messagebox.showerror("Error!", "Please enter your key to decrypt.")
        return

    results = []
    with open("secret.txt","rb") as file:
        for line in file:
            salt, encrypted = line.strip().split(b"::")
            key = generate_key_from_password(password, salt)
            fernet = Fernet(key)
            try:
                solved = fernet.decrypt(encrypted).decode()
                results.append(solved)
            except:
                pass

    if results:
        new_window = tkinter.Toplevel(window)
        new_window.title("Decrypt Notes")

        frame = tkinter.Frame(new_window)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        scrollbar = tkinter.Scrollbar(frame)
        scrollbar.pack(side="right", fill="y")

        text_widget = tkinter.Text(new_window, width=50, height=20, wrap="word", yscrollcommand=scrollbar.set)
        text_widget.pack(side="left", fill="both", expand=True)

        scrollbar.config(command=text_widget.yview)

        text_widget.insert("1.0", "\n\n".join(results))
        text_widget.configure(state="disabled")
    else:
        messagebox.showerror("Error!", "Wrong password or no data found.")

key_button = tkinter.Button(text="Save & Encrypt", command=save)
key_button.pack(pady=5)

decrypt_button = tkinter.Button(text="Decrypt", command=file_read)
decrypt_button.pack(pady=5)


window.mainloop()