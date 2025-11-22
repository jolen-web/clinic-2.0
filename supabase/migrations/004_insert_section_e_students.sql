-- Insert the CMSC173 Section E class
INSERT INTO public.classes (course_code, section, course_name, schedule, room, semester)
VALUES ('CMSC173', 'E', 'Data Structures and Algorithms', 'Monday-Thursday 3:00-4:30 PM', 'TBA', '2025-S1')
ON CONFLICT DO NOTHING;

-- Get the class ID for section E
WITH cmsc173e_class AS (
    SELECT id FROM public.classes WHERE course_code = 'CMSC173' AND section = 'E' LIMIT 1
)
INSERT INTO public.students (campus_id, last_name, first_name, middle_name, email, enlistment_status, program, class_id)
VALUES
('202206375', 'MONTEZON', 'CARLOS NIÑO', 'ARMODIA', 'camontezon@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202255128', 'TUAZON', 'CHRAINE PAUL', 'SUICO', 'cstuazon3@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202214023', 'BUSIÑOS', 'ALESSANDRA GWYNETH', 'RAYO', 'arbusinos@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202206230', 'LOPEZ', 'LANIEZA MARIE', 'BANGA', 'lblopez@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202211342', 'ANTIG', 'LANCE', 'PAJARES', 'lpantig@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202205292', 'PUERTO', 'JULIANA IVY', 'SILOR', 'jspuerto@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202255057', 'BELLO', 'NICO', 'DECHETA', 'ndbello@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202200956', 'SEÑORON', 'ANGEL GRACE', 'ACURIN', 'aasenoron@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202208359', 'BERANDOY', 'CALEB JOSH', 'SALMERON', 'csberandoy@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202255058', 'BANTUGAN', 'JANNA MAUREEN', 'AMORA', 'jabantugan1@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202255056', 'TROCIO', 'ANGELINNE', 'CABONELAS', 'actrocio1@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202208404', 'ALCORDO', 'RONAN ZAIREL', 'LOMONGGO', 'rlalcordo@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('201806815', 'GIBALAY', 'BON STEVE', 'LABESORES', 'blgibalay@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202200960', 'ALQUICER', 'RANDALL', 'APOLINARIO', 'raalquicer@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202255011', 'CACEREZ', 'JASMINE', 'CORONEL', 'jccacerez@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202109459', 'ARAÑAS', 'ANDRE MILAN', 'ABAD', 'aaaranas@up.edu.ph', 'Finalized', 'BSST', (SELECT id FROM cmsc173e_class)),
('202106052', 'HIMAYA', 'DOMINIQUE ALFRED', 'DESABELLE', 'ddhimaya@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202113547', 'DINOPOL', 'JONEL', 'LISONDRA', 'jldinopol@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class)),
('202107336', 'LUMACAD', 'RAEN CLARK', 'CALUNSAG', 'rclumacad@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173e_class))
ON CONFLICT (campus_id) DO NOTHING;
