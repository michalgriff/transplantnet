import rpyc

# Harvest Center Client 
# Registers an available organ with the central server

def main():
    try:
        conn = rpyc.connect("localhost", 8000)
    except OSError:
        print("Error: TransplantNet server is unavailable.")
        print("Please ensure the server is running and try again.")
        return

    try:
        print(conn.root.ping())
        while True:
            print("\n--- TransplantNet: Harvest Center ---")
            print("1. Register an organ")
            print("2. View available organs")
            print("3. View completed matches")
            print("4. Exit")
            choice = input("Enter your choice: ")

            if choice == "1":
                harvest_center = input("Harvest center name: ")
                donor_id = input("Donor ID: ")
                organ_type = input("Organ type (kidney/liver/heart/lung): ")
                blood_type = input("Donor blood type (O/A/B/AB): ")
                result = conn.root.register_organ(
                    organ_type, blood_type, donor_id, harvest_center
                )
                print("\n" + result)

            elif choice == "2":
                organs = conn.root.get_organs()
                print("\n--- Available organs ---")
                if not organs:
                    print("No available organs.")
                else:
                    for organ in organs:
                        print(organ)

            elif choice == "3":
                matches = conn.root.get_matches()

                if not matches:
                    print("No completed matches.")
                else:
                    for match in matches:
                        print(
                            f"Donor: {match['donor_id']} | "
                            f"Patient: {match['patient_id']} | "
                            f"Organ: {match['organ_type']} | "
                            f"Hospital: {match['hospital_name']}"
                        )

            elif choice == "4":
                print("Disconnecting from TransplantNet...")
                break

            else:
                print("Invalid choice. Please try again.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()