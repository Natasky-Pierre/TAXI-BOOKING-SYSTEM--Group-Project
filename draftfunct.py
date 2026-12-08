import sqlite3

from datetime import datetime
from draftmodel import User, Customer, Driver, Admin, Booking, Vehicle 
from draftdb import setup 
from draftdb import register_user, register_driver, add_vehicle, get_vehicles, login_user, add_booking, start_booking, get_customer_bookings, get_driver_bookings, get_all_bookings, complete_booking, cancel_booking, set_driver_status, driver_overlap_check, assign_driver, get_user_fullname, get_driver_fullname, get_drivers_info 
BOOKING_FARE = 50.00  #fixed fare when a customer creates a booking 



def start_app():
    ##creates the db tables with default users(admin,customer and driver) when app runs
    setup()




def create_customer_account(full_name, email, username, password, confirm_password, address, phone_number ):
    #checks that all required fields have been filled
    if full_name == "" or email == "" or username == "" or password == "" or confirm_password == "" or address == "" or phone_number == "" :
        return False, "Please fill in every field."

    #checks that the email is valid using @(used ones without @ in the test tho)
    if "@" not in email:
        return False, "Please enter a valid email."

    #checks that the passwords meet the minimum length
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    #checks that both passwords match
    if password != confirm_password:
        return False, "Passwords do not match. Please try again."

    #checks that phone numbers are at least 7 characters (limitation-customer can input letters)
    if len(phone_number) < 7:
        return False, "Please enter a valid phone number."

    #creates a customer object with info provided
    customer = Customer(None, full_name, email, username, password, address, phone_number )

    try:          #tries to add a customer to the db 
        register_user(customer)
    except sqlite3.IntegrityError:   #takes care of duplicate emails/usernames
        return False, "This username or email is already taken."
    return True, "Your account has been created!"




def login(username, password):
    #checks that both fields are filled
    if username == "" or password == "":
        return False, "Please enter your username and password."

    #checks the login info against the db 
    user = login_user(username, password)

    #returns an error if login info is incorrect
    if user is None:
        return False, "Incorrect username or password."
    return True, user #returns users account object(if successful)



def create_driver_account(admin, full_name, email, username, password, confirm_password, address, phone_number, license_number, vehicle_make, vehicle_model, vehicle_colour, license_plate):
    #checks that the person creating the drivers account is an admin
    if admin is None or admin.role != "Admin":
        return False, "Only an administrator can create driver accounts."

    if full_name == "" or email == "" or username == "" or password == "" or confirm_password == "" or address == "" or phone_number == "" or license_number == "" or vehicle_make == "" or vehicle_model == "" or vehicle_colour == "" or license_plate == "":
        return False, "Please fill in every field."

    if "@" not in email:
        return False, "Please enter a valid email."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    
    
    if password != confirm_password:
        return False, "Passwords do not match. Please try again."
    
    
    if len(phone_number) < 7:
        return False, "Please enter a valid phone number."

    #checks for prexisting vehicles and license plate in the db
    vehicles = get_vehicles()
    for vehicle in vehicles:
        if vehicle.license_plate == license_plate:
            return False, "This license plate is already taken."

    #creates a driver object 
    driver = Driver(None, None, full_name, email, username, password, address, phone_number, license_number, "Unavailable")  #may get rid of rating altogether + new drivers start as unavailable(since its a toggle feature)

    new_driver_id = register_driver(driver) #registers new driver 
    if new_driver_id is None:
        return False, "This username, email or license number is already taken."

    #creates a vehicle object using the new id for the driver 
    vehicle = Vehicle(None, new_driver_id, vehicle_make, vehicle_model, vehicle_colour, license_plate)
    try:
        add_vehicle(vehicle)
    except sqlite3.IntegrityError:   #checks for duplicate license plate
        return False, "Driver account created. Vehicle not registered. License plate already registered."
    return True, "Driver account and vehicle created."



def create_booking(customer, pickup_location, dropoff_location, pickup_time):
    #checks that whoever is logged in is a customer  
    if customer is None or customer.role != "Customer":
        return False, "Only customers can create bookings."
    
    if pickup_location == "" or dropoff_location == "" or pickup_time == "":
        return False, "Please fill in every field."

    try:
        time= datetime.strptime(pickup_time, "%Y-%m-%d %H:%M")
    except ValueError: 
        return False, "Please enter the date and time in the correct format."
    if time <= datetime.now():
        return False, "The pickup time is invalid, must be in the future."
    pickup_time = time.strftime("%Y-%m-%d %H:%M")
    

    #booking created using customer id 
    booking = Booking(None, customer.user_id, None, pickup_location, dropoff_location, pickup_time, None, BOOKING_FARE, "Requested")
    add_booking(booking) #adds new booking to db 
    return True, "Booking created. Price: $" + str(BOOKING_FARE)



def assign_driver_to_booking(admin, booking_id, driver_id):
    #checks that only an admin can assign 
    if admin is None or admin.role != "Admin":
        return False, "Only an administrator can assign a driver to a booking."

    #checks that a booking and driver have been selected 
    if booking_id is None or driver_id is None:
        return False, "Please select a booking and a driver."
    return assign_driver(booking_id, driver_id)  #sends the driver and booking id to the db function where the assignment happens



def start_driver_booking(driver, booking_id):
    #checks that only a driver can start a trip/booking(with a "start booking/trip" button)
    if driver is None or driver.role != "Driver":
        return False, "Only drivers can start bookings."

    if booking_id is None:  #checks that a booking has been selected 
        return False, "Please select a booking."

    return start_booking(booking_id, driver.driver_id)



def complete_driver_booking(driver, booking_id, dropoff_time):
    #checks that only a driver can complete a booking(using dropoff time)
    if driver is None or driver.role != "Driver":
        return False, "Only drivers can complete bookings."

    #checks that dropoff time and booking id have been provided
    if dropoff_time == "" or booking_id is None:
        return False, "Please provide the booking ID and dropoff time."
    try:
        time= datetime.strptime(dropoff_time, "%Y-%m-%d %H:%M")
    except ValueError: 
            return False, "Please enter the date and time in the correct format."
    dropoff_time = time.strftime("%Y-%m-%d %H:%M")

    return complete_booking(driver, booking_id, dropoff_time)  #sends info to db function to complete booking


def cancel_customer_booking(customer, booking_id):
    #checks that only a customer can cancel a booking
    if customer is None or customer.role != "Customer":
        return False, "Only customers can cancel bookings."

    if booking_id is None:
        return False, "Please select a booking to cancel."

    return cancel_booking(customer.user_id, booking_id)  #checks that booking actually belongs to customer before cancelling 



def change_driver_status(driver, new_driver_status):
    #checks that only a driver can change a status
    if driver is None or driver.role != "Driver":
        return False, "Only drivers can change driver status."

    if new_driver_status not in ["Available", "Unavailable"]:
        return False, "Please select a valid status."  #only two status options available (this might be useless if its a toggle/slide feature)
    successful = set_driver_status(driver, new_driver_status) #updates drivers status in db 

    if successful:
        return True, "Driver status updated."
    
    return False, "Unable to update driver status."



def get_customer_booking_list(customer):
    #checks that only a customer can view their bookings
    if customer is None or customer.role != "Customer":
        return False, "Only customers can view customer bookings."

    return True, get_customer_bookings(customer.user_id)



def get_driver_booking_list(driver):
    if driver is None or driver.role != "Driver":
        return False, "Only drivers can view driver bookings."

    return True, get_driver_bookings(driver.driver_id)


def get_admin_booking_list(admin):
    if admin is None or admin.role != "Admin":
        return False, "Only administrators can view all bookings."
    
    return True, get_all_bookings()


#shows driver and customer names for one trip/booking
def get_booking_names(booking):
    customer_name = get_user_fullname(booking.customer_id)
    driver_name = get_driver_fullname(booking.driver_id)

    return {"customer_name": customer_name, "driver_name": driver_name}


#shows all drivers info for admin to assign to a booking
def get_all_drivers_info(admin):
    if admin is None or admin.role != "Admin":
        return False, "Only administrators can view all drivers info."
    
    return True, get_drivers_info()
