import rpyc

compatibility = {
        "O": {"O", "A", "B", "AB"},
        "A": {"A", "AB"},
        "B": {"B", "AB"},
        "AB": {"AB"},
    }

def blood_compatible(donor_blood, patient_blood):
    return patient_blood in compatibility.get(donor_blood, set())

def find_match(organ, patients):

    if organ["status"] != "available":
        return None

    eligible = []
    
    for patient in patients:
        if (
            patient["status"] == "waiting"
            and patient["organ_needed"] == organ["organ_type"]
            and blood_compatible(
                organ["blood_type"], patient["blood_type"]
            )
        ):
            eligible.append(patient)

    if not eligible:
        return None

    return min(eligible, key=lambda p: p["urgency"])