import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO
from bs4 import BeautifulSoup
import random

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

def search_and_display_image():
    query = entry.get().strip()
    if not query:
        messagebox.showinfo("Error", "Please enter a search word.")
        return

    try:
        url = f"https://www.bing.com/images/search?q={query}&form=HDRSC2"
        res = requests.get(url, headers=HEADERS, timeout=15)
        res.raise_for_status()

        soup = BeautifulSoup(res.text, "html.parser")
        images = soup.find_all("a", class_="iusc")

        if not images:
            status_label.config(text="No images found.")
            image_label.config(image="")
            return

        img_data = images[random.randint(0, min(5, len(images)-1))].get("m")
        img_url = eval(img_data)["murl"]

        img_res = requests.get(img_url, headers=HEADERS, timeout=15)
        img_res.raise_for_status()

        img = Image.open(BytesIO(img_res.content))
        img.thumbnail((300, 300))
        photo = ImageTk.PhotoImage(img)

        image_label.config(image=photo)
        image_label.image = photo
        status_label.config(text=f"Image found for: {query}")

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ---- GUI ----
root = tk.Tk()
root.title("Image Search (No API)")
root.geometry("400x500")

tk.Label(root, text="Enter a word to search for an image:").pack(pady=10)

entry = tk.Entry(root, width=30)
entry.pack(pady=5)

tk.Button(root, text="Search Image", command=search_and_display_image).pack(pady=10)

status_label = tk.Label(root, text="Enter a word and click search.", fg="gray")
status_label.pack(pady=10)

image_label = tk.Label(root)
image_label.pack(pady=10)

root.mainloop()
