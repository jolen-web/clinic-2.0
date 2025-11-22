-- Create classes table
CREATE TABLE IF NOT EXISTS public.classes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_code VARCHAR(20) NOT NULL,
    section VARCHAR(10) NOT NULL,
    course_name VARCHAR(100),
    schedule VARCHAR(100),
    room VARCHAR(50),
    semester VARCHAR(20),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create students table
CREATE TABLE IF NOT EXISTS public.students (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campus_id VARCHAR(20) UNIQUE NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    email VARCHAR(255) UNIQUE NOT NULL,
    enlistment_status VARCHAR(50),
    program VARCHAR(50),
    class_id UUID REFERENCES public.classes(id),
    group_id UUID REFERENCES public.groups(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes
CREATE INDEX idx_students_campus_id ON public.students(campus_id);
CREATE INDEX idx_students_email ON public.students(email);
CREATE INDEX idx_students_class_id ON public.students(class_id);
CREATE INDEX idx_students_group_id ON public.students(group_id);
