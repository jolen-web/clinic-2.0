-- Insert the CMSC173 Section A class
INSERT INTO public.classes (course_code, section, course_name, schedule, room, semester)
VALUES ('CMSC173', 'A', 'Data Structures and Algorithms', 'Tuesday-Friday 3:00-4:30 PM', '408', '2025-S1')
ON CONFLICT DO NOTHING;

-- Get the class ID
WITH cmsc173_class AS (
    SELECT id FROM public.classes WHERE course_code = 'CMSC173' AND section = 'A' LIMIT 1
)
INSERT INTO public.students (campus_id, last_name, first_name, middle_name, email, enlistment_status, program, class_id)
VALUES
('202208888', 'FEROLINO', 'JILLIANE MAY', 'PAREDES', 'jpferolino@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202206072', 'LIGERO', 'BETTINA', 'CABALLES', 'bcligero1@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202204163', 'RULETE', 'JERIC ASHLEY', 'SALOMES', 'jsrulete@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202200674', 'PARAGES', 'PRINCESS MAE', 'BRUCES', 'pbparages@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202203153', 'DEEN', 'MARFRED JAMES', 'PO', 'mpdeen@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202214026', 'TORRES', 'JOHN ANGELO', 'BALINO', 'jbtorres6@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202201955', 'JARDIO', 'RENIER JAMES', 'CASINILLO', 'rcjardio@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202255018', 'DEIPARINE', 'LOUISE FERMIN', 'DESCALLAR', 'lddeiparine@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202255019', 'MILAY', 'MAXELL', 'GAHIT', 'mgmilay@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202209099', 'BANUAG', 'CARL LAWRENCE', 'CAJEGAS', 'ccbanuag@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202206085', 'BACARRA', 'DANEL LEVI', 'LIBANAN', 'dlbacarra@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202255030', 'OPLADO', 'AKHYRA', 'SAGAYNO', 'asoplado@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202208154', 'CATARINA', 'JOURDAN KEN', 'DIOCAMPO', 'jdcatarina@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202207622', 'OACAN', 'ANTON RAYMUND', 'MENDOZA', 'amoacan@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202009852', 'FIGUEROA', 'ZIEDELL ALEXANDER', 'CALIX', 'zcfigueroa@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202213715', 'DONAIRE', 'JED EDISON', 'JANUARIO', 'jjdonaire@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202212610', 'DELASAN', 'ARWIN', 'VILLARIAZA', 'avdelasan@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202212261', 'WONG', 'LARKHIYA JOHNNYL', 'CAGA', 'lcwong@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202208161', 'SUPATAN', 'RAETHAN CHRISTIAN', 'REPOLLO', 'rrsupatan@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202255009', 'TILACAS', 'AL GLENREY', 'ANDRIN', 'aatilacas@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202206374', 'LABISTE', 'JOVEN', 'PRADO', 'jplabiste@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202201270', 'MESA', 'CHRIZ IAN', 'DE CASTRO', 'cdmesa@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202205628', 'RODRIGUEZ', 'ANDREA PAULINE', 'CABILAO', 'acrodriguez4@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class)),
('202255068', 'VA-AY', 'CAESAR ISIDRO', 'NAVALES', 'cnvaay@up.edu.ph', 'Finalized', 'BSMAT', (SELECT id FROM cmsc173_class)),
('202201872', 'SAGRADO', 'SHELDON ARTHUR', 'MALUNJAO', 'smsagrado@up.edu.ph', 'Finalized', 'BSCS', (SELECT id FROM cmsc173_class))
ON CONFLICT (campus_id) DO NOTHING;
