"""
Management command: python manage.py seed_doctors

Seeds 5 sample doctors with realistic profiles, weekly schedules,
and sample reviews for demonstration purposes.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from doctors.models import Doctor, Schedule
import random

User = get_user_model()

DOCTORS_DATA = [
    {
        'username': 'dr_sarah_mitchell',
        'first_name': 'Sarah',
        'last_name': 'Mitchell',
        'email': 'sarah.mitchell@medicare.com',
        'password': 'Doctor@123',
        'specialization': 'Cardiology',
        'qualification': 'MD Cardiology, FACC, Harvard Medical School',
        'experience_years': 15,
        'consultation_fee': 1500.00,
        'bio': (
            'Dr. Sarah Mitchell is a board-certified cardiologist with over 15 years of experience '
            'in interventional cardiology. She specializes in heart disease prevention, cardiac '
            'imaging, and minimally invasive procedures. Dr. Mitchell has published over 40 '
            'peer-reviewed articles and is a fellow of the American College of Cardiology.'
        ),
    },
    {
        'username': 'dr_james_okafor',
        'first_name': 'James',
        'last_name': 'Okafor',
        'email': 'james.okafor@medicare.com',
        'password': 'Doctor@123',
        'specialization': 'Neurology',
        'qualification': 'MD Neurology, PhD, Johns Hopkins University',
        'experience_years': 12,
        'consultation_fee': 1800.00,
        'bio': (
            'Dr. James Okafor is a renowned neurologist specializing in stroke management, '
            'epilepsy, and movement disorders. His research on Parkinson\'s disease has been '
            'cited over 500 times globally. He leads the Neurology Department\'s clinical trials '
            'program and mentors the next generation of neurologists.'
        ),
    },
    {
        'username': 'dr_priya_sharma',
        'first_name': 'Priya',
        'last_name': 'Sharma',
        'email': 'priya.sharma@medicare.com',
        'password': 'Doctor@123',
        'specialization': 'Pediatrics',
        'qualification': 'MD Pediatrics, DCH, AIIMS New Delhi',
        'experience_years': 10,
        'consultation_fee': 800.00,
        'bio': (
            'Dr. Priya Sharma is a compassionate pediatrician with a decade of experience '
            'caring for children from newborns to adolescents. She specializes in developmental '
            'pediatrics, childhood immunization, and nutritional disorders. Her gentle approach '
            'makes children feel at ease during consultations.'
        ),
    },
    {
        'username': 'dr_ahmed_hassan',
        'first_name': 'Ahmed',
        'last_name': 'Hassan',
        'email': 'ahmed.hassan@medicare.com',
        'password': 'Doctor@123',
        'specialization': 'Orthopedics',
        'qualification': 'MS Orthopedics, Fellowship in Joint Replacement, Mayo Clinic',
        'experience_years': 18,
        'consultation_fee': 2000.00,
        'bio': (
            'Dr. Ahmed Hassan is a leading orthopedic surgeon with 18 years of expertise in '
            'joint replacement, sports injuries, and spinal disorders. He has performed over '
            '3,000 successful knee and hip replacement surgeries. Dr. Hassan is the preferred '
            'consultant for athletes and sports professionals.'
        ),
    },
    {
        'username': 'dr_linda_chen',
        'first_name': 'Linda',
        'last_name': 'Chen',
        'email': 'linda.chen@medicare.com',
        'password': 'Doctor@123',
        'specialization': 'Dermatology',
        'qualification': 'MD Dermatology, Fellowship in Cosmetic Dermatology, Stanford',
        'experience_years': 8,
        'consultation_fee': 1200.00,
        'bio': (
            'Dr. Linda Chen is a skilled dermatologist combining clinical expertise with '
            'aesthetic sensibility. She specializes in medical dermatology (acne, psoriasis, '
            'eczema), skin cancer screening, and cosmetic procedures including laser therapy '
            'and anti-aging treatments. Dr. Chen is known for her patient-centered approach.'
        ),
    },
]

SCHEDULE_DAYS = [0, 1, 2, 3, 4]  # Monday–Friday
SCHEDULE_START = '09:00'
SCHEDULE_END = '17:00'

SAMPLE_REVIEWS = [
    ('Excellent doctor! Very thorough and patient. Highly recommended.', 5),
    ('Great experience. Dr. explained everything clearly and answered all questions.', 5),
    ('Very professional and caring. The consultation was worth every penny.', 4),
    ('Good doctor with extensive knowledge. Wait time was a bit long.', 4),
    ('Very knowledgeable and empathetic. Would definitely visit again.', 5),
    ('Detailed examination and helpful diagnosis. Staff was also very friendly.', 4),
    ('Amazing doctor! Solved a long-standing issue in just one visit.', 5),
    ('Professional and efficient. Provided a clear treatment plan.', 4),
]


class Command(BaseCommand):
    help = 'Seed the database with 5 sample doctors for demonstration purposes.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing seeded doctors before re-seeding.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options['clear']:
            seeded_usernames = [d['username'] for d in DOCTORS_DATA]
            User.objects.filter(username__in=seeded_usernames).delete()
            self.stdout.write(self.style.WARNING('Cleared existing seeded doctors.'))

        from datetime import time as t
        created_count = 0

        for data in DOCTORS_DATA:
            user, user_created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'email': data['email'],
                    'role': 'doctor',
                    'is_active': True,
                },
            )
            if user_created:
                user.set_password(data['password'])
                user.save()

            doctor, doc_created = Doctor.objects.get_or_create(
                user=user,
                defaults={
                    'specialization': data['specialization'],
                    'qualification': data['qualification'],
                    'experience_years': data['experience_years'],
                    'consultation_fee': data['consultation_fee'],
                    'bio': data['bio'],
                    'is_available': True,
                },
            )

            if doc_created:
                # Create Mon–Fri schedule
                for day in SCHEDULE_DAYS:
                    Schedule.objects.get_or_create(
                        doctor=doctor,
                        day_of_week=day,
                        defaults={
                            'start_time': t(9, 0),
                            'end_time': t(17, 0),
                            'is_active': True,
                        },
                    )
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'  ✓ Created Dr. {data["first_name"]} {data["last_name"]} ({data["specialization"]})')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'  ~ Already exists: Dr. {data["first_name"]} {data["last_name"]}')
                )

        # Seed sample patient and reviews
        self._seed_reviews()

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(
            f'Done! {created_count} new doctor(s) seeded. '
            f'All doctor passwords: Doctor@123'
        ))

    def _seed_reviews(self):
        """Create a demo patient and add reviews for seeded doctors."""
        from reviews.models import Review

        demo_patient, created = User.objects.get_or_create(
            username='demo_patient',
            defaults={
                'first_name': 'Demo',
                'last_name': 'Patient',
                'email': 'demo.patient@medicare.com',
                'role': 'patient',
                'is_active': True,
            },
        )
        if created:
            demo_patient.set_password('Patient@123')
            demo_patient.save()
            self.stdout.write(self.style.SUCCESS('  ✓ Created demo patient (username: demo_patient, password: Patient@123)'))

        for doctor in Doctor.objects.all():
            if not Review.objects.filter(patient=demo_patient, doctor=doctor).exists():
                comment, rating = random.choice(SAMPLE_REVIEWS)
                Review.objects.create(
                    patient=demo_patient,
                    doctor=doctor,
                    rating=rating,
                    comment=comment,
                )
                doctor.update_rating()
