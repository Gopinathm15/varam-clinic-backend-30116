-- =============================================
-- Seed Data - Run AFTER schema.sql
-- =============================================

-- Doctor account
INSERT INTO users (id, full_name, email, mobile, role)
VALUES (
    uuid_generate_v4(),
    'Dr. M. Gomathi BHMS',
    'doctor@varamclinic.com',
    '08903182623',
    'doctor'
);

-- Clinic Settings
INSERT INTO clinic_settings (operating_hours, slot_duration_minutes, max_bookings_per_slot, clinic_phone, clinic_email, clinic_address)
VALUES (
    '{"monday": [{"start": "10:00", "end": "12:30"}, {"start": "17:00", "end": "21:00"}], "tuesday": [{"start": "10:00", "end": "12:30"}, {"start": "17:00", "end": "21:00"}], "wednesday": [{"start": "10:00", "end": "12:30"}, {"start": "17:00", "end": "21:00"}], "thursday": [{"start": "10:00", "end": "12:30"}, {"start": "17:00", "end": "21:00"}], "friday": [{"start": "10:00", "end": "12:30"}, {"start": "17:00", "end": "21:00"}], "saturday": [{"start": "10:00", "end": "12:30"}, {"start": "17:00", "end": "21:00"}], "sunday": [{"start": "10:00", "end": "19:00"}]}',
    30,
    1,
    '089031 82623',
    'varamhomeopathy@gmail.com',
    'Shree Kumaran Complex, Dr Ambedkar Salai, Ganganagar Extension, S.Kolathur, Kovilambakkam, Chennai, Tamil Nadu 600117'
);
