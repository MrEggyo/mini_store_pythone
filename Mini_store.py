import sqlite3 
connection = sqlite3.connect("store.db")
cursor = connection.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS products(name TEXT UNIQUE,price INTEGER,stock INTEGER)""")
cursor.execute("DROP TABLE IF EXISTS orders")
cursor.execute("CREATE TABLE IF NOT EXISTS orders (order_id INTEGER PRIMARY KEY AUTOINCREMENT,total_price INTEGER)")
cursor.execute("CREATE TABLE IF NOT EXISTS orders_items (item_id INTEGER PRIMARY KEY AUTOINCREMENT,order_id INTEGER,product_name TEXT,quantity INTEGER,subtotal INTEGER,FOREIGN KEY (order_id) REFERENCES orders(order_id))")

cursor.execute("PRAGMA table_info(orders)")
print(f"Orders columns: {cursor.fetchall()}")

cursor.execute("SELECT COUNT(*) FROM orders")
print(f"Saved order rows: {cursor.fetchone()[0]}")
products = {}

cursor.execute("INSERT OR IGNORE INTO products VALUES (?, ?, ?)",("keyboard",3500,10))
cursor.execute("INSERT OR IGNORE INTO products VALUES (?, ?, ?)",("mouse",2600,10))
cursor.execute("INSERT OR IGNORE INTO products VALUES (?, ?, ?)",("ecran",4500,10))
cursor.execute("INSERT OR IGNORE INTO products VALUES (?, ?, ?)",("headset",5000,10))

connection.commit()


for name,price,stock in cursor.execute("SELECT * FROM products").fetchall():
     products[name] = {"price":price ,"stock":stock}


cart=[]
total= 0
def show_product():
    for product , info in products.items():
        print(f"{product}-{info['price']} DA")
    

print("Welcom to my mini store!")
show_product()

while True:
    choice = input("What do you want? (search/remove/clear/view/done/history): ").lower().strip()

    if choice == "search":
        product = input("Enter product name: ").lower().strip()

        if product in products:
            print(f"Product found")
            print(f"Price: {products[product]['price']} DA")
            print(f"Stock: {products[product]['stock']}")

            buy = input("Do you want to buy it? (yes/no): ").lower().strip()

            if buy == "yes":
                while True :
                        try:
                            quantity = int(input("Enter quantity:"))
                        except ValueError :
                            print(f"pleas enter a valid number")
                        else:
                    
                            if quantity <= 0:
                                 print(f"Not valid quantity")
                            elif quantity <= products[product]["stock"]:
                                cart.append((product, quantity))
                                products[product]["stock"] -= quantity

                                cursor.execute("UPDATE products SET stock = stock - ? WHERE name = ?", (quantity ,product))
                                connection.commit()
                                
                                print(f"Added")
                                break
                            else:
                                print(f"Not enough stock")
            elif buy == "no":
                print(f"ok maybe next time!")
            else :
                print("not valid")

        else:
            print(f"Product not found")

    
    elif choice == "remove":
        remove_product = input("what product u want to remove? : ").lower().strip()
        

        for item, quantity in cart:
            if item == remove_product:
                try :
                    remove_quantity = int(input("how many do u want to remove:"))
                except ValueError :
                            print("please enter a valid number")
                            break  

                
                if remove_quantity <= 0:
                    print(f"invalid quantity")

                elif remove_quantity > quantity:
                    print(f"you only have {quantity} in ur cart")

                else:
                    products[item]["stock"] += remove_quantity

                    cursor.execute("UPDATE products SET stock = stock + ? WHERE name = ?",(remove_quantity,item))
                    connection.commit()

                    cart.remove((item, quantity))

                    if quantity - remove_quantity > 0:
                        cart.append((item, quantity - remove_quantity))

                    print(f"removed")

                break

        else:
            print(f"product not in cart")


    elif choice == "clear" :
        for item , quantity in cart :
            products[item]["stock"]+= quantity

            cursor.execute("UPDATE products SET stock = stock + ? WHERE name = ?",(quantity,item))
        connection.commit()
        cart.clear()
        print("cleared")

    elif choice == "view" :
        cart_total=0
        total_quantity = 0
        if not cart :
            print("your cart is empty")
        else :
            print(f"-------your cart-------")
            for item,quantity in cart:
                        price = products[item]["price"]
                        subtotal = price * quantity
                        cart_total+=subtotal
                        total_quantity+=quantity
                        print(f"{item} * {quantity} = {subtotal}DA")   
            print(f"Cart total: {cart_total} DA")
            print(f"total quantity: {total_quantity}")

    elif choice == "done":
        confirme = input("confirm your order (yes/no): ").lower().strip()

        if confirme == "yes":
            if not cart :
                 print("your cart is empty")
                 continue
            
            total = 0

            print("============RECEIP============")

            for item, quantity in cart:
                price = products[item]["price"]
                subtotal = price * quantity
                
                print(f"{item} * {quantity} = {subtotal}DA")
                total += subtotal
            cursor.execute("INSERT INTO orders(total_price) VALUES (?)", (total,))
            order_id = cursor.lastrowid
            for item, quantity in cart:
                price = products[item]["price"]
                subtotal = price * quantity

                cursor.execute("INSERT INTO orders_items(order_id,product_name,quantity,subtotal) VALUES (?, ?, ?, ?)",(order_id, item, quantity, subtotal))
            connection.commit()

            
            print("------------------------------")
            print(f"your total is: {total} DA")
            print("==============================")
            print("thank you!")
            break

        elif confirme == "no":
            print(f"order cancelled, you can continue shopping")

        else: 
            print(f"invalid choice")
    elif choice == "history" :
         for order_id ,product_name,quantity,total_price in cursor.execute("SELECT * FROM orders").fetchall():
            print(f"order  #{order_id} | {product_name} | {quantity} | {total_price} DA")

         
      
connection.close()

  
