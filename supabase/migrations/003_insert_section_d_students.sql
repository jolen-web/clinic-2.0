-- Insert the CMSC173 Section D class
INSERT INTO public.classes (course_code, section, course_name, schedule, room, semester)
VALUES ('CMSC173', 'D', 'Data Structures and Algorithms', 'Tuesday-Friday 4:30-6:00 PM', 'TBA', '2025-S1')
ON CONFLICT DO NOTHING;

-- Get the class ID for section D
WITH cmsc173d_class AS (
    SELECT id FROM public.classes WHERE course_code = 'CMSC173' AND section = 'D' LIMIT 1
)
INSERT INTO public.students (campus_id, last_name, first_name, middle_name, email, enlistment_status, program, class_id)
VALUES
('202213057', 'VAFLOR', 'ADRIAN', 'PADEN', 'apvaflor1@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202208478', 'CABANOS', 'LIORA ZHAUNE', 'SEVILLA', 'lscabanos@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202209903', 'NUÑEZ', 'BAZER TIMOTHY', 'MIÑOZA', 'bmnunez1@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202211504', 'LLENES', 'JON ALEXANDER', 'SONZA', 'jsllenes@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202204719', 'DEE', 'FRANCIS PHILIPPE', 'SALIENDRA', 'fsdee1@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202207576', 'TAN', 'JOSHUA DAVID', 'LARGO', 'jltan11@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202255074', 'PADILLA', 'KIMBERLY', 'ACOSTA', 'kapadilla@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202207738', 'VISARRA', 'SAMUEL CHRISTOPHER', 'VILLARANTE', 'svvisarra@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202204720', 'ABELIDO', 'ANNE ELOISA', 'DAYDAYAN', 'adabelido@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202206602', 'MANIGO', 'JULIUS', 'MURILLO', 'jmmanigo@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202255070', 'ESCARRO', 'REX RUSSEL', 'DAVAN', 'rdescarro@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202204722', 'LAPAZ', 'JERMEL', 'BUGSANGIT', 'jblapaz@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202207224', 'RAMACULA', 'MARY JANNIN', 'SEVARE', 'msramacula@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202212540', 'CONDOR', 'FIEL', 'ENRIQUEZ', 'fecondor@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202209981', 'AUGUSTO', 'JAMAICA RURI', 'COMALING', 'jcaugusto@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202210002', 'RETUYA', 'MON ANDREW', 'PEREZ', 'mpretuya@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202200950', 'MAGDUGO', 'GABRIEL PAUL', 'ERMAC', 'gemagdugo@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202212772', 'DELA CERNA', 'LYNNETH KAY', 'RICAFORT', 'lrdelacerna1@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202255081', 'LOBITAÑA', 'ISABELA', 'MAGALLANES', 'imlobitana@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202206099', 'BAGAZIN', 'CHRISTINE MAE', 'CARDEÑO', 'ccbagazin@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202255117', 'PELAYO', 'MARCUS RAILEY', 'MANZANAL', 'mmpelayo@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202255121', 'DELA CRUZ', 'LEIAN CARL', 'INLAYO', 'lidelacruz1@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class)),
('202201368', 'MONTAÑO', 'ERL JOHN', 'RAMOS', 'ermontano@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173d_class))
ON CONFLICT (campus_id) DO NOTHING;
