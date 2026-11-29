import rpyc

conn = rpyc.connect("localhost", 8000)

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
        print("8. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            patient_id = input("Enter patient ID: ")
            organ_needed = input("Enter organ needed: ")
            blood_type = input("Enter blood type: ")

            try:
                urgency = int(input("Enter urgency level (1-6): "))
            except ValueError:
                print("Error: Urgency must be a number.")
                continue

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


finally:
    conn.close()