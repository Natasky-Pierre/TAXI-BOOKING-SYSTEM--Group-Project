
# User class is the base clss/ parent class for the types of users in the app(customer, driver, admin)
class User:
    def __init__(self, user_id, full_name, email, username, password, address, phone_number ):  
        #details stored for each user 
        self.user_id = user_id
        self.full_name = full_name            
        self.email = email
        self.username = username
        self.password = password
        self.role = None                      #this is blank because a plain user doesnt have a role yet. a role will be given when the user is created as a customer, driver or admin.
        self.address = address
        self.phone_number = phone_number


class Customer(User):              #child class of user. everything a user has a customer has(inherits). 
    def __init__(self, user_id, full_name, email, username, password, address, phone_number):  
        #calls the user constructor to organize customer info 
        super().__init__(user_id, full_name, email, username, password, address, phone_number)
        self.role = "Customer"  #identifies this usr as a customer 


class Driver(User):            #child class of user. driver has specific details that only drivers have  
    def __init__(self, user_id, driver_id, full_name, email, username, password, address, phone_number, license_number, driver_status):
        super().__init__(user_id, full_name, email, username, password, address, phone_number)
        #driver specific detsils
        self.driver_id = driver_id
        self.license_number = license_number
        self.driver_status = driver_status
        self.role = "Driver"


class Admin(User):    #inherits from user but has no additional attributes/ details
    def __init__(self, user_id, full_name, email, username, password, address, phone_number):
        super().__init__(user_id, full_name, email, username, password, address, phone_number)
        self.role = "Admin"


class Vehicle:    #this is its own class because it stores info about the vehicle. 
    def __init__(self, vehicle_id, driver_id, vehicle_make, vehicle_model, vehicle_colour, license_plate):
        self.vehicle_id = vehicle_id
        self.driver_id = driver_id
        self.vehicle_make = vehicle_make
        self.vehicle_model = vehicle_model
        self.vehicle_colour = vehicle_colour
        self.license_plate = license_plate


class Booking:   #this is a separate class because it stores info about a customers trip 
    def __init__(self, booking_id, customer_id, driver_id, pickup_location, dropoff_location, pickup_time, dropoff_time, fare, booking_status):
        self.booking_id = booking_id
        self.customer_id = customer_id
        self.driver_id = driver_id
        self.pickup_location = pickup_location
        self.dropoff_location = dropoff_location
        self.pickup_time = pickup_time
        self.dropoff_time = dropoff_time
        self.fare = fare
        self.booking_status = booking_status
