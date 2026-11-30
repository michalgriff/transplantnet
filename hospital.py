import rpyc

def main():

    conn = rpyc.connect("localhost", 8000)

    try:
        print(conn.root.ping())
        while True:
            print("\n===== TransplantNet Hospital =====")
            print("1. Register a patient")
            print("2. View this hospital's matches")
            print("3. View available organs")
            print("4. Subscribe to organ notifications")
            print("5. Check notifications")
            print("6. Exit")
            choice = input("Select an option: ")

            if choice == "1":
                print("\n--- Patient Registration ---")
                patient_id = input("Patient ID: ")
                organ_needed = input("Organ needed (kidney/liver/heart/lung): ")
                blood_type = input("Patient blood type: ")
                urgency = int(input("Urgency (1-6 [1 is most urgent]): "))
                hospital_name = input("Enter hospital name: ")

                result = conn.root.register_patient(
                            patient_id,
                            organ_needed,
                            blood_type,
                            urgency,
                            hospital_name
                        )
                
                print("\n" + result)

            elif choice == "2":
                hospital_name = input("Hospital name: ")
                matches = conn.root.get_hospital_matches(hospital_name)
                
                print("\n--- Hospital Matches ---")
                
                if not matches:
                    print("No matches found.")
                else:
                    for match in matches:
                        print(f"Patient: {match['patient_id']}")
                        print(f"Organ: {match['organ_type']}")
                        print(f"Donor ID: {match['donor_id']}")
                        print(f"Harvest Center: {match['harvest_center']}")
                        print(f"Urgency: {match['urgency']}")
                        print(f"Status: {match['status']}")
                        print("--------------------")

            elif choice == "3":
                organs = conn.root.get_organs()

                print("\n--- Available Organs ---")
                if not organs:
                    print("No available organs.")
                else:
                    for organ in organs:
                        print(f"Organ: {organ['organ_type']}")
                        print(f"Blood Type: {organ['blood_type']}")
                        print(f"Donor ID: {organ['donor_id']}")
                        print(f"Harvest Center: {organ['harvest_center']}")
                        print("--------------------")

            elif choice == "4":
                hospital_name = input("Hospital name: ")
                organ_type = input("Organ type to follow (kidney/liver/heart/lung): ")
                print(conn.root.subscribe(hospital_name, organ_type))

            elif choice == "5":
                hospital_name = input("Hospital name: ")
                notifications = conn.root.get_notifications(hospital_name)

                print("\n--- Notifications ---")
                if not notifications:
                    print("No notifications.")
                else:
                    for notification in notifications:
                        print(notification)

            elif choice == "6":
                print("Disconnecting from TransplantNet.")
                break

    finally:
        conn.close()

if __name__ == "__main__":
    main()