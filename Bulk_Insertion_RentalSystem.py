import mysql.connector
from faker import Faker
import random
from datetime import timedelta
import uuid

fake = Faker()

# -------------------------------
# Database connection
# -------------------------------
def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="",
        port=3306,
        database="project_test"
    )

# -------------------------------
# 1. Generate Addresses (batch insert)
# -------------------------------
def generate_addresses(n=50):
    conn = get_connection()
    cursor = conn.cursor()

    data = []
    for _ in range(n):
        country = fake.country()
        province = fake.state()
        city = fake.city()
        district = fake.city_suffix()
        street = fake.street_address()
        postal_code = fake.postcode()
        data.append((country, province, city, district, street, postal_code))

    cursor.executemany("""
        INSERT INTO addresses (country, province, city, district, street, postal_code)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, data)

    # Collect inserted IDs
    first_id = cursor.lastrowid
    conn.commit()

    addresses = list(range(first_id, first_id + n)) if first_id else []
    cursor.close()
    conn.close()

    print(f"Inserted {n} addresses")
    return addresses

# -------------------------------
# 2. Generate Customers (batch insert)
# -------------------------------
def generate_customers(addresses, n=100):
    conn = get_connection()
    cursor = conn.cursor()

    data = []
    for _ in range(n):
        address_id = random.choice(addresses)
        first_name = fake.first_name()
        last_name = fake.last_name()
        dob = fake.date_of_birth(minimum_age=18, maximum_age=70)
        gender = random.choice(['Male', 'Female'])
        phone = fake.phone_number()[:20]  # truncate to fit VARCHAR(20)
        email = fake.email()
        reg_date = fake.date_between(start_date='-5y', end_date='today')
        data.append((address_id, first_name, last_name, dob, gender, phone, email, reg_date))

    cursor.executemany("""
        INSERT INTO customers (address_id, first_name, last_name, dob, gender, phone_number, email, registration_date)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, data)

    first_id = cursor.lastrowid
    conn.commit()

    customers = list(range(first_id, first_id + n)) if first_id else []
    cursor.close()
    conn.close()

    print(f"Inserted {n} customers")
    return customers

# -------------------------------
# 3. Generate Identity Cards (GUARANTEED unique card_number)
# -------------------------------
def generate_identity_cards(customers):
    conn = get_connection()
    cursor = conn.cursor()

    data = []
    for customer_id in customers:
        # guaranteed unique
        card_number = uuid.uuid4().hex[:12].upper()

        card_type = random.choice(['ID Card', 'Passport', 'Driver License'])
        card_status = random.choice(['Active', 'Expired', 'Suspended'])
        issue_date = fake.date_between(start_date='-10y', end_date='-1y')
        expiry_date = issue_date + timedelta(days=365*5)

        data.append((customer_id, card_number, card_type, card_status, issue_date, expiry_date))

    cursor.executemany("""
        INSERT INTO identity_cards (customer_id, card_number, card_type, card_status, issue_date, expiry_date)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, data)

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Inserted {len(customers)} identity cards")

# -------------------------------
# 4. Generate Staffs (batch insert)
# -------------------------------
def generate_staffs(addresses, n=20):
    conn = get_connection()
    cursor = conn.cursor()
    staffs = []

    if n <= 0:
        cursor.close()
        conn.close()
        print("Inserted 0 staffs")
        return staffs

    # Insert one-by-one because manager_id depends on previous inserted staff IDs
    for _ in range(n):
        address_id = random.choice(addresses)
        first_name = fake.first_name()
        last_name = fake.last_name()
        position = random.choice(['Manager', 'Clerk', 'Assistant'])
        phone = fake.phone_number()[:20]
        hire_date = fake.date_between(start_date='-5y', end_date='today')
        staff_status = random.choice(['Active', 'Inactive'])
        email = fake.email()
        manager_id = random.choice(staffs) if staffs else None

        cursor.execute("""
            INSERT INTO staffs (address_id, manager_id, first_name, last_name, position, phone_number, hire_date, staff_status, email)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (address_id, manager_id, first_name, last_name, position, phone, hire_date, staff_status, email))

        staffs.append(cursor.lastrowid)

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Inserted {n} staffs")
    return staffs

# -------------------------------
# 5. Generate Categories
# -------------------------------
def generate_categories():
    conn = get_connection()
    cursor = conn.cursor()
    categories = []
    category_names = ['Electronics', 'Furniture', 'Vehicles', 'Sports', 'Books']

    data = [(name, f"{name} items for rental") for name in category_names]
    cursor.executemany("INSERT INTO categories (category_name, description) VALUES (%s,%s)", data)

    first_id = cursor.lastrowid
    conn.commit()
    categories = list(range(first_id, first_id + len(category_names))) if first_id else []

    cursor.close()
    conn.close()
    print(f"Inserted {len(categories)} categories")
    return categories

# -------------------------------
# 6. Generate Products (batch insert)
# -------------------------------
def generate_products(categories, n=50):
    conn = get_connection()
    cursor = conn.cursor()

    data = []
    for _ in range(n):
        category_id = random.choice(categories)
        product_name = fake.word().capitalize() + " " + random.choice(['Pro', 'Max', 'Lite'])
        stock_quantity = random.randint(1, 50)
        unit_price = round(random.uniform(10, 500), 2)
        product_status = random.choice(['Available', 'Unavailable'])
        data.append((category_id, product_name, stock_quantity, unit_price, product_status))

    cursor.executemany("""
        INSERT INTO products (category_id, product_name, stock_quantity, unit_price, product_status)
        VALUES (%s,%s,%s,%s,%s)
    """, data)

    first_id = cursor.lastrowid
    conn.commit()

    products = list(range(first_id, first_id + n)) if first_id else []
    cursor.close()
    conn.close()

    print(f"Inserted {n} products")
    return products

# -------------------------------
# 7. Generate Rentals (batch insert)
# -------------------------------
def generate_rentals(staffs, customers, n=100):
    if n <= 0 or not staffs:
        print("Inserted 0 rentals (skipped: no staffs or n=0)")
        return []

    conn = get_connection()
    cursor = conn.cursor()

    data = []
    for _ in range(n):
        staff_id = random.choice(staffs)
        customer_id = random.choice(customers)
        start_date = fake.date_between(start_date='-1y', end_date='today')
        end_date = start_date + timedelta(days=random.randint(1, 14))
        return_date = end_date + timedelta(days=random.randint(0, 3))
        total_price = round(random.uniform(20, 1000), 2)
        data.append((staff_id, customer_id, start_date, end_date, return_date, total_price))

    cursor.executemany("""
        INSERT INTO rentals (staff_id, customer_id, start_date, end_date, return_date, total_price)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, data)

    first_id = cursor.lastrowid
    conn.commit()

    rentals = list(range(first_id, first_id + n)) if first_id else []
    cursor.close()
    conn.close()

    print(f"Inserted {n} rentals")
    return rentals

# -------------------------------
# 8. Generate Rental Items
# -------------------------------
def generate_rental_items(rentals, products, max_items_per_rental=5):
    if not rentals:
        print("Inserted 0 rental items (skipped: no rentals)")
        return

    conn = get_connection()
    cursor = conn.cursor()

    data = []
    for rental_id in rentals:
        num_items = random.randint(1, max_items_per_rental)
        for _ in range(num_items):
            product_id = random.choice(products)
            quantity = random.randint(1, 3)
            price_per_day = round(random.uniform(5, 100), 2)
            total_per_day = round(quantity * price_per_day, 2)
            data.append((product_id, rental_id, quantity, price_per_day, total_per_day))

    cursor.executemany("""
        INSERT INTO rental_items (product_id, rental_id, quantity, price_per_day, total_per_day)
        VALUES (%s,%s,%s,%s,%s)
    """, data)

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Inserted {len(data)} rental items")

# -------------------------------
# 9. Generate Payments
# -------------------------------
def generate_payments(rentals, staffs):
    if not rentals or not staffs:
        print("Inserted 0 payments (skipped: no rentals or no staffs)")
        return

    conn = get_connection()
    cursor = conn.cursor()

    data = []
    for rental_id in rentals:
        staff_id = random.choice(staffs)
        payment_date = fake.date_time_between(start_date='-1y', end_date='now')
        amount = round(random.uniform(20, 1000), 2)
        payment_method = random.choice(['Cash', 'Card', 'Bank Transfer'])
        payment_status = random.choice(['Paid', 'Pending', 'Failed'])
        data.append((staff_id, rental_id, payment_date, amount, payment_method, payment_status))

    cursor.executemany("""
        INSERT INTO payments (staff_id, rental_id, payment_date, amount, payment_method, payment_status)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, data)

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Inserted {len(rentals)} payments")

# -------------------------------
# Main Function
# -------------------------------
def generate_all_data(
        n_addresses=50,
        n_customers=100,
        n_staffs=20,
        n_products=50,
        n_rentals=100
    ):
    fake.unique.clear()  # reset faker uniqueness cache each run

    addresses = generate_addresses(n_addresses)
    customers = generate_customers(addresses, n_customers)
    generate_identity_cards(customers)

    staffs = generate_staffs(addresses, n_staffs)
    categories = generate_categories()
    products = generate_products(categories, n_products)

    rentals = generate_rentals(staffs, customers, n_rentals)
    generate_rental_items(rentals, products)
    generate_payments(rentals, staffs)

    print("All fake data generated successfully!")

# -------------------------------
# Run Example
# -------------------------------
if __name__ == "__main__":

    for i in range (4):
        generate_all_data(
            n_addresses=100,
            n_customers=100,
            n_staffs=100,        # must be >= 1 if you want rentals/payments
            n_products=100,
            n_rentals=100
        )
