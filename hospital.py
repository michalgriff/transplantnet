import rpyc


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
            print("\n--- TransplantNet: Hospital ---")
            print("1. Register a patient")
            print("2. View waiting patients")
            print("3. View available organs")
            print("4. Run organ allocation")
            print("5. View completed matches")
            print("6. Subscribe to organ notifications")
            print("7. Check notifications")
            print("8. View this hospital's matches")
            print("9. Exit")

            choice = input("Enter your choice: ")

            if choice == "1":
                patient_id = input("Enter patient ID: ")
                organ_needed = input("Enter organ needed: ")
                blood_type = input("Enter blood type: ")

                try:
                    urgency = int(input("Enter urgency level (1-6, 1 is most urgent): "))
                except ValueError:
                    print("Error: Urgency must be a number.")
                    continue

                hospital_name = input("Enter hospital name: ")
                result = conn.root.register_patient(
                    patient_id, organ_needed, blood_type, urgency, hospital_name
                )
                print("\n" + result)

            elif choice == "2":
                patients = conn.root.get_patients()
                if not patients:
                    print("No patients currently waiting.")
                else:
                    for patient in patients:
                        print(
                            f"Patient: {patient['patient_id']} | "
                            f"Organ: {patient['organ_needed']} | "
                            f"Blood Type: {patient['blood_type']} | "
                            f"Urgency: {patient['urgency']} | "
                            f"Hospital: {patient['hospital_name']}"
                        )

            elif choice == "3":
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

            elif choice == "4":
                new_matches = conn.root.allocate_organs()
                if not new_matches:
                    print("No compatible matches found.")
                else:
                    for match in new_matches:
                        print(
                            f"Match found: Donor {match['donor_id']} "
                            f"to Patient {match['patient_id']} | "
                            f"Organ: {match['organ_type']} | "
                            f"Hospital: {match['hospital_name']}"
                        )

            elif choice == "5":
                matches = conn.root.get_matches()
                if not matches:
                    print("No completed matches.")
                else:
                    for match in matches:
                        print(
                            f"Donor: {match['donor_id']} | "
                            f"Patient: {match['patient_id']} | "
                            f"Organ: {match['organ_type']} | "
                            f"Hospital: {match['hospital_name']} | "
                            f"Urgency: {match['urgency']}"
                        )

            elif choice == "6":
                hospital_name = input("Enter hospital name: ")
                organ_type = input("Enter organ type to subscribe to: ")
                print(conn.root.subscribe(hospital_name, organ_type))

            elif choice == "7":
                hospital_name = input("Enter hospital name: ")
                notifications = conn.root.get_notifications(hospital_name)
                if not notifications:
                    print("No new notifications.")
                else:
                    for notification in notifications:
                        print(notification)

            elif choice == "8":
                hospital_name = input("Enter hospital name: ")
                matches = conn.root.get_hospital_matches(hospital_name)
                if not matches:
                    print("No matches found for this hospital.")
                else:
                    for match in matches:
                        print(
                            f"Patient: {match['patient_id']} | "
                            f"Organ: {match['organ_type']} | "
                            f"Donor ID: {match['donor_id']} | "
                            f"Harvest Center: {match['harvest_center']} | "
                            f"Urgency: {match['urgency']} | "
                            f"Status: {match['status']}"
                        )

            elif choice == "9":
                print("Disconnecting from TransplantNet...")
                break

            else:
                print("Invalid choice. Please try again.")

    finally:
        conn.close()


if __name__ == "__main__":
    main()