#imports functions that will be used 
from draftfunct import (login, create_customer_account, create_driver_account, create_booking, get_customer_booking_list, cancel_customer_booking, get_driver_booking_list, get_admin_booking_list, start_driver_booking, complete_driver_booking, change_driver_status, get_all_drivers_info, assign_driver_to_booking, get_booking_names, start_app)
#allows passwords to be entered with0ut showing on screen
from getpass import getpass



# ansi colour codes
RED = "\033[31m"
YELLOW = "\033[33m"
PURPLE = "\033[35m"
BLUE = "\033[34m"
CYAN = "\033[36m"
RESET = "\033[0m"

#displays the road runner welcome message before 
def welcome_menu(): 
    print("\n---------------------------------------------------------------------------")
    print("- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - ")
    print("---------------------------------------------------------------------------")
    print(" ████   ███   ███  ████     ████  █   █ █   █ █   █ █████ ████ ") 
    print(" █   █ █   █ █   █ █   █    █   █ █   █ ██  █ ██  █ █     █   █ ")
    print(" ████  █   █ █████ █   █    ████  █   █ █ █ █ █ █ █ ████  ████  ")
    print(" █  █  █   █ █   █ █   █    █  █  █   █ █  ██ █  ██ █     █  █  ")
    print(" █   █  ███  █   █ ████     █   █  ███  █   █ █   █ █████ █   █  ")
    print("--------------------------------------------------------------------------")
    print(r"     _______")
    print(r"    /|_||_\`.__  Where the service is fast and beeping reliable!")
    print(r" - (   _    _ _\ - - - - - - - - - - - - - - - - - - - - - - - - - - - - -")
    print(r" =`-(_)--(_)-'  ")
    print("--------------------------------------------------------------------------")

    account_menu()

#displays the main account options for users
def account_menu():
    while True:
        print("\n=============================")
        print(YELLOW + "          ROAD RUNNER" + RESET)
        print("         ACCOUNT MENU")
        print("===============================")
        print(BLUE + "1. Log in" + RESET)
        print(BLUE + "2. Create an account" + RESET)
        print(BLUE + "3. Exit" + RESET)
        choice = input("Select an option: ")

        if choice == "1":
            username = input("Username: ")
            password = getpass("Password: ")

            valid, account = login(username, password)

            if valid:
                if account.role == "Customer":
                    user_menu(account)
                elif account.role == "Driver":
                    driver_menu(account)
                elif account.role == "Admin":
                    admin_menu(account)
            else:
                print(account)

        #collects info needed to create customer account
        elif choice == "2":
            full_name = input("Full name: ")
            email = input("Email: ")
            username = input("Username: ")
            password = getpass("Password: ")
            confirm_password = getpass("Confirm password: ")
            address = input("Address: ")
            phone_number = input("Phone number: ")

            #sends details to function to validate/process
            valid, message = create_customer_account(
                full_name, 
                email, 
                username,
                password,
                confirm_password,
                address,
                phone_number
            )
            print (message)

        #ends account menu and exits the app
        elif choice == "3":
            print(PURPLE + "That's all, folks! Thank you for choosing Road Runner!" + RESET)
            break 

        #displays an error when a user enters an invalid number/option
        else:
            print(RED + "Invalid selection. Please try again" + RESET)



#displays options for a logged in customer 
def user_menu(user):
    while True:
        print("\n==============================")
        print(YELLOW + "           ROAD RUNNER" + RESET)
        print("         CUSTOMER MENU")
        print("===============================")
        print(BLUE + "1. Book a trip" + RESET)
        print(BLUE + "2. My bookings" + RESET)
        print(BLUE + "3. Cancel a booking" + RESET)
        print(BLUE + "4. Log out" + RESET)
        choice = input("Select an option: ")

        if choice == "1":
            #collects booking details to create a booking
            print(CYAN + "\n=== Book a Trip ===" + RESET)
            pickup_location = input("Pickup location: ")
            dropoff_location = input("Dropoff location: ")
            pickup_time = input("Time (YYYY-MM-DD HH:MM): ")

            valid, message = create_booking(
                user,
                pickup_location,
                dropoff_location,
                pickup_time
            )

            print(message)

        elif choice == "2":
            #retrieves and shows all bookings that belong to the customer
            print(CYAN + "\n=== My Bookings ===" + RESET)
            valid, bookings = get_customer_booking_list(user)

            if valid:
                if bookings:
                    for booking in bookings:
                        print("-------------------------------------")
                        print("\nBooking ID:", booking.booking_id)
                        print("Pickup:", booking.pickup_location)
                        print("Dropoff:", booking.dropoff_location)
                        print("Pickup time:", booking.pickup_time)
                        print("Status:", booking.booking_status)
                        print("Fare:", booking.fare)
                        print("---------------------------------------")

                else:
                        print(RED + "You have no bookings yet." + RESET)

            else:
                    print(bookings)


        elif choice == "3":
            print(CYAN + "\n=== Cancel a Booking ===" + RESET)
            booking_id = input("Please enter booking ID to cancel: " )

            valid, message = cancel_customer_booking(user, booking_id)
            print(message)

        elif choice == "4":
            #logs customer out and returns to account menu
            print("Logging out...")
            break

        else:
            print(RED + "Invalid selection. Please Try again." + RESET)


#displays options for logged in driver
def driver_menu(driver):
    while True:
        print("\n=====================================")
        print(YELLOW + "          ROAD RUNNER" + RESET)
        print("         DRIVER MENU")
        print("========================================")
        print(BLUE + "1. View my bookings" + RESET)
        print(BLUE + "2. Start a booking" + RESET)
        print(BLUE + "3. Complete a booking" + RESET)
        print(BLUE + "4. Change availability status" + RESET)
        print(BLUE + "5. Log out" + RESET)

        choice = input("Select an option: ")

        if choice == "1":
            print(CYAN + "\n=== My Bookings ===" + RESET)
            valid, bookings = get_driver_booking_list(driver)

            if valid:
                if bookings:
                    for booking in bookings:
                        print("--------------------------------------")
                        print("\nBooking ID", booking.booking_id)
                        print("Pickup:", booking.pickup_location)
                        print("Dropoff:", booking.dropoff_location)
                        print("Pickup time:", booking.pickup_time)
                        print("Status:", booking.booking_status)
                        print("--------------------------------------")

                else:
                    print(RED + "You have no assigned bookings." + RESET)

            else:
                print(bookings)

        elif choice == "2":
            print(CYAN + "\n=== Start Trip ===" + RESET)
            booking_id = input("Enter booking ID: ")

            valid, message = start_driver_booking(driver, booking_id)
            print(message)

        elif choice == "3":
            print(CYAN + "\n=== Complete Trip ===" + RESET)
            booking_id = input("Enter booking ID: ")
            dropoff_time = input("Dropoff time (YYYY-MM-DD HH:MM): ")

            valid, message = complete_driver_booking(driver, booking_id, dropoff_time)
            print(message)

        elif choice == "4":
            print(CYAN + "\n=== Change Status ===" + RESET)
            print("1. Available")
            print("2. Unavailable")

            change_status_choice = input("Choose your status: ")
            new_status = None

            if change_status_choice == "1":
                new_status = "Available"

            elif change_status_choice == "2":
                new_status = "Unavailable"

            if new_status is None:
                print(RED + "Invalid selection. Please try again." + RESET)

            else:
                #updates drivers staatus in db
                valid, message = change_driver_status(driver, new_status)
                print(message)

        elif choice == "5":
            print("Logging out...")
            break

        else:
            print(RED + "Invalid selection. Please try again." + RESET)

# displays options for a logged in admin
def admin_menu(admin):
    while True:
        print("\n==================================")
        print(YELLOW + "         ROAD RUNNER" + RESET)
        print("         ADMIN MENU")
        print("===================================")
        print(BLUE + "1. Register a driver" + RESET)
        print(BLUE + "2. View all bookings" + RESET)
        print(BLUE + "3. View drivers" + RESET)
        print(BLUE + "4. Assign a driver to a booking" + RESET)
        print(BLUE + "5. Log out" + RESET)

        choice = input("Select an option: ")

        if choice == "1":
            print(CYAN + "\n=== Register a Driver ===" + RESET)

            full_name = input("Full name: ")
            email = input("Email: ")
            username = input("Username: ")
            password = getpass("Password: ")
            confirm_password = getpass("Confirm password: ")
            address = input("Address: ")
            phone_number = input("Phone number: ")
            license_number = input("Driver's license number: ")
            vehicle_make = input("Vehicle make: ")
            vehicle_model = input("Vehicle model: ")
            vehicle_colour = input("Vehicle colour: ")
            license_plate = input("Vehicle license plate: ")

            valid, message = create_driver_account(admin, full_name, email, username, password, confirm_password, address, phone_number, license_number, vehicle_make, vehicle_model, vehicle_colour, license_plate)
            print(message)


        elif choice == "2":
            #retrieves and displays customer and driver names for each booking
            print(CYAN + "\n=== All Bookings ===" + RESET)
            valid, bookings = get_admin_booking_list(admin)

            if valid:
                if bookings:
                    for booking in bookings:
                        names = get_booking_names(booking)
                        print("--------------------------------------")
                        print("\nBooking ID", booking.booking_id)
                        print("Customer:", names["customer_name"] )
                        print("Driver:", names["driver_name"])
                        print("Pickup:", booking.pickup_location)
                        print("Dropoff:", booking.dropoff_location)
                        print("Pickup time:", booking.pickup_time)
                        print("Status:", booking.booking_status)
                        print("Fare:", booking.fare)
                        print("---------------------------------------")

                else:
                    print(RED + "There are no bookings yet." + RESET)

            else:
                print(bookings)

        elif choice == "3":
            print(CYAN + "\n=== Drivers ===" + RESET)
            valid, drivers = get_all_drivers_info(admin)

            if valid:
                if drivers:
                    for driver in drivers:
                        print("\nDriver ID:", driver["driver_id"])
                        print("Name:", driver["full_name"])
                        print("License:", driver["license_number"])
                        print("Status:", driver["driver_status"])


                else:
                    print(RED + "There are no drivers registered" + RESET)

            else:
                print(drivers)


        elif choice == "4":
            print(CYAN + "\n=== Assign a Driver ===" + RESET)
            booking_id = input("Enter booking ID: ")
            driver_id = input("Enter driver ID: ")

            valid, message = assign_driver_to_booking(admin, booking_id, driver_id)
            print(message)


        elif choice == "5":
            print("Logging out...")
            break
            
        else:
            print(RED + "Invalid selection. Please try again." + RESET)





#starts the database before showing the welcome menu
if __name__ == "__main__":
    start_app()
    welcome_menu()
