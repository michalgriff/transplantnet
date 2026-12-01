import rpyc
import threading
from rpyc.utils.server import ThreadedServer
from matching import blood_compatible, find_match
import json
from pathlib import Path

organs = []
patients = []
matches = []
subscriptions = {}
notifications = {}


lock = threading.Lock()

def initialize_data():
    file_path = Path(__file__).with_name("preload.json")

    with open(file_path, "r") as file:
        data = json.load(file)

    organs.extend(data["organs"])
    patients.extend(data["patients"])

    print(f"Loaded {len(organs)} organs.")
    print(f"Loaded {len(patients)} patients.")


def publish_organ(organ):
    for hospital_name, organ_types in subscriptions.items():
        if organ["organ_type"] not in organ_types:
            continue

        for patient in patients:
            if (
                patient["hospital_name"] == hospital_name
                and patient["status"] == "waiting"
                and patient["organ_needed"] == organ["organ_type"]
                and blood_compatible(organ["blood_type"], patient["blood_type"])
            ):
                if hospital_name not in notifications:
                    notifications[hospital_name] = []

                notifications[hospital_name].append(
                    f"A potentially compatible {organ['organ_type']} was registered "
                    f"({organ['blood_type']}) by {organ['harvest_center']}. "
                    "The server will evaluate recipient matches."
                )
                break


class TransplantService(rpyc.Service):

    def exposed_ping(self):
        return "Connected to TransplantNet"

    def exposed_register_organ(self, organ_type, blood_type, donor_id, harvest_center):
        if not all(isinstance(value, str) for value in (
            organ_type, blood_type, donor_id, harvest_center
        )):
            return "Error: All registration fields must be text. "

        
        organ_type = organ_type.strip().lower()
        blood_type = blood_type.strip().upper()
        donor_id = donor_id.strip()
        harvest_center = harvest_center.strip()

        if not harvest_center: 
            return "Error: Enter harvest center name. "
        if not donor_id:
            return "Error: Enter a donor ID. "
        if organ_type not in {"kidney", "liver", "heart", "lung"}: 
            return "Error: Organ type not valid. "
        if blood_type not in {"O", "A", "B", "AB"}:
            return "Error: Blood type must be entered as O, A, B, or AB. "

        with lock:

            for organ in organs:
                if (
                    organ["donor_id"] == donor_id
                    and organ["organ_type"] == organ_type
                ):
                    return "Error: Organ already registered."

            organ = {
                "organ_type": organ_type,
                "blood_type": blood_type,
                "donor_id": donor_id,
                "harvest_center": harvest_center,
                "status": "available"
            }

            organs.append(organ)
            publish_organ(organ)
            
            new_matches = self.allocate_organs_locked()
            available = 0

            for organ in organs:
                if organ["status"] == "available":
                    available += 1

            result = (
                f"Organ registered: {organ_type} ({blood_type}) "
                f"from Donor {donor_id} - {harvest_center}. "
                f"Total organs available: {available}"
            )

            if new_matches:
                result += "\nAutomatic allocation:"

                for match in new_matches:
                    result += (
                        f"\n{match['organ_type']} from donor {match['donor_id']} "
                        f"allocated to patient {match['patient_id']} "
                        f"at {match['hospital_name']} "
                        f"(urgency {match['urgency']})."
                    )

            return result

    def exposed_register_patient(
        self,
        patient_id,
        organ_needed,
        blood_type,
        urgency,
        hospital_name
    ):
        if not all(isinstance(value, str) for value in (
            patient_id, organ_needed, blood_type, hospital_name
        )):
            return "Error: Registration fields must be text."

        patient_id = patient_id.strip()
        organ_needed = organ_needed.strip().lower()
        blood_type = blood_type.strip().upper()
        hospital_name = hospital_name.strip()

        if not hospital_name:
            return "Error: Enter hospital name."
        if not patient_id:
            return "Error: Enter a patient ID."
        if organ_needed not in {"kidney", "liver", "heart", "lung"}:
            return "Error: Organ type not valid."
        if blood_type not in {"O", "A", "B", "AB"}:
            return "Error: Blood type must be O, A, B, or AB."
        if type(urgency) is not int or not 1 <= urgency <= 6:
            return "Error: Urgency must be between 1 and 6."
        
        with lock:
            for patient in patients:
                if patient["patient_id"] == patient_id:
                    return "Error: Patient already registered."
            patient = {
                    "patient_id": patient_id,
                    "organ_needed": organ_needed,
                    "blood_type": blood_type,
                    "urgency": urgency,
                    "hospital_name": hospital_name,
                    "status": "waiting"
            }

            patients.append(patient)
            new_matches = self.allocate_organs_locked()
            waiting = 0

            for organ in organs:
                if organ["status"] == "available":
                    waiting += 1

            result = (
                f"Patient registered: {patient_id} needs {organ_needed} "
                f"({blood_type}), urgency level {urgency}, "
                f"from {hospital_name}. "
                f"Total patients waiting: {waiting}"
            )

            if new_matches:
                result += "\nAutomatic allocation:"

                for match in new_matches:
                    result += (
                        f"\n{match['organ_type']} from donor {match['donor_id']} "
                        f"allocated to patient {match['patient_id']} "
                        f"at {match['hospital_name']} "
                        f"(urgency {match['urgency']})."
                    )

            return result

    def exposed_get_organs(self):
        with lock:
            return [
                organ.copy() for organ in organs
                if organ["status"] == "available"
            ]
        
    def exposed_get_patients(self):
        with lock:
            return [
                patient.copy() for patient in patients
                if patient["status"] == "waiting"
            ]
    def exposed_get_matches(self):
        with lock:
            return [match.copy() for match in matches]

    def allocate_organs_locked(self):
        new_matches = []

        for organ in organs:
            if organ["status"] != "available":
                continue

            patient = find_match(organ, patients)
            if patient is None:
                continue

            organ["status"] = "allocated"
            patient["status"] = "matched"

            match = {
                "donor_id": organ["donor_id"],
                "patient_id": patient["patient_id"],
                "organ_type": organ["organ_type"],
                "harvest_center": organ["harvest_center"],
                "hospital_name": patient["hospital_name"],
                "urgency": patient["urgency"],
                "status": "allocated",
            }
            matches.append(match)
            new_matches.append(match.copy())

            if patient["hospital_name"] not in notifications:
                notifications[patient["hospital_name"]] = []

            notifications[patient["hospital_name"]].append(
                f"MATCH FOUND: {match['organ_type']} from donor {match['donor_id']} "
                f"allocated to patient {match['patient_id']} at "
                f"{match['hospital_name']} (urgency {match['urgency']})."
            )

        return new_matches

    def exposed_allocate_organs(self):
        with lock:
            return self.allocate_organs_locked()

    def exposed_get_hospital_matches(self, hospital_name):
        if not isinstance(hospital_name, str):
            return []
        with lock:
            return [
                m.copy() for m in matches
                if m["hospital_name"] == hospital_name.strip()
            ]

    def exposed_subscribe(self, hospital_name, organ_type):
        if not all(isinstance(value, str) for value in (
            hospital_name, organ_type
        )):
            return "Error: Subscription fields must be text."
        hospital_name = hospital_name.strip()
        organ_type = organ_type.strip().lower()

        if not hospital_name:
            return "Error: Enter hospital name."

        if organ_type not in {"kidney", "liver", "heart", "lung"}:
            return "Error: Invalid organ type."

        with lock:
            if hospital_name not in subscriptions:
                subscriptions[hospital_name] = set()

            subscriptions[hospital_name].add(organ_type)

            return f"{hospital_name} subscribed to {organ_type} notifications."

    def exposed_get_notifications(self, hospital_name):
        if not isinstance(hospital_name, str):
            return ["Error: Hospital name must be text."]
        
        with lock:
            return notifications.pop(hospital_name.strip(), [])
        
if __name__ == "__main__":
    initialize_data()
    server = ThreadedServer(
        TransplantService,
        port=8000
    )

    print("TransplantNet server running...")
    server.start()
