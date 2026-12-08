import os
import sqlite3
#creates db file path 
DB_FILE = os.path.join(os.path.dirname(__file__),"drafttables.db" )
from draftmodel import User, Customer, Driver, Admin, Vehicle, Booking

#creates a connection to db + enables fk constraints + allows rows to be accessed by column name
def connect_db ():
    connection = sqlite3.connect (DB_FILE)
    connection.execute("PRAGMA foreign_keys = ON ")
    connection.row_factory = sqlite3.Row
    return connection 


#allows changes to be made to the database and saves the changes. returns the id of the new row created 
def run(sql, values = ()):
    connection = connect_db()
    cursor = connection.cursor()
    cursor.execute(sql, values)
    connection.commit()
    new_id = cursor.lastrowid
    connection.close()
    return new_id


#reads data from the database and returns it as a list of rows 
def fetch(sql, values = ()):
    connection = connect_db()
    cursor = connection.cursor()
    cursor.execute(sql, values)
    rows = cursor.fetchall()
    connection.close()
    return rows

#creates tables if they dont alr exist (prevents crashes) allows app to setup db on a first run
def setup():
    run("""CREATE TABLE IF NOT EXISTS users (          
                user_id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                address TEXT NOT NULL,
                phone_number TEXT NOT NULL
                )""")

    run("""CREATE TABLE IF NOT EXISTS drivers (
                driver_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL UNIQUE, 
                license_number TEXT NOT NULL UNIQUE, 
                driver_status TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
                )""")
    run("""CREATE TABLE IF NOT EXISTS vehicles (
                vehicle_id INTEGER PRIMARY KEY,
                driver_id INTEGER NOT NULL UNIQUE,
                vehicle_make TEXT NOT NULL,
                vehicle_model TEXT NOT NULL,
                vehicle_colour TEXT NOT NULL,
                license_plate TEXT NOT NULL UNIQUE,
                FOREIGN KEY (driver_id) REFERENCES drivers (driver_id)
                )""")
    run("""CREATE TABLE IF NOT EXISTS bookings (
                booking_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                driver_id INTEGER,
                pickup_location TEXT NOT NULL,
                dropoff_location TEXT NOT NULL,
                pickup_time DATETIME NOT NULL,
                dropoff_time DATETIME,
                fare REAL,
                booking_status TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES users (user_id),
                FOREIGN KEY (driver_id) REFERENCES drivers (driver_id)   
                )""")   
    
    if len(fetch("SELECT * FROM users WHERE role = 'Admin'")) == 0:
        add_starter_data()  #adds starter accounts/data for tests 

#creates sample admin, customer, driver and booking for testing
def add_starter_data():
    register_user(Admin(None, "First Admin", "adminrocks@gmail.com", "bossadmin", "admin123", "45 Admin Ave", "333-0000"))
    customer_id = register_user(Customer(None, "Jack Black", "kungfupanda@gmail.com", "dragonwarrior", "ilovenoodles", "Valley of Peace", "444-0000"))

    driver_id = register_driver(Driver(None, None, "Macaulay Culkin", "homealone@gmail.com", "kevinshere", "christmas", "Not in Paris", "111-0000", "K4567", "Available"))
    add_vehicle(Vehicle(None, driver_id, "Jeep", "Wrangler", "Yellow", "PK1234"))
    add_booking(Booking(None, customer_id, None, "Supermarket", "Home", "2027-09-05 08:00", None, 50.00, "Requested"))



    
#registers a new user (by inserting their info into users table)
def register_user(user):
    sql = """
        INSERT INTO users 
        (full_name, email, username, password, role, address, phone_number) 
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
    values = (
        user.full_name, 
        user.email, 
        user.username, 
        user.password, 
        user.role, 
        user.address, 
        user.phone_number)
    
    return run(sql, values)  

    
#checks usernames + passwords against db + returns the user object  if login is successful
def login_user(username, password):
    sql = "SELECT * FROM users WHERE username = ?"
    rows = fetch(sql, (username,))

    if len(rows) == 0:
        return None #returns none if username doesnt exist 
    
    user_row = rows[0]
    if user_row['password'] != password:
        return None #same as username

    #creates a customer object if account belongs to a customer
    if user_row['role'] == 'Customer':
        return Customer(
            user_row['user_id'],
            user_row['full_name'],
            user_row['email'],
            user_row['username'],
            user_row['password'],
            user_row['address'],
            user_row['phone_number']
        )
    #same as customer 
    elif user_row['role'] == 'Admin':
        return Admin(
            user_row['user_id'],
            user_row['full_name'],
            user_row['email'],
            user_row['username'],
            user_row['password'],
            user_row['address'],
            user_row['phone_number']
        )
    #same as customer
    elif user_row['role'] == 'Driver':
        driver_rows = fetch("SELECT * FROM drivers WHERE user_id = ?", (user_row['user_id'],)) #gets additional info from drivers table 
        if not driver_rows:
            return None #returns none if driver record cant be found 
        driver_row = driver_rows[0]
        return Driver(
                user_row['user_id'],
                driver_row['driver_id'],
                user_row['full_name'],
                user_row['email'],
                user_row['username'],
                user_row['password'],
                user_row['address'],
                user_row['phone_number'],
                driver_row['license_number'],
                driver_row['driver_status']
            )
    else:
        return None    #returns none if role doesnt exist  
    



#registers driver (by creating a user account first) + stores driver details in drivers table
def register_driver(driver):
    connection = connect_db()  #connection for both table inserts (because driver is a user and driver)
    try:
        with connection:       #joins the inserts together(keeps user and driver records tg) 
            cursor = connection.execute(
                """
                INSERT INTO users (full_name, email, username, password, role, address, phone_number)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    driver.full_name,
                    driver.email,
                    driver.username,
                    driver.password,
                    driver.role,
                    driver.address,
                    driver.phone_number
                )
            )
            new_user_id = cursor.lastrowid   #gets the user id that was rreated for driver  

            cursor = connection.execute(
                """
                INSERT INTO drivers (user_id, license_number, driver_status)
                VALUES (?, ?, ?)
                """,
                (
                    new_user_id,
                    driver.license_number,
                    driver.driver_status
                )
            )
            return cursor.lastrowid #returns driver id created in drivers table  
    except sqlite3.IntegrityError:  #chekcs for duplicates 
        return None  
    finally:
        connection.close()




#adds a vehicle to the db and links it with a driver
def add_vehicle(vehicle):
    sql = """
        INSERT INTO vehicles 
        (vehicle_id, driver_id, vehicle_make, vehicle_model, vehicle_colour, license_plate) 
        VALUES (?, ?, ?, ?, ?, ?)
        """
    values = (
        vehicle.vehicle_id,
        vehicle.driver_id,
        vehicle.vehicle_make,
        vehicle.vehicle_model,
        vehicle.vehicle_colour,
        vehicle.license_plate
    )
    return run(sql, values)
    



#gets all vehicles stored in db and changes them into vehicle objects
def get_vehicles():
    sql = "SELECT * FROM vehicles"
    rows = fetch(sql)

    vehicles = []

    for vehicle_row in rows:  #changes each db row into vehicle objects
        vehicle = Vehicle(
            vehicle_row['vehicle_id'],
            vehicle_row['driver_id'],
            vehicle_row['vehicle_make'],
            vehicle_row['vehicle_model'],
            vehicle_row['vehicle_colour'],
            vehicle_row['license_plate']
        )

        vehicles.append(vehicle)

    return vehicles 




#saves a new booking in the db
def add_booking(booking):
    sql = """
            INSERT INTO bookings
            (booking_id, customer_id, driver_id, pickup_location, dropoff_location, pickup_time, dropoff_time, fare, booking_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
    values = (
        booking.booking_id,
        booking.customer_id,
        booking.driver_id,
        booking.pickup_location,
        booking.dropoff_location, 
        booking.pickup_time,
        booking.dropoff_time,
        booking.fare,
        booking.booking_status

    )
    return run(sql, values)




#changes an assigned booking to 'in progress' when driver starts the trip(only a driver assigned to a trip can start a trip)
def start_booking(booking_id, driver_id):
    sql = """
        UPDATE bookings
        SET booking_status = 'In Progress'
        WHERE booking_id = ?
        AND driver_id = ?
        AND booking_status = 'Assigned'
        """
    connection = connect_db()

    with connection:
        cursor = connection.execute(sql, (booking_id, driver_id))
        changed = cursor.rowcount

    connection.close()

    if changed == 1:  #only one booking changed 
        return True, "Trip started."
    return False, "Booking not found or not assigned."



#gets all bookings belonging to a customer + converts each db record into a booking object 
def get_customer_bookings(customer_id):
    sql = "SELECT * FROM bookings WHERE customer_id = ?"
    rows = fetch(sql, (customer_id,))

    bookings = []

    for bookings_row in rows:
        booking = Booking(
            bookings_row['booking_id'],
            bookings_row['customer_id'],
            bookings_row['driver_id'],
            bookings_row['pickup_location'],
            bookings_row['dropoff_location'],
            bookings_row['pickup_time'],
            bookings_row['dropoff_time'],
            bookings_row['fare'],
            bookings_row['booking_status']

        )
        bookings.append(booking)
    return bookings





#gets all bookings assigned to a driver + converts each db record into a booking object
def get_driver_bookings(driver_id):
    sql = "SELECT * FROM bookings WHERE driver_id = ?"
    rows = fetch(sql, (driver_id,))

    bookings = []

    for bookings_row in rows:
        booking = Booking(
            bookings_row['booking_id'],
            bookings_row['customer_id'],
            bookings_row['driver_id'],
            bookings_row['pickup_location'],
            bookings_row['dropoff_location'],
            bookings_row['pickup_time'],
            bookings_row['dropoff_time'],
            bookings_row['fare'],
            bookings_row['booking_status']

        )
        bookings.append(booking)
    return bookings





#gets every booking in the system (for admins to view all bookings)
def get_all_bookings():
    sql = "SELECT * FROM bookings"

    rows = fetch(sql)

    bookings = []
    for bookings_row in rows:
        booking = Booking(
            bookings_row['booking_id'],
            bookings_row['customer_id'],
            bookings_row['driver_id'],
            bookings_row['pickup_location'],
            bookings_row['dropoff_location'],
            bookings_row['pickup_time'],
            bookings_row['dropoff_time'],
            bookings_row['fare'],
            bookings_row['booking_status']
        )
        bookings.append(booking)

    return bookings 


#looks up a users full name from their user id
def get_user_fullname(user_id):
    rows = fetch("SELECT full_name FROM users WHERE user_id = ?", (user_id,))
    if not rows:
        return "Not Found"
    return rows[0]['full_name']


#looks up a drivers full name from their driver id
def get_driver_fullname(driver_id):
    if driver_id is None:
        return "Not Assigned yet"
    rows = fetch("""
        SELECT users.full_name FROM drivers 
        JOIN users ON drivers.user_id = users.user_id
        WHERE drivers.driver_id = ?
    """, (driver_id,))
    if not rows:
        return "Not Found"
    return rows[0]['full_name']

#gets driver info by joining driver and user table and connects vehicle
def get_drivers_info():
    return fetch("""
        SELECT drivers.driver_id, users.full_name, drivers.driver_status, drivers.license_number
        FROM drivers
        JOIN users ON users.user_id = drivers.user_id
        LEFT JOIN vehicles ON vehicles.driver_id = drivers.driver_id
        ORDER BY users.full_name
    """)




#records the dropofff time + changes booking status to 'completed'(a booking must be in progress and assigned)
def complete_booking(driver, booking_id, dropoff_time):
    connection = connect_db()

    with connection:
        cursor = connection.execute(
            """
            UPDATE bookings
            SET dropoff_time = ?, booking_status = 'Completed'
            WHERE booking_id = ? AND booking_status = 'In Progress' AND driver_id = ? AND pickup_time < ?
            """,
            (dropoff_time, booking_id, driver.driver_id, dropoff_time)
        )
        changed = cursor.rowcount

    connection.close()

    if changed == 1:  #one booking was completed (like a confirmation)
        rows = fetch ("SELECT fare from bookings WHERE booking_id = ?", (booking_id,))
        return True, "Booking completed successfully. To be paid: $" + str(rows[0]['fare'])
    
    return False, "Could not complete booking. Please check booking ID and dropoff time. "





#changes a customers booking status to cancelled (only requested bookings can be cancelled)
def cancel_booking(customer_id, booking_id):
    connection = connect_db()
    with connection:
        cursor = connection.execute(
            """
        UPDATE bookings
        SET booking_status = 'Cancelled'
        WHERE booking_id = ? AND customer_id = ? AND booking_status = 'Requested'
        """,
            (booking_id, customer_id) 
        )  
        changed = cursor.rowcount
    connection.close()
    if changed == 1:  #confirms that booking cancelled 
        return True, "Booking cancelled."
    return False, "Booking not found or can no longer be cancelled."





#updates a drivers status in db(only driver can change this)
def set_driver_status(driver, new_driver_status):
    if new_driver_status not in ("Available", "Unavailable"):
        return False

    connection = connect_db()
    with connection:
        cursor = connection.execute(
            "UPDATE drivers SET driver_status = ? WHERE driver_id = ? ", 
            (new_driver_status, driver.driver_id)
        )
        changed = cursor.rowcount
    connection.close()

    if changed == 1:
        driver.driver_status = new_driver_status
        return True 
    return False 



#checks whether a driver has a booking at the same pickup time (only assigned and in progress bookings)  
def driver_overlap_check(driver_id, pickup_time):
    sql = """
        SELECT * FROM bookings
        WHERE driver_id = ? AND pickup_time = ? AND booking_status IN ('Assigned', 'In Progress')
        """
    rows = fetch(sql, (driver_id, pickup_time))
    return len(rows) > 0  #would return true if driver has a booking at that time



#assigns an available driver to a requested booking + checks if both driver and bookings exist before updating 
def assign_driver(booking_id, driver_id):

    bookings_row = fetch("SELECT pickup_time FROM bookings WHERE booking_id = ?", (booking_id,))  #gets pickup time for selected booking 
    if not bookings_row:
        return False, "Booking not found."

    driver_rows = fetch("SELECT driver_status FROM drivers WHERE driver_id = ?", (driver_id,)) #gets the drivers current status
    if not driver_rows:
        return False, "Driver not found."
    if driver_rows[0]['driver_status'] != 'Available':  #driver MUST be available before 
        return False, "This driver is not available."
    
    pickup_time = bookings_row[0]['pickup_time']  #gets the pickup time for an overlap check

    if driver_overlap_check(driver_id, pickup_time):
        return False, "Driver has a booking at this time."
    #assign driver and changes booking status  to assigned
    connection = connect_db()
    with connection:
        cursor = connection.execute(
            """
            UPDATE bookings
            SET driver_id = ?, booking_status = 'Assigned'
            WHERE booking_id = ? AND booking_status = 'Requested'
            """,
            (driver_id, booking_id))
        changed = cursor.rowcount
    connection.close()

    if changed == 1:
        return True, "Driver assigned."
    return False, "This booking can no longer be assigned to a driver."
