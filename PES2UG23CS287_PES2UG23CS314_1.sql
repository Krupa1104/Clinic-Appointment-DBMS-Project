-- DROP DATABASE IF EXISTS ClinicappointmentBookingSystem;
-- create database ClinicappointmentBookingSystem;
use ClinicappointmentBookingSystem;
set sql_safe_updates=0;

use ClinicappointmentBookingSystem;

-- Doctor Table
create table Doctor (
    doc_id int not null primary key,
    f_name varchar(50) not null,
    l_name varchar(50) not null,
    age int not null check (age >= 25),
    specialization varchar(100) not null
);


-- Doctor Phone
create table Doctor_phone (
    doc_id int not null,
    phone  varchar(15) not null unique,
    primary key (doc_id, phone),
    foreign key (doc_id) references Doctor(doc_id)
        on delete cascade
        on update cascade
);

-- Doctor Email
create table Doctor_email (
    doc_id int not null,
    email varchar(100) not null unique,
    primary key (doc_id, email),
    foreign key(doc_id) references Doctor(doc_id)
        on delete cascade 
        on update cascade 
);

-- Patient Table
create table  Patient (
    pat_id int not null primary key,
    dob date not null,
    gender  char(1) not null check (gender in ('M', 'F', 'O')),
    city varchar(50) not null,
    street varchar(100),
    pincode  char(6) not null check(pincode regexp '^[0-9]{6}$')
);
desc Patient;
select * from patient;

-- Patient Phone
create table  Patient_phone (
    pat_id int not null,
    phone varchar(15) not null unique,
    primary key (pat_id, phone),
    foreign key (pat_id) references Patient(pat_id)
        on delete cascade
        on update cascade
);

-- Patient Email
create table Patient_email (
    pat_id int not null,
    email varchar(100) not null unique,
    primary key (pat_id, email),
    foreign key (pat_id) references Patient(pat_id)
        on delete cascade 
        on update cascade 
);

-- Appointment Table
create table  Appointment (
    app_id int not null primary key,
    app_date date not null,
    app_time time not null,
    status varchar(20) not null default 'Scheduled' 
           check (status in ('Scheduled', 'Completed', 'Cancelled')),
    pat_id int not null,
    doc_id int, 
    foreign key (pat_id) references Patient(pat_id)
        on delete cascade
        on update cascade ,
    foreign key (doc_id) references Doctor(doc_id)
        on delete set null
        on update cascade
);
desc Appointment;
select * from Appointment;

-- Payment Table
create table Payment (
    pay_id int not null primary key,
    amount decimal(10,2) not null check (amount >= 0),
    pay_date date not null default (current_date),
    pat_id int,
    app_id int,
    foreign key (pat_id) references Patient(pat_id)
        on delete set null
        on update cascade,
    foreign key (app_id) references Appointment(app_id)
        on delete cascade
        on update cascade
);

-- Payment Mode
create table Payment_mode (
    pay_id int not null,
    mode varchar(20) not null check (mode in ('Cash', 'Card', 'UPI', 'Insurance')),
    primary key (pay_id, mode),
    foreign key (pay_id) references Payment(pay_id)
        on delete cascade
        on update cascade
);

-- Prescription Table
CREATE TABLE Prescription (
    pp_id int not null primary key,
    medicine_name varchar(100) not null,
    dosage varchar(50) not null,
    duration varchar(50) not null,
    app_id int not null,
    foreign key (app_id) references Appointment(app_id)
        on delete cascade
        on update cascade
);

-- few sample data
-- Doctor
insert into Doctor values
(1, 'Amit', 'Sharma', 45, 'Cardiologist'),
(2, 'Priya', 'Mehta', 38, 'Dermatologist'),
(3, 'Ravi', 'Kumar', 50, 'Orthopedic'),
(4, 'Sneha', 'Patel', 32, 'Pediatrician'),
(5, 'Arjun', 'Singh', 40, 'Neurologist');

-- Doctor Phones
insert into Doctor_phone values
(1, '9876543210'),
(2, '9123456780'),
(3, '9001122334'),
(4, '9112233445'),
(5, '9223344556');

-- Doctor Emails
insert into Doctor_email values
(1, 'amit.sharma@hospital.com'),
(2, 'priya.mehta@hospital.com'),
(3, 'ravi.kumar@hospital.com'),
(4, 'sneha.patel@hospital.com'),
(5, 'arjun.singh@hospital.com');

-- Patients
insert into Patient values
(101, '1998-05-15', 'M', 'Delhi', 'MG Road', '110001'),
(102, '2000-09-20', 'F', 'Mumbai', 'Link Road', '400001'),
(103, '1995-12-05', 'M', 'Chennai', 'Anna Nagar', '600040'),
(104, '1999-03-10', 'F', 'Bangalore', 'BTM Layout', '560076'),
(105, '1988-07-25', 'O', 'Hyderabad', 'Jubilee Hills', '500033');

-- Patient Phones
insert into Patient_phone values
(101, '8880001111'),
(102, '7770002222'),
(103, '6660003333'),
(104, '9990004444'),
(105, '5550005555');

-- Patient Emails
insert into Patient_email values
(101, 'rahul.k@xyz.com'),
(102, 'neha.s@xyz.com'),
(103, 'vikas.m@xyz.com'),
(104, 'anita.p@xyz.com'),
(105, 'alex.o@xyz.com');

-- Appointments
insert into Appointment values
(201, '2025-09-01', '10:00:00', 'Scheduled', 101, 1),
(202, '2025-09-02', '11:30:00', 'Completed', 102, 2),
(203, '2025-09-03', '09:00:00', 'Cancelled', 103, 3),
(204, '2025-09-04', '14:00:00', 'Scheduled', 104, 4),
(205, '2025-09-05', '16:00:00', 'Scheduled', 105, 5);

-- Payments
insert into Payment values
(301, 1500.00, '2025-09-01', 101, 201),
(302, 2000.00, '2025-09-02', 102, 202),
(303, 1800.00, '2025-09-03', 103, 203),
(304, 2200.00, '2025-09-04', 104, 204),
(305, 2500.00, '2025-09-05', 105, 205);

-- Payment Modes
insert into Payment_mode values
(301, 'Cash'),
(302, 'Card'),
(303, 'UPI'),
(304, 'Insurance'),
(305, 'Cash');

-- Prescriptions 
insert into Prescription values
(401, 'Paracetamol', '500mg', '5 days', 201),
(402, 'Amoxicillin', '250mg', '7 days', 202),
(403, 'Ibuprofen', '400mg', '3 days', 203),
(404, 'Cetirizine', '10mg', '10 days', 204),
(405, 'Metformin', '500mg', '30 days', 205);


-- Triggers
-- 1
DELIMITER $$

create trigger update_appointment_status_after_payment
after insert on Payment
for each row
begin
    update Appointment
    set status = 'Completed'
    where app_id = new.app_id;
end$$

DELIMITER ;

-- test example
insert into Payment values (306, 1800.00, '2025-09-06', 101, 201);
select app_id, status from Appointment where app_id = 201;


-- 2
create table Cancelled_Appointments (
    cancel_id int auto_increment primary key,
    app_id int,
    pat_id int,
    doc_id int,
    cancel_date datetime default current_timestamp,
    foreign key (app_id) references Appointment(app_id)
        on delete cascade
        on delete cascade
);

DELIMITER $$

create trigger log_cancelled_appointment
after update on Appointment
for each row
begin
    if new.status = 'Cancelled' and old.status <> 'Cancelled' then
        insert into Cancelled_Appointments (app_id, pat_id, doc_id)
        values (new.app_id, new.pat_id, new.doc_id);
    end if;
end$$

DELIMITER ;

-- testing 
update Appointment set status = 'Cancelled' where app_id = 202;
select * from Cancelled_Appointments;

-- Procedures
-- 1
DELIMITER $$

create procedure book_appointment(
    in p_app_id int,
    in p_app_date date,
    in p_app_time time,
    in p_pat_id int,
    in p_doc_id int
)
begin
    declare v_doc_count int default 0;
    declare v_pat_count int default 0;
    declare v_conflicts int default 0;

    select count(*) into v_doc_count from Doctor where doc_id = p_doc_id;
    if v_doc_count = 0 then
        signal sqlstate '45000' set message_text = 'Doctor not found';
    end if;

    select count(*) into v_pat_count from Patient where pat_id = p_pat_id;
    if v_pat_count = 0 then
        signal sqlstate '45000' set message_text = 'Patient not found';
    end if;

    select count(*) into v_conflicts
    from Appointment
    where doc_id = p_doc_id
      and app_date = p_app_date
      and app_time = p_app_time
      and status <> 'Cancelled';

    if v_conflicts > 0 then
        signal sqlstate '45000' set message_text = 'Time slot not available for selected doctor';
    end if;

    insert into Appointment(app_id, app_date, app_time, status, pat_id, doc_id)
    values (p_app_id, p_app_date, p_app_time, 'Scheduled', p_pat_id, p_doc_id);
end$$

DELIMITER ;

-- testing
call book_appointment(206, '2025-09-06', '10:30:00', 101, 1);
select * from Appointment where app_id = 206;

call book_appointment(207, '2025-09-06', '10:30:00', 102, 1);


-- Functions 
-- 1
DELIMITER $$

create function calculate_patient_age(p_pat_id int)
returns int
deterministic
begin
    declare v_dob date;
    declare v_age int;

    select dob into v_dob
    from Patient
    where pat_id = p_pat_id;

    set v_age = timestampdiff(year, v_dob, curdate());

    return v_age;
end$$

DELIMITER ;

-- testing 
select calculate_patient_age(101) as Patient_Age;

-- 2
DELIMITER $$

create function get_total_payment(p_pat_id int)
returns decimal(10,2)
deterministic
begin
    declare v_total decimal(10,2);

    select ifnull(sum(amount), 0)
    into v_total
    from Payment
    where pat_id = p_pat_id;

    return v_total;
end$$

DELIMITER ;

-- testing 
select get_total_payment(101) as Total_Amount_Paid;

-- join query
-- Retrieve all appointments with patient and doctor details:


SELECT a.app_id, a.app_date, a.app_time, a.status,
       p.pat_id, p.city AS patient_city, d.doc_id, d.f_name AS doctor_first_name, d.specialization
FROM Appointment a
JOIN Patient p ON a.pat_id = p.pat_id
JOIN Doctor d ON a.doc_id = d.doc_id;


-- nested query
-- Find all patients who have appointments with doctors specialized as 'Cardiologist': 
SELECT * FROM Patient
WHERE pat_id IN (
    SELECT pat_id FROM Appointment
    WHERE doc_id IN (
        SELECT doc_id FROM Doctor WHERE specialization = 'Cardiologist'
    )
);

