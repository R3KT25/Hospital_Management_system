import pandas as pd
import os
from datetime import date
from abc import ABC, abstractmethod

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PATIENT_FILE = os.path.join(SCRIPT_DIR, "patients.csv")
DOCTOR_FILE = os.path.join(SCRIPT_DIR, "doctors.csv")


class Person(ABC):

    def __init__(self, name, person_id, age):
        self.__name = name
        self.__person_id = person_id
        self.__age = age

    def get_name(self):
        return self.__name

    def get_id(self):
        return self.__person_id

    def get_age(self):
        return self.__age

    def set_name(self, new_name):
        self.__name = new_name

    @abstractmethod
    def display_info(self):
        pass


class Doctor(Person):

    def __init__(self, name, doctor_id, age, specialization, fee_per_visit):
        super().__init__(name, doctor_id, age)
        self.specialization = specialization
        self.fee_per_visit = fee_per_visit
        self.patients_assigned = 0

    def display_info(self):
        print("\n" + "=" * 45)
        print("Doctor ID      :", self.get_id())
        print("Name           :", self.get_name())
        print("Age            :", self.get_age())
        print("Specialization :", self.specialization)
        print("Fee/Visit      :", self.fee_per_visit)
        print("Patients Under :", self.patients_assigned)
        print("=" * 45 + "\n")


class Patient(Person):

    def __init__(self, name, patient_id, age, disease, ward_no, doctor_id, admission_date=None):
        super().__init__(name, patient_id, age)
        self.disease = disease
        self.ward_no = ward_no
        self.doctor_id = doctor_id
        self.admission_date = admission_date if admission_date else date.today().isoformat()
        self.days_admitted = 0
        self.discharged = False

    def update_days_admitted(self):
        admitted = date.fromisoformat(self.admission_date)
        today = date.today()
        days = (today - admitted).days
        self.days_admitted = days if days > 0 else 1
        return self.days_admitted

    def calculate_bill(self, room_rate_per_day, doctor_fee):
        self.update_days_admitted()
        room_charges = self.days_admitted * room_rate_per_day
        total_bill = room_charges + doctor_fee
        return room_charges, total_bill

    def display_info(self):
        print("\n" + "=" * 45)
        print("Patient ID   :", self.get_id())
        print("Name         :", self.get_name())
        print("Age          :", self.get_age())
        print("Disease      :", self.disease)
        print("Ward No      :", self.ward_no)
        print("Doctor ID    :", self.doctor_id)
        print("Admission Date:", self.admission_date)
        print("Days Admitted:", self.update_days_admitted())
        status = "Discharged" if self.discharged else "Admitted"
        print("Status       :", status)
        print("=" * 45 + "\n")


def save_patients_to_file(patient_list):
    rows = []
    for p in patient_list:
        rows.append({
            "patient_id": p.get_id(),
            "name": p.get_name(),
            "age": p.get_age(),
            "disease": p.disease,
            "ward_no": p.ward_no,
            "doctor_id": p.doctor_id,
            "admission_date": p.admission_date,
            "days_admitted": p.days_admitted,
            "discharged": p.discharged
        })
    df = pd.DataFrame(rows)
    try:
        df.to_csv(PATIENT_FILE, index=False)
        print("Patient data saved to:", PATIENT_FILE)
    except PermissionError:
        print("ERROR: Could not save - close", PATIENT_FILE, "if it's open in Excel, then try again.")
    except Exception as e:
        print("ERROR while saving patients:", e)


def load_patients_from_file():
    patient_list = []
    if not os.path.exists(PATIENT_FILE):
        print("No existing patient file found at:", PATIENT_FILE)
        return patient_list
    df = pd.read_csv(PATIENT_FILE)
    for _, row in df.iterrows():
        p = Patient(row["name"], row["patient_id"], int(row["age"]), row["disease"], row["ward_no"], row["doctor_id"], row["admission_date"])
        p.days_admitted = int(row["days_admitted"])
        p.discharged = bool(row["discharged"])
        patient_list.append(p)
    print(len(patient_list), "patient(s) loaded.")
    return patient_list


def save_doctors_to_file(doctor_list):
    rows = []
    for d in doctor_list:
        rows.append({
            "doctor_id": d.get_id(),
            "name": d.get_name(),
            "age": d.get_age(),
            "specialization": d.specialization,
            "fee_per_visit": d.fee_per_visit,
            "patients_assigned": d.patients_assigned
        })
    df = pd.DataFrame(rows)
    try:
        df.to_csv(DOCTOR_FILE, index=False)
        print("Doctor data saved to:", DOCTOR_FILE)
    except PermissionError:
        print("ERROR: Could not save - close", DOCTOR_FILE, "if it's open in Excel, then try again.")
    except Exception as e:
        print("ERROR while saving doctors:", e)


def load_doctors_from_file():
    doctor_list = []
    if not os.path.exists(DOCTOR_FILE):
        print("No existing doctor file found at:", DOCTOR_FILE)
        return doctor_list
    df = pd.read_csv(DOCTOR_FILE)
    for _, row in df.iterrows():
        d = Doctor(row["name"], row["doctor_id"], int(row["age"]), row["specialization"], float(row["fee_per_visit"]))
        d.patients_assigned = int(row["patients_assigned"])
        doctor_list.append(d)
    print(len(doctor_list), "doctor(s) loaded.")
    return doctor_list


def find_patient(patient_list, patient_id):
    for p in patient_list:
        if p.get_id().lower() == patient_id.lower():
            return p
    return None


def find_doctor(doctor_list, doctor_id):
    for d in doctor_list:
        if d.get_id().lower() == doctor_id.lower():
            return d
    return None


def add_doctor(doctor_list):
    name = input("Enter doctor name       : ").strip()
    doc_id = input("Enter doctor ID         : ").strip()
    if find_doctor(doctor_list, doc_id):
        print("Doctor ID already exists.")
        return
    age = int(input("Enter age               : "))
    specialization = input("Enter specialization    : ").strip()
    fee = float(input("Enter fee per visit     : "))
    doctor_list.append(Doctor(name, doc_id, age, specialization, fee))
    print(name, "added successfully.")


def add_patient(patient_list, doctor_list):
    name = input("Enter patient name      : ").strip()
    pid = input("Enter patient ID        : ").strip()
    if find_patient(patient_list, pid):
        print("Patient ID already exists.")
        return
    age = int(input("Enter age               : "))
    disease = input("Enter disease           : ").strip()
    ward = input("Enter ward no           : ").strip()
    doc_id = input("Enter doctor ID to assign: ").strip()
    doctor = find_doctor(doctor_list, doc_id)
    if doctor is None:
        print("Doctor not found. Patient added without a doctor.")
        doc_id = "None"
    else:
        doctor.patients_assigned += 1
    patient_list.append(Patient(name, pid, age, disease, ward, doc_id))
    print(name, "admitted successfully.")


def discharge_patient(patient_list, doctor_list):
    pid = input("Enter patient ID : ").strip()
    patient = find_patient(patient_list, pid)
    if patient is None:
        print("Patient not found.")
        return
    if patient.discharged:
        print("Patient is already discharged.")
        return
    doctor = find_doctor(doctor_list, patient.doctor_id)
    doctor_fee = doctor.fee_per_visit if doctor else 0
    room_rate_per_day = float(input("Enter room rate per day : "))
    room_charges, total_bill = patient.calculate_bill(room_rate_per_day, doctor_fee)
    patient.discharged = True
    print("\n" + "=" * 45)
    print("Patient", patient.get_name(), "is being discharged.")
    print("Days Admitted :", patient.days_admitted)
    print("Room Charges  :", room_charges)
    print("Doctor Fee    :", doctor_fee)
    print("Total Bill    :", total_bill)
    print("=" * 45 + "\n")


def view_patient(patient_list):
    pid = input("Enter patient ID : ").strip()
    patient = find_patient(patient_list, pid)
    if patient:
        patient.display_info()
    else:
        print("Patient not found.")


def view_doctor(doctor_list):
    doc_id = input("Enter doctor ID : ").strip()
    doctor = find_doctor(doctor_list, doc_id)
    if doctor:
        doctor.display_info()
    else:
        print("Doctor not found.")


def view_all_patients(patient_list):
    if len(patient_list) == 0:
        print("No patients admitted yet.")
        return
    print(f"\n{'Patient ID':<12} {'Name':<20} {'Age':>4}  {'Ward':<8} {'Doctor ID':<10} Status")
    print("-" * 65)
    for p in patient_list:
        status = "Discharged" if p.discharged else "Admitted"
        print(f"{p.get_id():<12} {p.get_name():<20} {p.get_age():>4}  {p.ward_no:<8} {p.doctor_id:<10} {status}")


def view_all_doctors(doctor_list):
    if len(doctor_list) == 0:
        print("No doctors added yet.")
        return
    print(f"\n{'Doctor ID':<12} {'Name':<20} {'Specialization':<18} {'Fee':>6}  Patients")
    print("-" * 70)
    for d in doctor_list:
        print(f"{d.get_id():<12} {d.get_name():<20} {d.specialization:<18} {d.fee_per_visit:>6}  {d.patients_assigned}")


def search_patient(patient_list):
    keyword = input("Enter name or patient ID : ").strip().lower()
    found = False
    for p in patient_list:
        if keyword in p.get_name().lower() or keyword in p.get_id().lower():
            p.display_info()
            found = True
    if not found:
        print("No patient found.")


def delete_patient(patient_list, doctor_list):
    pid = input("Enter patient ID : ").strip()
    patient = find_patient(patient_list, pid)
    if patient is None:
        print("Patient not found.")
        return
    confirm = input("Delete " + patient.get_name() + "? (yes/no) : ").strip().lower()
    if confirm == "yes":
        doctor = find_doctor(doctor_list, patient.doctor_id)
        if doctor and doctor.patients_assigned > 0:
            doctor.patients_assigned -= 1
        patient_list.remove(patient)
        print("Patient record deleted.")


def hospital_report(patient_list, doctor_list):
    if len(patient_list) == 0 and len(doctor_list) == 0:
        print("No data available.")
        return
    total_patients = len(patient_list)
    admitted = sum(1 for p in patient_list if not p.discharged)
    discharged = total_patients - admitted
    total_doctors = len(doctor_list)
    print("\n====== HOSPITAL REPORT ======")
    print("Total Doctors    :", total_doctors)
    print("Total Patients   :", total_patients)
    print("Currently Admitted:", admitted)
    print("Discharged       :", discharged)
    if total_doctors > 0:
        busiest = max(doctor_list, key=lambda d: d.patients_assigned)
        print("Busiest Doctor   :", busiest.get_name(), "(", busiest.get_id(), ")")
    print("==============================")


def main():
    print("\n==============================")
    print("  HOSPITAL MANAGEMENT SYSTEM")
    print("  DHA Suffa University")
    print("==============================")

    patients = load_patients_from_file()
    doctors = load_doctors_from_file()

    while True:
        print("\n--- MENU ---")
        print("1. Add Doctor")
        print("2. Add Patient")
        print("3. View Patient")
        print("4. View Doctor")
        print("5. View All Patients")
        print("6. View All Doctors")
        print("7. Search Patient")
        print("8. Discharge Patient")
        print("9. Delete Patient")
        print("10. Hospital Report")
        print("11. Save and Exit")

        choice = input("\nChoice (1-11) : ").strip()

        if choice == "1":
            add_doctor(doctors)
        elif choice == "2":
            add_patient(patients, doctors)
        elif choice == "3":
            view_patient(patients)
        elif choice == "4":
            view_doctor(doctors)
        elif choice == "5":
            view_all_patients(patients)
        elif choice == "6":
            view_all_doctors(doctors)
        elif choice == "7":
            search_patient(patients)
        elif choice == "8":
            discharge_patient(patients, doctors)
        elif choice == "9":
            delete_patient(patients, doctors)
        elif choice == "10":
            hospital_report(patients, doctors)
        elif choice == "11":
            save_patients_to_file(patients)
            save_doctors_to_file(doctors)
            print("Goodbye!")
            break
        else:
            print("Enter a number from 1 to 11.")


main()
