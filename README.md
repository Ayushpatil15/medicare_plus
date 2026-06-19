# 🏥 MediCare+ Hospital Booking System

Welcome to **MediCare+**, a modern, HIPAA-ready clinical web portal designed for patients, doctors, and administrators to easily schedule and manage healthcare appointments. The project features a premium, clean light clinical UI constructed with **Django** and **Bootstrap 5**.

---

## 🚀 Key Features

* **👥 Role-Based Portals:** Dedicated dashboards for Patients, Doctors, and Administrators with custom sidebar navigation.
* **📅 Interactive Slot Booking:** Dynamic weekday-aware calendar selector that checks real-time slot availability for each doctor.
* **🔍 Specialist Directory:** Search and filter doctors by specialization and availability.
* **✍️ Patient Reviews & Ratings:** Patients can submit feedback, view average ratings, and read testimonials.
* **💊 Prescriptions Module:** Doctors can write prescriptions directly from appointments, and patients can review them.
* **🔐 Secure Auth System:** Advanced form validation displaying precise feedback if registration criteria are not met.

---

## 🛠️ Tech Stack

* **Backend:** Python / Django 4.2+
* **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5, Bootstrap Icons
* **Database:** SQLite (default / dev) / MySQL-ready
* **Styling & Assets:** Custom clinical theme (`medicare.css`), dynamic micro-animations, premium layout

---

## 🔑 Demo Credentials

To log in and experience each portal:

| Role | Username | Password |
| :--- | :--- | :--- |
| **Patient** | `tushar_patient` | `Patient@123` |
| **Doctor** | `dr_ahmed_hassan` | `Doctor@123` |
| **Admin** | `admin` | `Admin@123` |

---

## 🏁 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/Ayushpatil15/medicare_plus.git
cd medicare_plus
```

### 2. Setup Virtual Environment & Install Dependencies
```bash
python -m venv venv
venv\Scripts\activate   # On macOS/Linux use: source venv/bin/activate
pip install -r requirements.txt
```

### 3. Run Migrations & Seed Data
```bash
python manage.py migrate
python manage.py seed_doctors  # Seeds doctors, schedule slots, and sample reviews
```

### 4. Start the Dev Server
```bash
python manage.py runserver 8001
```
Visit the portal at `http://127.0.0.1:8001/` in your browser.

---

## 📁 Directory Structure

```
medicare_plus/
│
├── accounts/           # Custom User model, Profiles & Registration
├── adminpanel/         # Admin Overviews & Staff Directory
├── appointments/       # Slot generator & booking logic
├── core/               # Landing page, Base layout templates
├── doctors/            # Doctor schedule & patient list management
├── patients/           # Patient dashboard views
├── prescriptions/      # Doctor prescription creation & history
├── reviews/            # Reviews and rating models
│
├── static/             # CSS styling stylesheets, JS & mock images
├── templates/          # Base structures, Login, Register & Home pages
├── manage.py           # Django management script
└── requirements.txt    # Python package dependencies
```

---

## 🔒 License & Compliance
This software is designed to meet HIPAA security standards for patient health information protection. Licensed under the MIT License.
