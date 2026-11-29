import rpyc

# Harvest Center Client 
# Registers an available organ with the central server

conn = rpyc.connect("localhost", 8000)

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
            harvest_center = input("Harvest Center name: ")
            donor_id = input("Donor ID: ")
            organ_type = input("Organ type (kidney/liver/heart/lung): ").lower()
            blood_type = input("Donor blood type (O/A/B/AB): ").upper()

            result = conn.root.register_organ(organ_type, blood_type, donor_id, harvest_center)
            print(result)
        elif choice == "2":
            organs = conn.root.get_organs()

            if not organs:
                print("No organs currently available.")
            else:
                for organ in organs:
                    print(
                        f"Donor: {organ['donor_id']} | "
                        f"Organ: {organ['organ_type']} | "
                        f"Blood Type: {organ['blood_type']} | "
                        f"Center: {organ['harvest_center']}"
                    )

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
