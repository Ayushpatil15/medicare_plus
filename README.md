# MediCare+ Hospital Appointment Booking System

A production-quality web application built using **Django**, **Django REST Framework (DRF)**, **SQLite/MySQL**, and **Bootstrap 5**. This project is designed for medical healthcare management, demonstrating advanced concepts in Python Web Development, Database Normalization, Django MVT Architecture, Secure Authentication, REST APIs, and Dynamic Schedule Generation.

---

## 1. PROJECT ABSTRACT

Managing hospital consultations is a key element of modern healthcare, but users face friction in finding doctor specialists, checking real-time slot availabilities, managing appointments, keeping medical prescriptions, and tracking doctor reviews. The **MediCare+ Hospital Appointment Booking System** addresses this by providing a unified web application.

The application enables patients to search for specialist doctors by category, view real-time availability, select appointment slots, and submit reviews after completion. Doctors can manage their weekly schedules, accept/complete bookings, and write prescriptions directly linked to appointments. Admins have access to staff directories, appointment states, and statistical summaries. Built using Django's Model-View-Template (MVT) architecture, the project includes secure role-based portals, dynamic JS booking calendars, and fully authenticated REST APIs.

---

## 2. SYSTEM ARCHITECTURE & MVC/MVT PATTERN

The application follows Django's standard **Model-View-Template (MVT)** pattern, which is a variation of the classic Model-View-Controller (MVC) architecture:

```mermaid
graph TD
    User([Browser User]) <-->|HTTP Request / Response| URL[URL Router - urls.py]
    URL <-->|Dispatches to| View[Views - views.py]
    View <-->|Queries / Saves| Model[Models - models.py]
    Model <-->|Reads / Writes| DB[(Database SQLite / MySQL)]
    View <-->|Serializes Data| DRF[Django REST Framework Serializers]
    DRF <-->|JSON Payload| API([REST API Consumer])
    View <-->|Injects Context| Template[Templates - HTML / CSS / JS / Bootstrap 5]
    Template <-->|Renders UI| User
```

- **Model**: Represents the database structures. We define schemas for `CustomUser`, `UserProfile`, `Doctor`, `Schedule`, `Appointment`, `Prescription`, and `Review`.
- **View**: Acts as the controller, handling request-response cycles, role routing, appointment scheduling calculations, and REST API generation.
- **Template**: The user interface rendered using HTML5, CSS3, Bootstrap 5, and JavaScript. The schedule slot selector calendar is client-side rendered using JS fetching JSON endpoints.

---

## 3. DATABASE DESIGN & SCHEMA

The database is normalized to **3rd Normal Form (3NF)**. All primary entities carry foreign keys pointing to Django's authenticated accounts with cascading deletions.

### ER Diagram Relationship Structure
- Each `CustomUser` has **one** corresponding `UserProfile` (1:1 Relationship).
- Each `CustomUser` (where `role='doctor'`) has **one** corresponding `Doctor` profile (1:1 Relationship).
- Each `Doctor` has **zero or many** `Schedule` weekly items (1:N Relationship).
- Each `CustomUser` (where `role='patient'`) can make **zero or many** `Appointment` bookings (1:N Relationship).
- Each `Doctor` can accept **zero or many** `Appointment` bookings (1:N Relationship).
- Each completed `Appointment` has **zero or one** corresponding `Prescription` record (1:1 Relationship).
- Each `Doctor` has **zero or many** `Review` ratings given by patients (1:N Relationship).

### Database Tables Schema

#### 1. `accounts_customuser` (extends AbstractUser)
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | Primary Key, Auto-increment | Row identifier |
| `username` | VarChar(150) | Unique, Not Null | Account username |
| `email` | VarChar(254) | Not Null | Account email address |
| `first_name` | VarChar(150) | Not Null | User first/given name |
| `last_name` | VarChar(150) | Not Null | User last/family name |
| `role` | VarChar(10) | Choices: patient, doctor, admin | Access-control role group |

#### 2. `accounts_userprofile` (1:1 with accounts_customuser)
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | Primary Key, Auto-increment | Row identifier |
| `user_id` | Int | Unique, ForeignKey(accounts_customuser) | Link to base account |
| `phone` | VarChar(20) | Default: '' | Phone number |
| `address` | Text | Default: '' | Physical home address |
| `profile_pic` | VarChar(100) | Nullable | Path to profile image upload |
| `date_of_birth` | Date | Nullable | Birth date |

#### 3. `doctors_doctor` (1:1 with accounts_customuser)
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | Primary Key, Auto-increment | Row identifier |
| `user_id` | Int | Unique, ForeignKey(accounts_customuser) | Link to doctor account |
| `specialization` | VarChar(100) | Choices: Cardiology, Neurology, etc. | Field of expertise |
| `qualification` | VarChar(200) | Not Null | Medical degree/qualification |
| `experience_years` | Int (unsigned) | Default: 0 | Number of active practice years |
| `consultation_fee` | Decimal(8, 2) | Not Null | Consultation charge rate |
| `bio` | Text | Default: '' | Short biography |
| `rating` | Decimal(3, 2) | Default: 0.00, Min: 0, Max: 5 | Recalculated review rating |
| `is_available` | Boolean | Default: True | Active profile status |

#### 4. `doctors_schedule` (1:N with doctors_doctor)
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | Primary Key, Auto-increment | Row identifier |
| `doctor_id` | Int | ForeignKey(doctors_doctor) | Assigned doctor |
| `day_of_week` | Int | Choices: 0 (Mon) to 6 (Sun) | Scheduled day |
| `start_time` | Time | Not Null | Session start time |
| `end_time` | Time | Not Null | Session end time |
| `is_active` | Boolean | Default: True | Schedule state |

#### 5. `appointments_appointment` (1:N with accounts_customuser & doctors_doctor)
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | Primary Key, Auto-increment | Row identifier |
| `patient_id` | Int | ForeignKey(accounts_customuser) | Booking patient |
| `doctor_id` | Int | ForeignKey(doctors_doctor) | Target doctor |
| `date` | Date | Not Null, Future date check | Booked calendar date |
| `time_slot` | Time | Not Null | Blocked time slot |
| `status` | VarChar(15) | Choices: pending, confirmed, completed, cancelled | Booking status state |
| `reason` | Text | Not Null | Patient symptoms / reason |
| `notes` | Text | Default: '' | Internal doctor diagnoses |

#### 6. `prescriptions_prescription` (1:1 with appointments_appointment)
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | Primary Key, Auto-increment | Row identifier |
| `appointment_id` | Int | Unique, ForeignKey(appointments_appointment) | Associated booking |
| `medicines` | Text | Not Null | Prescribed drugs & dosages |
| `notes` | Text | Default: '' | Patient dietary or clinical care advice |

#### 7. `reviews_review` (1:N with doctors_doctor & accounts_customuser)
| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | Primary Key, Auto-increment | Row identifier |
| `patient_id` | Int | ForeignKey(accounts_customuser) | Reviewing patient |
| `doctor_id` | Int | ForeignKey(doctors_doctor) | Rated doctor |
| `rating` | Int | Min: 1, Max: 5 | Score stars |
| `comment` | Text | Default: '' | Written feedback |

---

## 4. REST API DOCUMENTATION

The REST API module is implemented via **Django REST Framework (DRF)**. All endpoints reside under the `/api/` prefix and require session authentication.

### Endpoints List

- `GET /api/doctors/` - List all active doctors
- `GET /api/doctors/<id>/` - Retrieve a doctor's detailed profile
- `GET /api/doctors/<id>/schedules/` - Get weekly scheduled slots for a doctor
- `GET /api/doctors/<id>/slots/?date=YYYY-MM-DD` - Get available free appointment slots for a specific date
- `GET /api/appointments/` - List all appointments for the authenticated user
- `POST /api/appointments/` - Create a new appointment
- `PUT /api/appointments/<id>/` - Update appointment details
- `POST /api/appointments/<id>/cancel/` - Cancel an appointment
- `GET /api/prescriptions/` - List prescriptions accessible by the user
- `POST /api/prescriptions/` - Create a prescription (Doctors only)

### Sample API Request & Response

#### Request: `GET /api/doctors/4/slots/?date=2026-06-22`
**Headers**:
- `Accept: application/json`

#### Response: `200 OK`
**Body**:
```json
[
  {
    "time": "09:00",
    "available": true
  },
  {
    "time": "09:30",
    "available": false
  },
  {
    "time": "10:00",
    "available": true
  }
]
```

---

## 5. SYSTEM SECURITY IMPLEMENTATION

1. **Authentication Protection**: Views are protected using Django's `@login_required` decorators, class-based `LoginRequiredMixin`, or DRF's `IsAuthenticated` permission class.
2. **Access Isolation**: Every database query is scoped to the request user (e.g. `Appointment.objects.filter(patient=request.user)`), preventing any user from viewing or modifying another patient's data.
3. **Cross-Site Request Forgery (CSRF)**: All POST requests, including forms and calendar fetches, require a valid `{% csrf_token %}` verification.
4. **Password Security**: Managed by Django's robust authentication backend, which implements PBKDF2 with a SHA256 hash by default.
5. **Form Validation**: Clean validation methods handle anomalies (e.g. checking matching passwords during registration, preventing booking appointments in the past, preventing duplicate bookings for the same doctor at the same slot).

---

## 6. INSTALLATION & SETUP GUIDE

Follow these steps to run the application locally.

### Prerequisites
- Python 3.12 or above installed on your system.
- Pip (Python Package Installer).

### Steps

1. **Clone/Open Workspace**:
   Navigate to the project root directory:
   ```bash
   cd "C:\Users\TUSHAR\.gemini\antigravity-ide\scratch\medicare_plus"
   ```

2. **Initialize Virtual Environment**:
   ```bash
   python -m venv venv
   ```
   Activate it:
   - On Windows (PowerShell):
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - On Mac/Linux:
     ```bash
     source venv/bin/activate
     ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute Database Migrations**:
   Apply them to create database tables:
   ```bash
   python manage.py migrate
   ```

5. **Seed Database with Doctors & Slots**:
   Initialize standard demo doctors, schedules, and patient reviews:
   ```bash
   python manage.py seed_doctors
   ```

6. **Start the Development Server**:
   ```bash
   python manage.py runserver 8001
   ```
   Access the application in your browser at: [http://127.0.0.1:8001/](http://127.0.0.1:8001/)

---

## 7. SYSTEM TESTS

To verify calculations, double-booking prevention, and role-based permissions:
```bash
python manage.py test
```

---

## 8. CONCLUSION & FUTURE SCOPE

The MediCare+ Hospital Booking System successfully implements a secure, normalized, and visually compelling clinic dashboard using light clinical aesthetics.

### Future Enhancements:
- **Video Consultations Integration**: Integrate Jitsi or Zoom SDKs for virtual telehealth appointments.
- **AI Specialist Recommender**: Implement natural language symptoms parsing to match patients with appropriate medical fields.
- **Dynamic Prescription PDF Exporter**: Generate high-fidelity clinical prescription PDFs with custom digital signatures.
- **Auto-SMS Reminders**: Set up twilio gateways to remind patients of upcoming bookings 24 hours prior.
