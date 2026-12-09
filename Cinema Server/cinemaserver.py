import socket # This for network communication (TCP/IP sockets)
import sqlite3 # This for interacting with the database
import json # This is for encoding/decoding data in JSON format
import os
from datetime import datetime

DATABASE_NAME = 'cinema.db'
HOST = '127.0.0.1' # The Ip address the server will listen on (localhost)
PORT = 65432 # The port number the server will listen on

def initialize_database():
    """Initialize the SQLite database with movies and sales and populates movies."""
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_NAME) # This connects to the database file
        cursor = conn.cursor() # This to create a cursor object to execute the SQL commands

        # Create a movies table
        cursor.execute(''''
        CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        cinema_room INTEGER NOT NULL CHECK(cinema_room BETWEEN 1 AND 10),
        release_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        tickets_available INTEGER NOT NULL,
        ticket_price REAL NOT NULL
        )
        ''')

        # Create a sales table
        cursor.execute(''''
            CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY,
            movie_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            number_of_tickets INTEGER NOT NULL,
            total REAL NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE
            )
            ''')

        # Populate movies table with the 100 movies
        cursor.execute("SELECT COUNT(*) FROM movies") # Check if any movies exist
        if cursor.fetchone()[0] == 0: # If count is 0, then the table is empty
            movies_data = [
                ("The Godfather", 1, "2025-06-03", "2025-07-03", 150, 15.00),
                ("The Avengers Infinity War", 2, "2025-06-05", "2025-07-05", 175, 17.50),
                ("Goodfellas", 3, "2025-06-07", "2025-07-07", 175, 17.50),
                ("Spiderman Homecoming", 4, "2025-06-09", "2025-07-07", 180, 18.00),
                ("Pulp Fiction", 5, "2025-06-11", "2025-07-11", 195, 19.50),
                ("The Dark Knight", 6, "2025-06-13", "2025-07-13", 200, 20.00),
                ("The Matrix", 7, "2025-06-15", "2025-07-15", 200, 20.00),
                ("Fight Club", 8, "2025-06-17", "2025-07-17", 220, 22.00),
                ("Forrest Gump", 9, "2025-06-19", "2025-07-19", 225, 22.50),
                ("Interstellar", 10, "2025-06-21", "2025-07-21", 200, 20.00),
            ]
            cursor.executemany('''
                INSERT INTO movies (title, cinema_room, release_date, end_date, tickets_available, ticket_price)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', movies_data)
            conn.commit() # Saves changes to the databases
            print("Movies table populate with initial data.")
        else:
            print("Movies table already populated")

    except sqlite3.Error as e:
        print(f"Database initialization error: {e}")
    finally:
        if conn:
            conn.close()

def handle_request(data):
    """Process client request and interacts with the database"""
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_NAME)
        cursor = conn.cursor()
        operation = data.get('operation') # Gets the requested operation from the clients data
        response = {"status": "error", "message": "Unknown operation or invalid data."}

        # --- Logic for each operation ---

        if operation == 'retrieve_movies':
            cursor.execute("SELECT * FROM movies")
            movies = []
            for row in cursor.fetchall():
                movies.append({ # Convert raw tuple rows into a dictionary format
                    "id": row[0],
                    "title": row[1],
                    "cinema_room": row[2],
                    "release_date": row[3],
                    "end_date": row[4],
                    "tickets_available": row[5],
                    "ticket_price": row[6]
                 })
            response = {"status": "success", "operation": "retrieve_movies", "data": movies}

        elif operation == 'add_movie':
            movie_data = data.get('movie_data')
            if movie_data:
                try:
                    cursor.execute('''
                        INSERT INTO movies (title, cinema_room, release_date, end_date, tickets_available, ticket_price)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (movie_data['title'], movie_data['cinema_room'], movie_data['release_date'], movie_data['end_date'], movie_data['tickets_available'], movie_data['ticket_price']))
                    conn.commit()
                    response = {"status": "success", "message": "Movie added successfully.", "movie_id": cursor.lastrowid}
                except sqlite3.IntegrityError as e:
                    response = {"status": "error", "message": f"Integrity error: {e}. Check cinema room or data types."}
                except KeyError as e:
                    response = {"status": "error", "message": f"Missing movie data key: {e}."}
                except Exception as e:
                    response = {"status": "error", "message": f"Failed to add movie: {e},"}
            else:
                response = {"status": "error", "message": "Movie data is missing."}

        elif operation == 'update_movie':
            movie_id = data.get('movie_id')
            new_data = data.get('new_data')
            if movie_id and new_data:
                set_clauses = []
                values = []
                for key, value in new_data.items():
                    set_clauses.append(f"{key} = ?")
                    values.append(value)
                values.append(movie_id) # For the WHERE clause

                if set_clauses:
                    try:
                        cursor.execute(f"UPDATE movies SET {', '.join(set_clauses)} WHERE id = ?", values)
                        if cursor.rowcount > 0:
                            conn.commit()
                            response = {"status": "success", "message": "Movie updated successfully."}
                        else:
                            response = {"status": "error", "message": f"Movie with ID {movie_id} not found."}
                    except sqlite3.IntegrityError as e:
                        response = {"status": "error", "message": f"Integrity error during update: {e}."}
                    except Exception as e:
                        response = {"status": "error", "message": f"Failed to update movie: {e}."}
                else:
                    response = {"status": "error", "message": "No data provided for update."}
            else:
                response = {"status": "error", "message": "Movie ID or new data missing for the update."}

        elif operation == 'delete_movie':
            movie_id = data.get('movie_id')
            if movie_id:
                try:
                    cursor.execute("DELETE FROM movies WHERE id = ?", (movie_id))
                    if cursor.rowcount > 0:
                        conn.commit()
                        response = {"status": "success", "message": "Movie deleted successfully."}
                    else:
                        response = {"status": "error", "message": "Movie with ID {movie_id} not found."}
                except Exception as e:
                    response = {"status": "error", "message": f"Failed to delete movie: {e}."}
            else:
                response = {"status": "error", "message": "Movie ID missing for deletion."}

        elif operation == 'purchase_tickets':
            movie_id = data.get('movie_id')
            customer_name = data.get('customer_name')
            number_of_tickets = data.get('number_of_tickets')

            if all([movie_id, customer_name, number_of_tickets is not None]):
                try:
                    cursor.execute("SELECT tickets_available, title_price FROM movies WHERE id = ?", (movie_id,))
                    movie_info = cursor.fetchone()

                    if movie_info:
                        tickets_available, ticket_price = movie_info
                        if number_of_tickets <= tickets_available:
                            total_cost = number_of_tickets * ticket_price
                            #Update tickets_available in the movies table
                            cursor.execute("UPDATE movies SET tickets_available = ? WHERE id = ?", (tickets_available - number_of_tickets, movie_id))
                            # Records sale in sales table
                            cursor.execute('''
                            INSERT INTO sales (movie_id, customer_name, number_of_tickets, total)
                                           VALUES (?, ?, ?, ?)''', (movie_id, customer_name, number_of_tickets, total_cost))
                            conn.commit()
                            response = {
                                "status": "success",
                                "message": "Tickets purchased successfully.",
                                "receipt_data": {
                                    "movie_id": movie_id,
                                    "customer_name": customer_name,
                                    "number_of_tickets": number_of_tickets,
                                    "total": total_cost,
                                    "movie_title": data.get('movie_title') # Added for generating recipt on client
                                }
                            }
                        else:
                            response = {"status": "error", "message": f"Not enough tickets available. Only {tickets_available} left."}
                    else:
                        response = {"status": "error", "message": f"Movie with ID {movie_id} not found." }
                except Exception as e:
                    conn.rollback() # This rollback in case of an error during the transaction
                    response = {"status": "error", "message": f"Failed to purchase tickets: {e}."}
                else:
                    response = {"status": "error", "message": "Missing data for ticket purchase."}

            else:
                response = {"status": "error", "message": "Invalid operation."}

    except sqlite3.Error as e:
        response = {"status": "error", "message": f"Database error: {e}"}
    except Exception as e:
        response = {"status": "error", "message": f"Server-side error: {e}"}
    finally:
        if conn:
            conn.close()
    return response

def start_server():
    initialize_database()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # Allow immediate reuse of port
        s.bind((HOST, PORT))
        s.listen()
        print(f"Server listening on {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            with conn:
                print(f"Connected to {addr}")
                try:
                    full_data = b""
                    while True:
                        packet = conn.recv(4096)
                        if not packet:
                            break
                        full_data += packet
                        # Simple check for end message(assuming the entire JSON fits in a few packets)
                        # For more robust solutions, consider sending message length first.
                        try:
                            decoded_data = json.loads(full_data.decode('utf-8'))
                            break # Successfully decoded, break from inner loop
                        except json.JSONDecodeError:
                            continue # Not complete JSON yet, continue receiving

                    if full_data:
                        client_request = json.loads(full_data.decode('utf-8'))
                        server_response = handle_request(client_request)
                        conn.sendall(json.dumps(server_response).encode('utf-8'))
                except json.JSONDecodeError:
                    error_response = {"status": "error", "message": "Invalid JSON recieved."}
                    conn.sendall(json.dumps(error_response).encode('uft-8'))
                except ConnectionResetError:
                    print(f"Client {addr} disconnected unexpectedly.")
                except Exception as e:
                    print(f"An unexpected error occurred during client handling: {e}")
                    error_response = {"status": "error", "message": f"Server internal error: {e}"}
                    conn.sendall(json.dumps(error_response).encode('utf-8'))

if __name__ == '__main__':
    start_server()



