from draftfunct import (login, create_customer_account, create_driver_account, create_booking, get_customer_booking_list, cancel_customer_booking, get_driver_booking_list, get_admin_booking_list, start_driver_booking, complete_driver_booking, change_driver_status, get_all_drivers_info, assign_driver_to_booking, get_booking_names, start_app)



#shows welcome message when system starts 
def welcome_menu(): 
    print("\n=============================")
    print("    Welcome to Road Runner!")
    print(" Where the service is fast and beeping reliable.")
    print("==============================")

    account_menu()

#options for user
def account_menu():
    while True:
        print("\n=== Account Menu ===")
        print("1. Log in")
        print("2. Create an account")
        print("3. Exit")
        choice = input("Choose: ")

        if choice == "1":
            username = input("Username: ")
            password = input("Password: ")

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

        elif choice == "2":
            full_name = input("Full name: ")
            email = input("Email: ")
            username = input("Username: ")
            password = input("Password: ")
            confirm_password = input("Confirm password: ")
            address = input("Address: ")
            phone_number = input("Phone number: ")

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

        elif choice == "3":
            print("Thank you for choosing Road Runner!")
            break 

        else:
            print("Invalid selection. Please try again")



#options for a logged in customer 
def user_menu(user):
    while True:
        print("\n=== Customer Menu ===")
        print("1. Book a trip.")
        print("2. My bookings")
        print("3. Cancel a booking")
        print("4. Log out")
        choice = input("Choose: ")

        if choice == "1":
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
            valid, bookings = get_customer_booking_list(user)

            if valid:
                if bookings:
                    for booking in bookings:
                        print("\nBooking ID", booking.booking_id)
                        print("Pickup:", booking.pickup_location)
                        print("Dropoff:", booking.dropoff_location)
                        print("Pickup time:", booking.pickup_time)
                        print("Status:", booking.booking_status)
                        print("Fare:", booking.fare)

                else:
                        print("You have no bookings yet.")

            else:
                    print(bookings)


        elif choice == "3":
            booking_id = input("Please enter booking ID to cancel: " )

            valid, message = cancel_customer_booking(user, booking_id)
            print(message)

        elif choice == "4":
            print("Logging out...")
            break

        else:
            print("Invalid selection. Please Try again.")


#options for logged in driver
def driver_menu(driver):
    while True:
        print("\n=============================")
        print("               ROAD RUNNER")
        print("               DRIVER MENU")
        print("=============================")
        print("1. View my bookings")
        print("2. Start a booking")
        print("3. Complete a booking")
        print("4. Change availability status")
        print("5. Log out")

        choice = input("Choose an option: ")

        if choice == "1":
            valid, bookings = get_driver_booking_list(driver)

            if valid:
                if bookings:
                    for booking in bookings:
                        print("\nBooking ID", booking.booking_id)
                        print("Pickup:", booking.pickup_location)
                        print("Dropoff:", booking.dropoff_location)
                        print("Pickup time:", booking.pickup_time)
                        print("Status:", booking.booking_status)
                        print("Fare:", booking.fare)

                else:
                    print("You have no assigned bookings.")

            else:
                print(bookings)

        elif choice == "2":
            booking_id = input("Enter booking ID: ")

            valid, message = start_driver_booking(driver, booking_id)
            print(message)

        elif choice == "3":
            booking_id = input("Enter booking ID: ")
            dropoff_time = input("Dropoff time (YYYY-MM-DD HH:MM): ")

            valid, message = complete_driver_booking(driver, booking_id, dropoff_time)
            print(message)

        elif choice == "4":
            print("1. Available")
            print("2. Unavailable")

            change_status_choice = input("Choose your availability: ")
            new_status = None

            if change_status_choice == "1":
                new_status = "Available"

            elif change_status_choice == "2":
                new_status = "Unavailable"

            if new_status is None:
                print("Invalid selection.")

            else:
                valid, message = change_driver_status(driver, new_status)
                print(message)

        elif choice == "5":
            print("Logging out...")
            break

        else:
            print("Invalid selection. Please try again.")

#options for a logged in admin
def admin_menu(admin):
    while True:
        print("\n=============================")
        print("               ROAD RUNNER")
        print("               ADMIN MENU")
        print("=============================")
        print("1. Register a driver")
        print("2. View all bookings")
        print("3. View drivers")
        print("4. Assign a driver to a booking")
        print("5. Log out")

        choice = input("Choose an option: ")

        if choice == "1":
            print("\n=== Register a Driver ===")

            full_name = input("Full name: ")
            email = input("Email: ")
            username = input("Username: ")
            password = input("Password: ")
            confirm_password = input("Confirm password: ")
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
            valid, bookings = get_admin_booking_list(admin)

            if valid:
                if bookings:
                    for booking in bookings:
                        names = get_booking_names(booking)
                        print("\nBooking ID", booking.booking_id)
                        print("Customer:", names["customer_name"] )
                        print("Driver:", names["driver_name"])
                        print("Pickup:", booking.pickup_location)
                        print("Dropoff:", booking.dropoff_location)
                        print("Pickup time:", booking.pickup_time)
                        print("Status:", booking.booking_status)
                        print("Fare:", booking.fare)

                else:
                    print("There are no bookings yet.")

            else:
                print(bookings)

        elif choice == "3":
            valid, drivers = get_all_drivers_info(admin)

            if valid:
                if drivers:
                    for driver in drivers:
                        print("\nDriver ID:", driver["driver_id"])
                        print("Name:", driver["full_name"])
                        print("License:", driver["license_number"])
                        print("Status:", driver["driver_status"])


                else:
                    print("There are no drivers registered")

            else:
                print(drivers)


        elif choice == "4":
            booking_id = input("Enter booking ID: ")
            driver_id = input("Enter driver ID: ")

            valid, message = assign_driver_to_booking(admin, booking_id, driver_id)
            print(message)


        elif choice == "5":
            print("Logging out...")
            break
            
        else:
            print("Invalid selection. Please try again.")






#starts db setup before 
if __name__ == "__main__":
    start_app()
    welcome_menu()
