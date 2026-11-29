import rpyc


def blood_compatible(donor_blood, patient_blood):
    compatibility = {
        "O": {"O", "A", "B", "AB"},
        "A": {"A", "AB"},
        "B": {"B", "AB"},
        "AB": {"AB"}
    }

    return patient_blood in compatibility.get(donor_blood, set())
def find_match(organ, patients):
    eligible = []

    if organ["status"] != "available":
        return None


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