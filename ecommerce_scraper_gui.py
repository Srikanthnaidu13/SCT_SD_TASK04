import requests
from bs4 import BeautifulSoup
import pandas as pd
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading

# Function to scrape data
def scrape_data(keyword, pages, tree, progress):
    products = []
    base_url = "https://books.toscrape.com/catalogue/page-{}.html"
    
    try:
        for page in range(1, pages + 1):
            url = base_url.format(page)
            response = requests.get(url)
            soup = BeautifulSoup(response.text, "html.parser")

            items = soup.find_all("article", class_="product_pod")
            for item in items:
                name = item.h3.a["title"]
                price = item.find("p", class_="price_color").text
                rating = item.p["class"][1]  # rating is in class
                products.append([name, price, rating])

                # Insert into Treeview live
                tree.insert("", tk.END, values=(name, price, rating))

            progress["value"] = (page / pages) * 100
            root.update_idletasks()

        df = pd.DataFrame(products, columns=["Name", "Price", "Rating"])
        global scraped_df
        scraped_df = df
        messagebox.showinfo("Success", "Scraping completed!")

    except Exception as e:
        messagebox.showerror("Error", str(e))

# Save CSV function
def save_csv():
    if scraped_df is not None:
        file_path = filedialog.asksaveasfilename(defaultextension=".csv",
                                                 filetypes=[("CSV files", "*.csv")])
        if file_path:
            scraped_df.to_csv(file_path, index=False)
            messagebox.showinfo("Saved", f"Data saved to {file_path}")
    else:
        messagebox.showwarning("No Data", "Please scrape data first!")

# Start scrape thread
def start_scrape():
    keyword = keyword_entry.get()
    try:
        pages = int(pages_entry.get())
    except ValueError:
        messagebox.showerror("Invalid Input", "Pages must be a number")
        return

    # Clear old data
    for row in tree.get_children():
        tree.delete(row)

    threading.Thread(target=scrape_data, args=(keyword, pages, tree, progress)).start()

# GUI Setup
root = tk.Tk()
root.title("E-Commerce Scraper")
root.geometry("800x500")
root.configure(bg="#f4f4f4")

scraped_df = None

# Title
title_label = tk.Label(root, text="E-Commerce Product Scraper",
                       font=("Arial", 18, "bold"), bg="#f4f4f4", fg="#333")
title_label.pack(pady=10)

# Input Frame
frame = tk.Frame(root, bg="#f4f4f4")
frame.pack(pady=5)

tk.Label(frame, text="Keyword:", font=("Arial", 12), bg="#f4f4f4").grid(row=0, column=0, padx=5)
keyword_entry = tk.Entry(frame, font=("Arial", 12), width=20)
keyword_entry.grid(row=0, column=1, padx=5)

tk.Label(frame, text="Pages:", font=("Arial", 12), bg="#f4f4f4").grid(row=0, column=2, padx=5)
pages_entry = tk.Entry(frame, font=("Arial", 12), width=5)
pages_entry.grid(row=0, column=3, padx=5)

scrape_btn = tk.Button(frame, text="Scrape", font=("Arial", 12, "bold"),
                       bg="#4CAF50", fg="white", command=start_scrape)
scrape_btn.grid(row=0, column=4, padx=10)

save_btn = tk.Button(frame, text="Save CSV", font=("Arial", 12, "bold"),
                     bg="#2196F3", fg="white", command=save_csv)
save_btn.grid(row=0, column=5, padx=10)

# Table
columns = ("Name", "Price", "Rating")
tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=200)
tree.pack(pady=10)

# Progress Bar
progress = ttk.Progressbar(root, orient="horizontal", length=500, mode="determinate")
progress.pack(pady=10)

root.mainloop()
