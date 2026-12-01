
import csv
import json
import os
from datetime import datetime

CSV_FILE = "products.csv"
INVENTORY_FILE = "inventory.json"
TRANSACTIONS_FILE = "transactions.json"

def load_products():

    
    if os.path.exists(INVENTORY_FILE):
        try:
            with open(INVENTORY_FILE, "r") as file:
                products = json.load(file)

            print("Saved inventory loaded successfully.")
            return products

        except (json.JSONDecodeError, OSError) as e:
            print("Error loading inventory:", e)
            return []

   

    try:
        with open(CSV_FILE, "r", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                product = {
                    "product_id": row["product_id"],
                    "product_name": row["product_name"],
                    "price": float(row["price"]),
                    "stock": int(row["stock"])
                }

                products.append(product)

        save_inventory(products)
        print("Products imported from CSV successfully.")

    except (FileNotFoundError, ValueError, KeyError) as e:
        print("Error reading CSV:", e)

    return products


def load_transactions():

    if os.path.exists(TRANSACTIONS_FILE):
        try:
            with open(TRANSACTIONS_FILE, "r") as file:
                return json.load(file)

        except (json.JSONDecodeError, OSError) as e:
            print("Error loading transactions:", e)

    return []


def save_inventory(products):

    with open(INVENTORY_FILE, "w") as file:
        json.dump(products, file, indent=4)


def save_transactions(transactions):

    with open(TRANSACTIONS_FILE, "w") as file:
        json.dump(transactions, file, indent=4)


def display_products(products):

    print("========== AVAILABLE PRODUCTS ==========")

    print("{:<12} {:<18} {:<12} {:<10}".format(
        "Product ID", "Product Name", "Price", "Stock"
    ))

    print("-" * 55)

    for product in products:

        print("{:<12} {:<18} ₱{:<11.2f} {:<10}".format(
            product["product_id"],
            product["product_name"],
            product["price"],
            product["stock"]
        ))

    print("-" * 55)

def calculate_discount(total):

    if total < 2000:
        return 0

    elif total < 5000:
        return 0.05

    elif total < 10000:
        return 0.10

    else:
        return 0.15


def purchase_products(products, transactions):

    cart = []

    display_products(products)

    print("========== CUSTOMER PURCHASE ==========")
    print("Enter DONE when you finish selecting products.")

    while True:

        try:

            product_id = input(
                "Enter Product ID: "
            ).strip().upper()

            if product_id == "DONE":
                break

            
            product = None

            for p in products:
                if p["product_id"] == product_id:
                    product = p
                    break

            if product is None:
                raise ValueError("Product ID does not exist.")

            quantity = int(input("Enter quantity: "))

            if quantity <= 0:
                raise ValueError("Quantity must be greater than zero.")

            ordered_quantity = sum(
                item["quantity"] for item in cart
                if item["product_id"] == product_id
            )

            available = product["stock"] - ordered_quantity

            if quantity > available:
                raise ValueError(
                    f"Insufficient stock! Available: {available}"
                )

         
            item = {
                "product_id": product["product_id"],
                "product_name": product["product_name"],
                "price": product["price"],
                "quantity": quantity,
                "subtotal": product["price"] * quantity
            }

            cart.append(item)

            print("Product added to cart successfully.")

        except ValueError as e:

            print("Invalid transaction:", e)
            print("Please try again.")

    if len(cart) == 0:
        print("No products selected.")
        return

   
    total = sum(item["subtotal"] for item in cart)

    discount_rate = calculate_discount(total)

    discount_amount = total * discount_rate

    final_total = total - discount_amount

    
    print("========== ORDER SUMMARY ==========")

    for item in cart:

        print(
            f"{item['product_name']} x {item['quantity']} "
            f"= ₱{item['subtotal']:.2f}"
        )

    print("-----------------------------------")
    print(f"Total Purchase: ₱{total:.2f}")
    print(f"Discount: {discount_rate * 100:.0f}%")
    print(f"Discount Amount: ₱{discount_amount:.2f}")
    print(f"Final Amount: ₱{final_total:.2f}")

    try:

        confirm = input(
            "Confirm purchase? (YES/NO): "
        ).strip().upper()

        if confirm != "YES":
            raise ValueError("Purchase cancelled.")

      
        for item in cart:

            product = next(
                p for p in products
                if p["product_id"] == item["product_id"]
            )

            if item["quantity"] > product["stock"]:
                raise ValueError("Insufficient stock.")

      
        for item in cart:

            product = next(
                p for p in products
                if p["product_id"] == item["product_id"]
            )

            product["stock"] -= item["quantity"]

        transaction = {
            "transaction_id": datetime.now().strftime(
               
            ),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "items": cart,
            "total": round(total, 2),
            "discount_rate": discount_rate,
            "discount_amount": round(discount_amount, 2),
            "final_total": round(final_total, 2)
        }

        transactions.append(transaction)

        save_inventory(products)
        save_transactions(transactions)

        print("Purchase successful!")

        generate_receipt(transaction)

    except ValueError as e:

        print("Transaction failed:", e)

    except OSError as e:

        print("File error:", e)

def generate_receipt(transaction):

   
    print("COMPUTER ACCESSORIES RECEIPT")
    print("Transaction ID:", transaction["transaction_id"])
    print("Date:", transaction["date"])
    print("------------------------------------")

    for item in transaction["items"]:

        print(
            f"{item['product_name']} x {item['quantity']}"
        )

        print(f"Subtotal: ₱{item['subtotal']:.2f}")

    print("------------------------------------")

    print(f"Total: ₱{transaction['total']:.2f}")

    print(
        f"Discount: ₱{transaction['discount_amount']:.2f}"
    )

    print(
        f"Amount Due: ₱{transaction['final_total']:.2f}"
    )
   
    print("THANK YOU FOR YOUR PURCHASE!")
   



def restock_products(products):

    display_products(products)

    try:

        product_id = input(
            "Enter Product ID to restock: "
        ).strip().upper()

        product = next(
            (p for p in products if p["product_id"] == product_id),
            None
        )

        if product is None:
            raise ValueError("Product not found.")

        quantity = int(input("Enter quantity to add: "))

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        product["stock"] += quantity

        save_inventory(products)

        print("Stock updated successfully!")
        print("Product:", product["product_name"])
        print("Available Stock:", product["stock"])

    except ValueError as e:

        print("Invalid input:", e)

    except OSError as e:

        print("Unable to save inventory:", e)


def sales_summary(transactions):

    print("========== SALES SUMMARY ==========")

    if not transactions:
        print("No transactions available.")
        return

    total_sales = 0
    gross_sales = 0
    total_discount = 0
    total_items = 0

    product_sales = {}

    for transaction in transactions:

        gross_sales += transaction["total"]
        total_discount += transaction["discount_amount"]
        total_sales += transaction["final_total"]

        for item in transaction["items"]:

            name = item["product_name"]
            quantity = item["quantity"]

            total_items += quantity

            if name not in product_sales:
                product_sales[name] = 0

            product_sales[name] += quantity

    print("Total Transactions:", len(transactions))
    print("Total Items Sold:", total_items)

    print(f"Gross Sales: ₱{gross_sales:,.2f}")
    print(f"Total Discounts: ₱{total_discount:,.2f}")
    print(f"Net Sales: ₱{total_sales:,.2f}")

    print("========== PRODUCTS SOLD ==========")

    for name, quantity in product_sales.items():

        print(f"{name}: {quantity} units")




def main():

    products = load_products()

    transactions = load_transactions()

    while True:

       
        print(" COMPUTER ACCESSORIES INVENTORY SYSTEM")
     
        print("[1] Display Available Products")
        print("[2] Purchase Products")
        print("[3] Restock Products")
        print("[4] Sales Summary")
        print("[5] Exit")

        try:

            choice = input("Enter your choice: ").strip()

            if choice == "1":

                display_products(products)

            elif choice == "2":

                purchase_products(products, transactions)

            elif choice == "3":

                restock_products(products)

            elif choice == "4":

                sales_summary(transactions)

            elif choice == "5":

                print("Thank you for using the system!")
                print("Exiting program...")
                break

            else:

                raise ValueError("Invalid choice. Please select 1-5.")

        except ValueError as e:

            print("Error:", e)
            print("Please try again.")

        except Exception as e:

            print("Unexpected error:", e)
            print("The program will continue running.")


if __name__ == "__main__":
    main()
