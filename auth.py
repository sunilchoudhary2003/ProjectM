import milk_db as db
import sys # Import sys for safe exiting

# --- 1. Database Connection (Executed Once) ---
conn, curs = db.start_db()

# Exit if connection fails
if not conn or not curs:
    print("FATAL: Database connection failed. Exiting.")
    sys.exit(1)


# --- 2. Menu and Choice Functions ---

def display_menu_and_get_choice():
    """Displays the initial menu and safely returns the choice."""
    print("\n1 for login\n2 for signup")
    try:
        return int(input("Login/Signup: "))
    except ValueError:
        print("Invalid input. Please enter 1 or 2.")
        return 0 # Returns 0 for an invalid choice

def login_user(curs, values):
    """Handles the user login logic."""
    print("Welcome to Login Page.")
    user_type = input("Enter User Type (Admin/Customer case sensitive): ")
    user_name = input("Enter Username (case sensitive): ")
    user_password = input("Enter user password (case sensitive): ")
    
    # Update values tuple with user input
    values = (user_type, user_name, user_password) 

    # Use BINARY for case-sensitive match
    query = "SELECT user_type FROM milk_customers.auth WHERE BINARY user_type = %s AND BINARY user_name = %s AND BINARY user_password = %s"
    
    try:
        curs.execute(query, values)
        results = curs.fetchone()
        
        if results:
            print(f"\n✅ Welcome to Duktava Dairy Dashboard as {results[0]}!")
            # RETURN True to indicate successful login and break the loop
            return True 
        else:
            print("❌ Invalid credentials. Try again or sign up.")
            # RETURN False to indicate login failed and continue the loop
            return False 
            
    except Exception as e:
        print(f"An error occurred during login: {e}")
        return False

def signup_user(conn, curs):
    """Handles the user signup logic."""
    print("Welcome to Sign Up Page")
    user_type = input("Enter User Type (Admin/Customer case sensitive): ")
    user_name = input("Enter Username (case sensitive): ")
    user_password = input("Enter user password (case sensitive): ")

    values = (user_type, user_name, user_password)
    query = "INSERT INTO milk_customers.auth (user_type, user_name, user_password) VALUES (%s, %s, %s)"
    
    try:
        curs.execute(query, values)
        conn.commit()
        print("\n✅ Signed Up Successfully. Please log in to proceed.")
        # RETURN True to indicate successful signup
        return True
    except mysql.connector.Error as e:
        # Assuming you have a UNIQUE constraint on user_name
        if e.errno == 1062: # MySQL error number for Duplicate entry
            print(f"❌ Username '{user_name}' already used. Please use a different username.")
        else:
            print(f"❌ An error occurred during signup: {e}")
        return False


# --- 3. Main Program Loop ---

logged_in = False
current_choice = display_menu_and_get_choice()

while not logged_in:
    
    # If the user enters an invalid choice, prompt them again
    if current_choice not in [1, 2]:
        current_choice = display_menu_and_get_choice()
        continue

    # --- Login Branch (choice == 1) ---
    if current_choice == 1:
        # Gather login credentials and check them
        if login_user(curs, None):
            logged_in = True
            # The loop will break now that logged_in is True
        else:
            # Login failed. Ask user if they want to sign up or try again.
            action = input("Press 2 to sign up, or any key to try logging in again: ")
            current_choice = 2 if action == "2" else 1

    # --- Signup Branch (choice == 2) ---
    elif current_choice == 2:
        if signup_user(conn, curs):
            # Signup succeeded, force the next iteration to be a LOGIN attempt
            current_choice = 1 
            continue # Go to the top of the loop to run the login screen
        else:
            # Signup failed (e.g., duplicate username), force user to try signup again
            current_choice = 2 

# --- 4. Dashboard (Runs ONLY after loop breaks) ---
print("\n--- Dashboard Menu Here ---")
# Here you can call your functions like:
# db.get_customer_details(conn, curs, user_id) 

# --- 5. Cleanup ---
if conn.is_connected():
    curs.close()
    conn.close()
    print("\nMySQL connection is closed.")