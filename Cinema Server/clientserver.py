import tkinter as tk # Python's standard GUI toolkit
from tkinter import ttk, messagebox # Themed Tkinter widgets for a modern look and pop-up messages
import socket # This for network communication
import json # For JSON data serialization/deserialization
import os
from datetime import datetime

HOST = '127.0.0.1' # Server IP address (matched with cinema server's HOST)
PORT = 65432 # Server port number (matched with server's PORT)

class CinemaClient(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("NewLine Cinema Client")
        self.geometry("800x600")

        self.movies = []
        self.selected_movie_id = None
        self.selected_movie_name = {}

        self.create_widgets()
        self.load_movies()

    def send_request(self, operation, data=None):
        """Send a JSON request to the server and receiver the response."""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((HOST, PORT))
                request_payload = json.dumps({"operation": operation})
                if data:
                    request_payload.update(data)

                s.sendall(json.dumps(request_payload).encode('utf-8'))

                full_response = b""
                while True:
                    packet = s.recv(4096)
                    if not packet:
                        break
                    full_response += packet
                    try:
                        decoded_response = json.loads(full_response.decode('utf-8'))
                        break # Successfully decoded, break from inner loop
                    except json.JSONDecodeError:
                        continue # Not a complete Json yet, continue receiving

                if full_response:
                    return json.load(full_response.decode('utf-8'))
                else:
                    return {"status": "error", "message": "Empty response from server."}
        except ConnectionRefusedError:
            messagebox.showerror("Connection Error", "Could not connect to the server. Please ensure the server is running. ")
            return {"status": "error", "message": "Connection refused."}
        except json.JSONDecodeError:
            messagebox.showerror("Protocol Error", "Failed to decode server response (Invalid JSON.")
            return {"status": "error", "message": "Invalid JSON response."}
        except Exception as e:
            messagebox.showerror("Network Error", f"An error occurred suring communication: {e}")
            return {"status": "error", "message": f"Network error: {e}"}

    def load_movies(self):
        """Retrieves the list of movies from the cinema server and updates dropdown."""
        response = self.send_request("retrieve_movies")
        if response and response.get("status") == "success":
            self.movies = response.get("data", [])
            self.movie_titles = [f"{m['title']} (Room {m['cinema_room']})" for m in self.movies]
            self.movie_dropdown['values'] = self.movie_titles
            if self.movie_titles:
                self.movie_dropdown.set(self.movie_titles[0])
                self.on_movie_select()
            else:
                self.movie_dropdown.set("")
                self.clear_movie_details()
        else:
            messagebox.showerror("Error", f"Failed to load movies: {response.get('message', 'Unknown error')}")
            self.movies = []
            self.movie_dropdown['values'] = []
            self.movie_dropdown.set("")
            self.clear_movie_details()

    def on_movie_select(self, event=None):
        """Updates movie details when a movie is selected from th dropdown."""
        selected_title_text = self.movie_dropdown.get()
        self.selected_movie_id = None
        self.selected_movie_data = {}
        for movie in self.movies:
            if f"{movie['title']} (Room {'cinema_room'})" == selected_title_text:
                self.selected_movie_id = movie['id']
                self.selected_movie_data = movie
                break

        if self.selected_movie_id:
            self.display_movie_details()
        else:
            self.clear_movie_details()

    def display_movie_details(self):
        """Displays details of the selected movie in the entry fields."""
        if self.selected_movie_data:
            self.title_entry.delete(0, tk.END)
            self.title_entry.insert(0, self.selected_movie_data.get('title', ''))
            self.room_entry.delete(0, tk.END)
            self.room_entry.insert(0, str(self.selected_movie_data.get('cinema_room', '')))
            self.release_date_entry.delete(0, tk.END)
            self.release_date_entry.insert(0, self.selected_movie_data.get('release_date', ''))
            self.end_date_entry.delete(0, tk.END)
            self.end_date_entry.insert(0, self.selected_movie_data.get('end_date', ''))
            self.tickets_available_label.config(text=f"Tickets Available: {self.selected_movie_data.get('tickets_available', '')}")
            self.price_entry.delete(0, tk.END)
            self.price_entry.insert(0, str(self.selected_movie_data.get('price', '')))
            self.quantity_entry.delete(0, tk.END)
            self.quantity_entry.insert(0, "1") # Default quantity
            self.calculate_total()
        else:
            self.clear_movie_details()

    def clear_movie_details(self):
        """Clears all movie detail entry fields."""
        self.title_entry.delete(0, tk.END)
        self.room_entry.delete(0, tk.END)
        self.release_date_entry.delete(0, tk.END)
        self.end_date_entry.delete(0, tk.END)
        self.tickets_available_label.config(text="Tickets Available:")
        self.price_entry.delete(0, tk.END)
        self.quantity_entry.delete(0, tk.END)
        self.total_cost_label.config(text="Total Cost:")

    def calculate_total(self):
        """Calculate and display the total cost of the tickets."""
        try:
            quantity = int(self.quantity_entry.get())
            if quantity <= 0:
                self.total_cost_label.config(text="Total Cost: R0.00")
                return

            ticket_price = float(self.price_entry.get())
            total_cost = quantity * ticket_price
            self.total_cost_label.config(test=f"Total Cost: R{total_cost:.2f}")
        except ValueError:
            self.total_cost_label.config(text="Total Cost: Invalid Price")
        except Exception as e:
            self.total_cost_label.config(text=f"Error: {e}")

    def purchase_tickets(self):
        """Self a request to the server to purchase tickets."""
        if not self.selected_movie_id:
            messagebox.showwarning("Selection Error", "Please select a movie first.")
            return

        try:
            quantity = int(self.quantity_entry.get())
            customer_name = self.customer_name.get().strip()

            if quantity <= 0:
                messagebox.showwarning("Input Error", "Number of tickets must be greater than 0.")
                return
            if not customer_name:
                messagebox.showwarning("Input Error", "Customer name cannot be empty.")
                return

            #Additional client-server check for tickets available
            if quantity > self.select_movie_data.get('tickets_available', 0):
                messagebox.showwarning("Purchase Error", "Requested tickets exceed available tickets.")
                return

            request_data = {
                "movie_id": self.selected_movie_id,
                "customer_name": customer_name,
                "number_of_tickets": quantity,
                "movie_title": self.selected_movie_data.get('title') # Send title for receipt
            }
            response = self.send_request("purchase_tickets", request_data)

            if response and response.get("status") == "success":
                messagebox.showinfo("Success", response.get("message"))
                self.generate_receipt(response.get("receipt_data"))
                self.load_movies() # Reload movies to update available tickets
            else:
                messagebox.showerror("Purchase Error", response.get("message", "Failed to purchase tickets."))
        except ValueError:
            messagebox.showerror("Input Error", "Please enter a valid number for tickets.")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred during purchase: {e}")

    def generate_receipt(self, receipt_data):
        """Generate and saves a text file receipt."""
        if not receipt_data:
            return

        movie_id = receipt_data.get('movie_id')
        customer_name = receipt_data.get('customer_name')
        number_of_tickets = receipt_data.get('number_of_tickets')
        total = receipt_data.get('total')
        movie_title = receipt_data.get('movie_title', 'Unknown Movie')

        receipt_content = f"""
-----NewLine Cinema Receipt-----
Movie ID: {movie_id}
Movie Title: {movie_title}
Customer Name: {customer_name}
Tickets Purchased: {number_of_tickets}
Total Cost: R{total:.2f}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
----------------------------------------------
"""
        filename = f"receipt_{customer_name.replace(' ', '_')}_{movie_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.txt"
        try:
            with open(filename, 'w') as f:
                f.write(receipt_content)
            messagebox.showinfo("Receipt Generated", f"Receipt saved as {filename}")
        except Exception as e:
            messagebox.showerror("Receipt Error", f"Failed to save receipt: {e}")

    def add_movie(self):
        """Sends a request to the server to add a movie."""
        try:
            title = self.title_entry.get().strip()
            room = int(self.room_entry.get())
            release_date = self.release_date_entry.get().strip()
            end_date = self.end_date_entry.get().strip()
            tickets_available = int(self.quantity_entry.get()) # Using quantity field for initial tickets
            ticket_price = float(self.price_entry.get())

            if not all([title, release_date, end_date]):
                messagebox.showwarning("Input Error", "All movie fields are required.")
                return
            if not (1 <= room <= 10):
                messagebox.showwarning("Input Error", "Cinema Room must be between 1 and 10.")
                return
            if tickets_available <= 0:
                messagebox.showwarning("Input Error", "Tickets available must be greater than 0.")
                return
            if ticket_price <= 0:
                messagebox.showwarning("input Error", "Ticket price must be greater than 0.")
                return

            # Basic date format for validation (YYYY-MM-DD)
            try:
                datetime.strptime(release_date, '%Y-%m-%d')
                datetime.strptime(end_date, '%Y-%m-%d')
            except ValueError:
                messagebox.showwarning("Input Error", "Date format must be YYYY-MM-DD.")
                return

            movie_data = {
                "title": title,
                "cinema_room": room,
                "release_date": release_date,
                "end_date": end_date,
                "tickets_available": tickets_available,
                "ticket_price": ticket_price
            }
            response = self.send_request("add_movie", {"movie_data", movie_data})

            if response and response.get("status") == "success":
                messagebox.showinfo("Success", response.get("message"))
                self.load_movies()
                self.clear_movie_details()
            else:
                messagebox.showerror("Error", response.get("message", "Failed to add movie."))
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numeric values for Room, Tickets, and Price.")
        except Exception as e:
            messagebox.showerror("Error", f"unexpected error occurred: {e}")

    def update_movie(self):
        """Send a request to the server to update an existing movie."""
        if not self.selected_movie_id:
            messagebox.showwarning("Selection Error", "Please select  movie to update.")
            return

        try:
            new_data = {}
            title = self.title_entry.get().strip()
            if title != self.selected_movie_data.get('title', ''):
                new_data['title'] = title

            room_str = self.room_entry.get()
            if room_str and int(room_str) != self.selected_movie_data.get('cinema_room', 0):
                room = int(room_str)
                if not (1 <= room <= 10):
                    messagebox.showwarning("Input Error", "Cinema Room must be between 1 and 10.")
                    return
                new_data['cinema_room'] = room

            release_date = self.release_date_entry.get().strip()
            if release_date != self.selected_movie_data.get('release_date', ''):
                try:
                    datetime.strptime(release_date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showwarning("Input Error", "Release Date format must be YYYY-MM-DD.")
                    return
                new_data['release_date'] = release_date

            end_date = self.end_date_entry.get().strip()
            if end_date != self.selected_movie_data.get('end_date', ''):
                try:
                    datetime.strptime(end_date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showwarning("Input Error", "End Date format must be YYYY-MM-DD.")
                    return
                new_data['end_date'] = end_date

            price_str = self.price_entry.get()
            if price_str and float(price_str) != self.selected_movie_data.get('ticket_price', 0.0):
                price = float(price_str)
                if price <= 0:
                    messagebox.showwarning("Input Error", "Ticket price must be greater than 0.")
                    return
                new_data['ticket_price'] = price

            # The tickets_available_label is updated by reload_movie, but if we need to manually update it
            #this logic would go here. For now, assume purchase_tickets handles it

            if not new_data:
                messagebox.showinfo("No Change", "No changes detected to update.")
                return

            request_data = {"movie_id": self.selected_movie_id, "new_data": new_data}
            response = self.send_request("update_movie", request_data)

            if response and response.get("status") == "success":
                messagebox.showinfo("Success", response.get("message"))
                self.load_movies() # Reload movies to reflect changes
            else:
                messagebox.showerror("Error", response.get("message", "Failed to update movie."))
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numeric values for Room and Price")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")

    def delete_movie(self):
        """Send a request to the server to delete a movie"""
        if not self.selected_movie_id:
            messagebox.showwarning("Selection Error", "Please select a movie to delete.")
            return

        if messagebox.askyesno("confirm Delete", f"Are you sure you want to delete movie ID {self.selected_movie_id}?"):
            response = self.send_request("delete_movie", {"movie_id": self.selected_movie_id})
            if response and response.get("status") == "success":
                messagebox.showinfo("Success", response.get("message"))
                self.load_movies() # Reload movies to remove the delete onel
            else:
                messagebox.showerror("Error", response.get("message", "Failed to delete movie."))

    def create_widgets(self):
        """Create and arrange GUI widgtes."""
        #Movie Selection Frame
        movie_selection_frame = ttk.LabelFrame(self, text="Select Movie")
        movie_selection_frame.pack(padx=10, pady=10, fill="x")

        ttk.Label(movie_selection_frame, text="Movie:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.movie_dropdown = ttk.Combobox(movie_selection_frame, state="readonly", width=50)
        self.movie_dropdown.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.movie_dropdown.bind("<<ComboboxSelected>>", self.on_movie_select)

        #Movie Details and Management Frame
        movie_details_frame = ttk.LabelFrame(self, text="Movie Details / Management")
        movie_details_frame.pack(padx=10, pady=10, fill="x")

        ttk.Label(movie_details_frame, text="Title:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.title_entry = ttk.Entry(movie_details_frame, width=40)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(movie_details_frame, text="Cinema Room (1-10):").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.room_entry = ttk.Entry(movie_details_frame, width=10)
        self.room_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        ttk.Label(movie_details_frame, text="Release Date (YYYY-MM-DD):").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.release_date_entry = ttk.Entry(movie_details_frame, width=20)
        self.release_date_entry.grid(row=2, column=0, padx=5, pady=5, sticky="w")

        ttk.Label(movie_details_frame, text="End Date (YYYY-MM-DD):").grid(row=3, colunm=0, padx=5, pady=5, sticky="w")
        self.end_date_entry = ttk.Entry(movie_details_frame, width=20)
        self.end_date_entry.grid(row=3, column=0, padx=5, pady=5, sticky="w")

        ttk.Label(movie_details_frame, text="Ticket Price (R):").grid(row=4, column=0, padx=5, pady=5, sticky="w")
        self.price_entry = ttk.Entry(movie_details_frame, width=15)
        self.price_entry.grid(row=4, column=1, padx=5, pady=5, sticky="w")

        self.tickets_available_label = ttk.Label(movie_details_frame, text="Ticket Available: ")
        self.tickets_available_label.grid(row=5, column=0, padx=5, pady=5, sticky="w")

        # Ticket Purchase Frame
        purchase_frame = ttk.LabelFrame(self, text="Purchase Tickets")
        purchase_frame.pack(padx=10, pady=10, fill="x")

        ttk.Label(purchase_frame, text="Quantity:"). grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.quantity_entry = ttk.Entry(purchase_frame, width=10)
        self.quantity_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        self.quantity_entry.bind("<KeyRelease>", lambda event: self.calculate_total())

        ttk.Label(purchase_frame, text="Customer Name:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.customer_name_entry = ttk.Entry(purchase_frame, width=30)
        self.customer_name_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        self.total_cost_label = ttk.Label(purchase_frame, text="Total Cost: R0.00", font=('TkDefaultFont', 10, 'bold'))
        self.total_cost_label.grid(row=2, column=0, padx=5, pady=5, sticky="w")

        purchase_button = ttk.Button(purchase_frame, text="Purchase Tickets", command=self.purchase_tickets)
        purchase_button.grid(row=3, column=0, padx=5, pady=5, sticky="w")

        #Action Button Frame
        action_buttons_frame = ttk.Frame(self)
        action_buttons_frame.pack(padx=10, pady=10, fill="x")

        add_button = ttk.Button(action_buttons_frame, text="Add New Movie", command=self.add_movie)
        add_button.pack(side=tk.LEFT, padx=5, expand=True)

        update_button = ttk.Button(action_buttons_frame, text="Update Movie", command=self.update_movie)
        update_button.pack(side=tk.LEFT, padx=5, expand=True)

        delete_button = ttk.Button(action_buttons_frame, text="Delete Movie", command=self.delete_movie)
        delete_button.pack(side=tk.LEFT, padx=5, expand=True)

if __name__ == "__main__":
    app = CinemaClient()
    app.mainloop()












