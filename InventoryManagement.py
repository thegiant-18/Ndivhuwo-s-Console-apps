import sqlite3
from datetime import datetime

class Store:
    def __init__(self, db_name="pl.kits.db"):
        # Connect the database
        self.conn = sqlite3.connect(db_name)
        # Create a cursor object
        self.cursor = self.conn.cursor()
        # Create the tables
        self.create_tables()

    def create_tables(self):
        self.cursor.execute('''
    CREATE TABLE IF NOT EXISTS Product(
                            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                            product_name TEXT NOT NULL,
                            product_price REAL NOT NULL,
                            production_quantity INTEGER NOT NULL
                            )
''')
        self.cursor.execute('''
    CREATE TABLE IF NOT EXISTS Sales(
                            sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                            sales_date  TEXT NOT NULL,
                            product_name TEXT NOT NULL,
                            sales_total REAL NOT NULL
                            )
''')
        # Save the changes that were made
        self.conn.commit()

    def addProduct(self, productName, productPrice, productQuantity):
        try:
            self.cursor.execute('''
                           INSERT INTO Product (product_name, product_price, product_quantity)
                                VALUES (?, ?, ?)
''', (productName, productPrice, productQuantity))
            self.conn.commit()
            print(f"Product '{productName}' added successfully.")
        except sqlite3.Error as e:
            print(f"Error adding product: {e}")
    def removeProduct(self, productId):
        try:
            self.cursor.execute('''
                   DELETE FROM Product WHERE product_id = ?                 
''', (productId,))
            if self.cursor.rowcount > 0:
                self.conn.commit()
                print(f"Product with ID {productId} removed successfully.")
            else:
                print(f"Product with ID {productId} not found")
        except sqlite3.Error as e:
            print(f"Error removing product: {e}")  

    def updateProduct(self, productId, productName, productPrice, productQuantity):
        try:
            self.cursor.execute('''
                    UPDATE Product
                    SET product_name = ?, product_price = ? product_quantity = ?
                    WHERE product_id = ?
''', (productName, productPrice, productQuantity, productId))
            if self.cursor.rowcount > 0:
                self.conn.commit()
                print(f"Product with ID {productId} updated successfully.")
            else:
                print(f"Product with ID {productId} not found.")
        except sqlite3.Error as e:
            print(f"Error updating product: {e}")

    def displayProducts(self):
        self.cursor.execute('''
                   SELECT * FROM Product
''')
        products = self.cursor.fetchall()
        if products:
            print("\nProduct Inventory:")
            print("{:<10} {:<25} {:<15} {:<10}".format("ID", "Name", "Price", "Quantity"))
            for product in products:
                print("{:<10} {:<25} {:<15} {:<10}".format(product[0], product[1], product[2], product[3]))
        else: 
            print("No products in the inventory")
    
    def sellProduct(self, productID, quantity):
        try:
            self.cursor.execute('''
              SELECT product_name, product_price, product_quantity 
              FROM Product 
              WHERE product_id = ?                             
''', (productID,))
            product = self.cursor.fetchone()
            if product:
                productName, ProductPrice, currentQuantity = product
                if currentQuantity >= quantity and quantity > 0:
                    newQuantity = currentQuantity - quantity
                    salesTotal = ProductPrice * quantity
                    salesDate = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    self.cursor.execute('''
               UPDATE Product SET product_quantity = ? WHERE product_id = ?
''', (newQuantity, productID))
                    self.cursor.execute('''
                INSERT INTO Sales (sales_date, product_name, sales_total) VALUES (?, ?, ?)
''', (salesDate, productName, salesTotal))
                    self.conn.commit()
                    print(f"{quantity} units of '{productName}' sold successfully. Total: R{salesTotal:.2f}")
                elif quantity <= 0:
                    print("Quantity must be greater than zero.")
                else:
                    print(f"Product with ID {productID} not found.")
            else: 
                print(f"Insufficient stock available.")
        except sqlite3.Error as e:
            print(f"Error selling product: {e}")

    def close(self):
        """Closes the connection to the SQLite database."""
        self.conn.close()

def main():
    """Main funtion that runs the inventory management system."""
    store = Store()
    while True:
        print("\nPL-Kits Inventory Management")
        print("1. Add Product")
        print("2. Remove Product")
        print("3. Update Product")
        print("4. Display Products")
        print("5. Sell Product")
        print("6. Exit")

        choice = input("Enter your choice: ")

        if choice == '1':
            name = input("Enter product name: ")
            price = float(input("Enter product price: "))
            quantity = int(input("Enter product quantity: "))
            store.addProduct(name, price, quantity)
        elif choice == '2':
            productID = int(input("Enter product ID to remove: "))
            store.removeProduct(productID)
        elif choice == '3':
            productID = int(input("Enter product ID to update: "))
            name = input("Enter new product name: ")
            price = float(input("Enter new product price: "))
            quantity = int(input("Enter new product quantity: "))
            store.updateProduct(productID, name, price, quantity)
        elif choice == '4':
            store.displayProducts()
        elif choice == '5':
            productID = int(input("Enter to product to sell:"))
            quantity = int(input("Enter quantity to sell: "))
            store.sellProduct(productID, quantity)
        elif choice == '6':
            store.close()
            print("Exiting.....")
            break
        else:
            print("Invalid choice, Please try again.")

if __name__ == "__main__":
    main()



