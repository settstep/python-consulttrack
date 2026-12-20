from flask_babel import lazy_gettext

DISABILITY_TYPES = [
    ("KB", lazy_gettext("Physical Disability")),
    ("GB", lazy_gettext("Intellectual Disability")),
    ("LB", lazy_gettext("Learning Disability")),
    ("MB", lazy_gettext("Multiple Disabilities")),
    ("PB", lazy_gettext("Psychological Disability")),
    ("SB", lazy_gettext("Social Disability")),
]


CONTACT_TYPES = [
    ("personal", lazy_gettext("In Person")),
    ("telephone", lazy_gettext("Telephone")),
    ("online", lazy_gettext("Online")),
    ("email", lazy_gettext("Email")),
    ("sms", lazy_gettext("SMS")),
]

CONTACT_TYPE_LABELS = {
    "personal": "Persönlich",
    "telephone": "Telefonisch",
    "online": "Online",
    "email": "E-Mail",
    "sms": "SMS",
}


MIN_GDB = 20
MAX_GDB = 100
GDB_STEP = 10

MONTHS = [
    (1, "1"),
    (2, "2"),
    (3, "3"),
    (4, "4"),
    (5, "5"),
    (6, "6"),
    (7, "7"),
    (8, "8"),
    (9, "9"),
    (10, "10"),
    (11, "11"),
    (12, "12"),
]