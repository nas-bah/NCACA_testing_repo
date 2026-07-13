"""Shared Form Four reference data — same 45 competencies used in the
standalone ncert-competency-api project, kept here so the team-schema
scripts don't depend on that other project's DB models."""

GRADE_ID = "form4"
GRADE_NAME = "Form Four (O-Level)"

SUBJECTS = ["English", "Kiswahili", "Mathematics", "Social Science", "Biology", "Computer Studies"]

# Maps the verbose subject strings used in the item bank docx to the short
# names used everywhere else (booklet section headers, competency.subject).
SUBJECT_ALIASES = {
    "English": "English",
    "Kiswahili": "Kiswahili",
    "Mathematics": "Mathematics",
    "Social Science": "Social Science",
    "Social Science (Civics, Geography & History)": "Social Science",
    "Biology": "Biology",
    "Biology (Track 1 --- Optional)": "Biology",
    "Computer Studies": "Computer Studies",
    "Computer Studies (Track 2 --- Optional)": "Computer Studies",
}

# (subject, competency_id, description) — competency_id doubles as the
# human-readable code (e.g. 'E-A1'), matching what's already tagged in
# the item bank, so no re-mapping is needed between the two.
COMPETENCIES = [
    ("English", "E-A1", "Start, intervene in and close a discussion on a familiar topic using suitable phrases"),
    ("English", "E-A2", "Present orally and in writing descriptions of complex subjects"),
    ("English", "E-A3", "Listen to and point out relevant information"),
    ("English", "E-B1", "Read, analyse texts and relate them to real-life situations"),
    ("English", "E-B2", "Read and understand long and complex factual texts"),
    ("English", "E-B3", "Scan a text for relevant information"),
    ("English", "E-C1", "Express points of view clearly and at length, orally and in writing"),
    ("English", "E-C2", "Read literary texts, appreciating messages and themes"),

    ("Kiswahili", "K-A1", "Speak and write in standard Kiswahili"),
    ("Kiswahili", "K-A2", "Listen to and understand conversations conducted in Kiswahili"),
    ("Kiswahili", "K-A3", "Write moderately long texts while following proper writing conventions"),
    ("Kiswahili", "K-B1", "Read and understand moderately long Kiswahili texts"),
    ("Kiswahili", "K-B2", "Analyse sentences"),
    ("Kiswahili", "K-B3", "Explain the growth and spread of Kiswahili during the colonial era and after independence"),
    ("Kiswahili", "K-C1", "Identify and compose works of written literature"),
    ("Kiswahili", "K-C2", "Critique and evaluate written literary works using appropriate criteria"),

    ("Mathematics", "M-A1", "Solve problems on coordinate geometry: lines, distance, parallel and perpendicular lines"),
    ("Mathematics", "M-A2", "Draw graphs of sine and cosine functions"),
    ("Mathematics", "M-B1", "Compute surface area and volume of objects"),
    ("Mathematics", "M-B2", "Draw three-dimensional figures by oblique projection; find angles between a line and a plane and between two planes"),
    ("Mathematics", "M-B3", "Apply sine and cosine rules to solve problems"),
    ("Mathematics", "M-C1", "Find the sum, difference and scalar multiplication of vectors and apply to practical problems"),
    ("Mathematics", "M-C2", "Use 2 x 2 matrices to solve simultaneous equations and problems on transformations"),
    ("Mathematics", "M-C3", "Calculate the probability of an event and perform simple combinations of probabilities"),

    ("Social Science", "SS-A1", "Utilise basic research skills and research output"),
    ("Social Science", "SS-A2", "Relate major climatic types to natural regions to plan and manage daily-life activities"),
    ("Social Science", "SS-A3", "Understand human population and settlement: distribution, change and associated problems"),
    ("Social Science", "SS-A4", "Examine environmental problems and take appropriate measures at national and global levels"),
    ("Social Science", "SS-B1", "Apply life skills to deal with real-life situations"),
    ("Social Science", "SS-B2", "Demonstrate and promote positive national cultural values"),
    ("Social Science", "SS-B3", "Analyse globalisation issues and alleviate their negative effects at a personal level"),
    ("Social Science", "SS-C1", "Explain the causes of major crises in capitalist countries and their impact on Africa"),
    ("Social Science", "SS-C2", "Evaluate the efforts and strategies of the African struggle for independence"),
    ("Social Science", "SS-C3", "Assess efforts for social and economic development in Africa after independence"),
    ("Social Science", "SS-C4", "Assess African efforts to promote international cooperation and interdependence"),

    ("Biology", "BIO-A1", "Use biological knowledge, concepts and principles to solve problems in daily life"),
    ("Biology", "BIO-A2", "Perform practical activities in growth processes, genetics and evolution"),
    ("Biology", "BIO-B1", "Apply genetic principles to improve animal and crop production"),
    ("Biology", "BIO-B2", "Use genetic knowledge to resolve socio-cultural conflicts"),
    ("Biology", "BIO-C1", "Develop positive attitudes towards VCT and care for people living with HIV and AIDS"),
    ("Biology", "BIO-C2", "Group and classify organisms by kingdom, phylum and class"),

    ("Computer Studies", "COMP-A1", "Manage database systems"),
    ("Computer Studies", "COMP-B1", "Create and deliver presentations"),
    ("Computer Studies", "COMP-C1", "Produce desktop publications"),
    ("Computer Studies", "COMP-C2", "Create multimedia publications"),
]
