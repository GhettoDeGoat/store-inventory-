# ==========================================================
#            STORE INVENTORY SYSTEM  (Terminal Version + MySQL)
# ==========================================================
# Gumagamit lang ng napag-aralan: def, input, print, int, float,
# if/elif/else, or, for loop, list, dictionary, +=, -=, //
# Dagdag: import mysql.connector para sa database
#
# BUOD NG AYOS NG CODE:
#   1. DATA        - inventory at store (dictionary)
#   2. DATABASE    - koneksyon at mga function ng MySQL
#   3. KULAY       - mga text na pampakulay sa terminal
#   4. HELPERS     - maliliit na function na pang-ayos ng itsura
#   5. SCREENS     - mga function ng bawat feature
#   6. MENU        - ang main menu at pagsisimula ng program
# ==========================================================

import mysql.connector


# ----------------------------------------------------------
# 1. DATA
# ----------------------------------------------------------

# DICTIONARY: key = pangalan ng product, value = stock at presyo
# Ito ay kopya ng laman ng database habang tumatakbo ang program
inventory = {}

# Pang-seed lang ito kapag walang laman ang database
default_products = {
}

# Ang connection at cursor ng MySQL
database = {"conn": None, "cursor": None}

# Dito iniimbak ang kita at ang mga pansamantalang sagot ng helper functions
store = {
    "sales": 0,      # kabuuang kita ngayong araw
    "picked": "",    # product na napili ng user
    "digits": 0,     # ilang numero ang isang bilang
    "pesos": 0,      # buong piso
    "cents": 0,      # sentimo
    "status": "",    # OK / KONTI NA / UBOS NA
    "color": "",     # kulay ng status
}

low_stock = 5  # kapag ganito o mas mababa, "konti na"


# ----------------------------------------------------------
# 2. DATABASE
# ----------------------------------------------------------

def connect_db():
    # Kumokonekta sa MySQL, gumagawa ng database at tables kung wala pa
    # XAMPP: walang password ang root kaya password=""
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
    )
    cur = conn.cursor()
    cur.execute("CREATE DATABASE IF NOT EXISTS store_db")
    cur.execute("USE store_db")
    cur.execute(
        "CREATE TABLE IF NOT EXISTS products ("
        "name VARCHAR(100) PRIMARY KEY, "
        "stock INT NOT NULL, "
        "price DECIMAL(10,2) NOT NULL)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS sales ("
        "id INT AUTO_INCREMENT PRIMARY KEY, "
        "product VARCHAR(100), "
        "qty INT, "
        "total DECIMAL(10,2), "
        "sold_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
    )
    conn.commit()
    database["conn"] = conn
    database["cursor"] = cur


def db_add_product(name, stock, price):
    database["cursor"].execute(
        "INSERT INTO products (name, stock, price) VALUES (%s, %s, %s)",
        (name, stock, price),
    )
    database["conn"].commit()


def db_set_stock(name, stock):
    database["cursor"].execute(
        "UPDATE products SET stock = %s WHERE name = %s", (stock, name)
    )
    database["conn"].commit()


def db_set_price(name, price):
    database["cursor"].execute(
        "UPDATE products SET price = %s WHERE name = %s", (price, name)
    )
    database["conn"].commit()


def db_delete_product(name):
    database["cursor"].execute("DELETE FROM products WHERE name = %s", (name,))
    database["conn"].commit()


def db_log_sale(name, qty, total):
    database["cursor"].execute(
        "INSERT INTO sales (product, qty, total) VALUES (%s, %s, %s)",
        (name, qty, total),
    )
    database["conn"].commit()


def seed_products():
    # Kung walang laman ang products table, ilagay ang 3 default
    cur = database["cursor"]
    cur.execute("SELECT COUNT(*) FROM products")
    count = cur.fetchone()[0]
    if count == 0:
        for name in default_products:
            db_add_product(name, default_products[name]["stock"], default_products[name]["price"])


def load_inventory():
    # Kinukuha ang lahat mula sa database papunta sa dictionary
    cur = database["cursor"]
    cur.execute("SELECT name, stock, price FROM products ORDER BY name")
    for row in cur.fetchall():
        inventory[row[0]] = {"stock": row[1], "price": float(row[2])}

    # Kita ngayong araw lang
    cur.execute("SELECT COALESCE(SUM(total), 0) FROM sales WHERE DATE(sold_at) = CURDATE()")
    store["sales"] = float(cur.fetchone()[0])


# ----------------------------------------------------------
# 3. KULAY (text lang ito para gumanda ang terminal)
# ----------------------------------------------------------

reset = "\033[0m"
bold = "\033[1m"
red = "\033[91m"
green = "\033[92m"
yellow = "\033[93m"
cyan = "\033[96m"
gray = "\033[90m"

rule = "════════════════════════════════════════════════════════════════════"


# ----------------------------------------------------------
# 4. HELPERS (pang-ayos ng itsura)
# ----------------------------------------------------------

def header(title):
    # Title ng bawat screen
    print("")
    print(cyan + rule + reset)
    print(bold + "  " + title + reset)
    print(cyan + rule + reset)


def spaces(count):
    # Nagpi-print ng bakanteng espasyo para pantay ang mga hanay
    for blank in "                                                            ":
        if count > 0:
            print(" ", end="")
            count -= 1


def count_digits(value):
    # Binibilang kung ilang numero ang laman (150 = 3)
    if value >= 100000:
        store["digits"] = 6
    elif value >= 10000:
        store["digits"] = 5
    elif value >= 1000:
        store["digits"] = 4
    elif value >= 100:
        store["digits"] = 3
    elif value >= 10:
        store["digits"] = 2
    else:
        store["digits"] = 1


def text_cell(text, width, color):
    # Nagpi-print ng text na may sakto at pantay na lapad
    used = 0
    print(color, end="")
    for letter in text:
        if used < width:
            print(letter, end="")
            used += 1
    print(reset, end="")
    spaces(width - used)


def number_cell(value, width, color):
    # Nagpi-print ng numero, nakadikit sa kanan
    count_digits(value)
    spaces(width - store["digits"])
    print(color, end="")
    print(value, end="")
    print(reset, end="")


def split_money(amount):
    # Hinahati ang halaga sa piso at sentimo (12.5 -> 12 piso, 50 sentimo)
    cents = int(amount * 100 + 0.5)
    store["pesos"] = cents // 100
    store["cents"] = cents - store["pesos"] * 100


def peso(amount):
    # Nagpi-print ng presyo na laging may 2 decimal (hal. ₱75.00)
    split_money(amount)
    print("₱", end="")
    print(store["pesos"], end="")
    print(".", end="")
    if store["cents"] < 10:
        print("0", end="")
    print(store["cents"], end="")


def peso_cell(amount, width, color):
    # Presyo na nakadikit sa kanan, para pantay ang mga decimal
    split_money(amount)
    count_digits(store["pesos"])
    spaces(width - store["digits"] - 4)
    print(color, end="")
    peso(amount)
    print(reset, end="")


def stock_status(stock):
    # Tinutukoy kung OK, konti na, o ubos na ang stock
    if stock == 0:
        store["status"] = "UBOS NA"
        store["color"] = red
    elif stock <= low_stock:
        store["status"] = "KONTI NA"
        store["color"] = yellow
    else:
        store["status"] = "OK"
        store["color"] = green


def stock_bar(stock, color):
    # Bar na nagpapakita kung gaano karami ang stock (1 kahon = 5 stock)
    filled = stock // 5
    if filled > 10:
        filled = 10
    if stock > 0 and filled == 0:
        filled = 1

    count = 0
    print(color, end="")
    for block in "----------":
        if count < filled:
            print("█", end="")
        else:
            print("░", end="")
        count += 1
    print(reset, end="")


def pause():
    print("")
    input(gray + "  Press ENTER to return to the menu..." + reset)


# --- Mga bahagi ng table ---

def table_top():
    print(cyan + "┌─────┬──────────────────────────┬───────┬────────────┬────────────┐" + reset)


def table_middle():
    print(cyan + "├─────┼──────────────────────────┼───────┼────────────┼────────────┤" + reset)


def table_bottom():
    print(cyan + "└─────┴──────────────────────────┴───────┴────────────┴────────────┘" + reset)


def left_edge():
    print(cyan + "│" + reset + " ", end="")


def divider():
    print(" " + cyan + "│" + reset + " ", end="")


def right_edge():
    print(" " + cyan + "│" + reset)


# ----------------------------------------------------------
# 5. SCREENS (mga feature)
# ----------------------------------------------------------

def view_inventory():
    header("📦  LIST OF THE PRODUCTS")
    table_top()

    # Hanay ng mga title
    left_edge()
    text_cell("NO", 3, bold)
    divider()
    text_cell("PRODUCT", 24, bold)
    divider()
    text_cell("STOCK", 5, bold)
    divider()
    text_cell("PRICE", 10, bold)
    divider()
    text_cell("STATUS", 10, bold)
    right_edge()
    table_middle()

    # Isang hanay bawat product
    number = 1
    for name in inventory:
        stock = inventory[name]["stock"]
        price = inventory[name]["price"]
        stock_status(stock)
        color = store["color"]

        left_edge()
        number_cell(number, 3, gray)
        divider()
        text_cell(name, 24, bold)
        divider()
        number_cell(stock, 5, color)
        divider()
        peso_cell(price, 10, reset)
        divider()
        text_cell("● " + store["status"], 10, color)
        right_edge()
        number += 1

    if number == 1:
        print(cyan + "│" + reset + " ", end="")
        text_cell("The inventory is empty.", 64, gray)
        print(" " + cyan + "│" + reset)

    table_bottom()
    print(gray + "  Low stock alert: ", low_stock, "or lower." + reset)


def pick_product(action):
    # Ipapakita ang listahan, tapos pipili gamit ang numero
    # Ang napili ay ilalagay sa store["picked"]
    store["picked"] = ""
    view_inventory()
    print("")
    choice = int(input(yellow + "  › Number of the product to " + action + " (0 = go back): " + reset))

    number = 1
    for name in inventory:
        if number == choice:
            store["picked"] = name
        number += 1

    if choice != 0 and store["picked"] == "":
        print(red + "  ✘ There is no product with that number." + reset)


def add_product():
    header("➕  ADD A NEW PRODUCT")
    name = input(yellow + "  › Product name: " + reset)

    exists = False
    for item in inventory:
        if item == name:
            exists = True

    if name == "":
        print(red + "  ✘ Product name cannot be empty." + reset)
    elif exists:
        print(red + "  ✘ This product is already in the inventory. Use 'Restock Product' instead." + reset)
    else:
        stock = int(input(yellow + "  › How much stock: " + reset))
        price = float(input(yellow + "  › Price per unit (₱): " + reset))

        if stock < 0 or price < 0:
            print(red + "  ✘ Stock and price cannot be negative." + reset)
        else:
            inventory[name] = {"stock": stock, "price": price}
            db_add_product(name, stock, price)          # BAGO
            print("")
            print(green + "  ✔ Product added:", name, "| Stock:", stock, "| Price: ", end="")
            peso(price)
            print(reset)


def restock_product():
    pick_product("restock")
    name = store["picked"]

    if name != "":
        amount = int(input(yellow + "  › How much to restock: " + reset))
        if amount > 0:
            inventory[name]["stock"] += amount
            db_set_stock(name, inventory[name]["stock"])  # BAGO
            print("")
            print(green + "  ✔ Okay! The stock of", name, "is now", inventory[name]["stock"], "." + reset)
        else:
            print(red + "  ✘ The amount to restock must be a positive number." + reset)


def sell_product():
    pick_product("sell")
    name = store["picked"]

    if name != "":
        stock = inventory[name]["stock"]
        price = inventory[name]["price"]

        if stock == 0:
            print(red + "  ✘ The stock for this has run out." + reset)
        else:
            print(gray + "  Available:", stock, "|", name + reset)
            qty = int(input(yellow + "  › How many to buy: " + reset))

            if qty <= 0:
                print(red + "  ✘ The quantity to buy must be a positive number." + reset)
            elif qty > stock:
                print(red + "  ✘ Insufficient stock. Only", stock, "available." + reset)
            else:
                total = qty * price
                print(bold + "  Total to pay: ", end="")
                peso(total)
                print(reset)
                payment = float(input(yellow + "  › Paid by the customer (₱): " + reset))

                # Ang + 0.001 ay pang-iwas sa maliit na error ng decimal
                if payment + 0.001 < total:
                    print(red + "  ✘ Insufficient payment. Transaction cancelled." + reset)
                else:
                    change = payment - total
                    inventory[name]["stock"] -= qty
                    store["sales"] += total
                    db_set_stock(name, inventory[name]["stock"])  # BAGO
                    db_log_sale(name, qty, total)                 # BAGO

                    print("")
                    print(green + "  ════════════════════════════════════════" + reset)
                    print(bold + "                R E S I B O" + reset)
                    print(green + "  ════════════════════════════════════════" + reset)
                    print("   Product :", name)
                    print("   Quantity  :", qty)
                    print("   Price  : ", end="")
                    peso(price)
                    print("")
                    print(gray + "  ────────────────────────────────────────" + reset)
                    print(bold + green + "   TOTAL   : ", end="")
                    peso(total)
                    print(reset)
                    print("   Paid   : ", end="")
                    peso(payment)
                    print("")
                    print("   Change   : ", end="")
                    peso(change)
                    print("")
                    print(green + "  ════════════════════════════════════════" + reset)
                    print(gray + "        Thank you! Please come back again." + reset)

                    left = inventory[name]["stock"]
                    print("")
                    if left == 0:
                        print(red + "  ⚠ WARNING: The stock for this has run out!" + reset)
                    elif left <= low_stock:
                        print(yellow + "  ⚠ WARNING:", left, "units left." + reset)


def change_price():
    pick_product("price to be changed")
    name = store["picked"]

    if name != "":
        old = inventory[name]["price"]
        print(gray + "  Current price: ", end="")
        peso(old)
        print(reset)
        new = float(input(yellow + "  › New price (₱): " + reset))

        if new < 0:
            print(red + "  ✘ The price cannot be negative." + reset)
        else:
            inventory[name]["price"] = new
            db_set_price(name, new)                     # BAGO
            print("")
            print(green + "  ✔", name, "- Price: ", end="")
            peso(old)
            print(" ➜ ", end="")
            peso(new)
            print(reset)


def delete_product():
    pick_product("be deleted")
    name = store["picked"]

    if name != "":
        confirm = input(yellow + "  › Are you sure you want to delete " + name + "? (y/n): " + reset)
        if confirm == "y" or confirm == "Y":
            inventory.pop(name)
            db_delete_product(name)                     # BAGO
            print("")
            print(green + "  ✔ Deleted:", name + reset)
        else:
            print(gray + "  The deletion did not proceed." + reset)


def summary():
    total_items = 0
    total_value = 0
    kinds = 0
    low_items = []  # LIST ng mga konti na o ubos na

    for name in inventory:
        stock = inventory[name]["stock"]
        price = inventory[name]["price"]
        kinds += 1
        total_items += stock
        total_value += stock * price
        if stock <= low_stock:
            low_items.append(name)

    header("📊  STORE SUMMARY")
    print("")
    print(cyan + "  ┃" + reset, "Kind of product :", kinds)
    print(cyan + "  ┃" + reset, "Total stock    :", total_items)
    print(cyan + "  ┃" + reset, "Value of stock   : ", end="")
    peso(total_value)
    print("")
    print(cyan + "  ┃" + reset, bold + green + "Earnings today      : ", end="")
    peso(store["sales"])
    print(reset)

    print("")
    print(bold + "  STOCK LEVEL" + reset + gray + "  (1 kahon = 5 stock)" + reset)
    print(cyan + "  ──────────────────────────────────────────────" + reset)
    for name in inventory:
        stock = inventory[name]["stock"]
        stock_status(stock)
        print("  ", end="")
        text_cell(name, 24, reset)
        print("  ", end="")
        stock_bar(stock, store["color"])
        print("  ", end="")
        number_cell(stock, 4, store["color"])
        print("")

    print("")
    print(bold + "  NEEDS TO RESTOCK" + reset)
    print(cyan + "  ──────────────────────────────────────────────" + reset)
    for item in low_items:
        print(yellow + "   ⚠", item + reset, gray + "-", inventory[item]["stock"], "units left" + reset)
    if low_items == []:
        print(green + "   ✔ No items need to be restocked." + reset)


def status_bar():
    # Maikling buod sa taas ng menu
    kinds = 0
    low = 0
    for name in inventory:
        kinds += 1
        if inventory[name]["stock"] <= low_stock:
            low += 1

    print("")
    print("  📦 Product:", kinds, "   ⚠ Low stock:", low, "   💰 Earnings today: ", end="")
    print(green, end="")
    peso(store["sales"])
    print(reset)


# ----------------------------------------------------------
# 6. MENU
# ----------------------------------------------------------

def menu_item(key, text, color):
    print(cyan + "║" + reset + "   " + color + "[" + key + "]" + reset + "  ", end="")
    text_cell(text, 58, reset)
    print(cyan + "║" + reset)


def menu():
    status_bar()
    print(cyan + "╔══════════════════════════════════════════════════════════════════╗" + reset)
    print(cyan + "║" + reset, end="")
    spaces(22)
    print(bold + "STORE INVENTORY SYSTEM" + reset, end="")
    spaces(22)
    print(cyan + "║" + reset)
    print(cyan + "╠══════════════════════════════════════════════════════════════════╣" + reset)
    menu_item("1", "View Inventory", yellow)
    menu_item("2", "Add New Product", yellow)
    menu_item("3", "Restock Product", yellow)
    menu_item("4", "Sell Product", green)
    menu_item("5", "Change Price", yellow)
    menu_item("6", "Delete Product", yellow)
    menu_item("7", "Summary", yellow)
    menu_item("0", "Exit", red)
    print(cyan + "╚══════════════════════════════════════════════════════════════════╝" + reset)
    choice = input(yellow + "  › Select a number: " + reset)

    if choice == "1":
        view_inventory()
        pause()
    elif choice == "2":
        add_product()
        pause()
    elif choice == "3":
        restock_product()
        pause()
    elif choice == "4":
        sell_product()
        pause()
    elif choice == "5":
        change_price()
        pause()
    elif choice == "6":
        delete_product()
        pause()
    elif choice == "7":
        summary()
        pause()
    elif choice == "0":
        print("")
        print(green + "  Salamat po! Paalam. 👋" + reset)
    else:
        print(red + "  ✘ Invalid selection. Please try again." + reset)

    # Babalik sa menu hangga't hindi 0 ang pinili
    if choice != "0":
        menu()


# ----------------------------------------------------------
# SIMULA NG PROGRAM
# ----------------------------------------------------------
connect_db()
seed_products()
load_inventory()
menu()
