-- ISBN Decoder Database Schema
-- Run: psql -U postgres -d isbn_decoder -f schema.sql

CREATE TABLE IF NOT EXISTS isbn_prefix (
    prefix      VARCHAR(3) PRIMARY KEY,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS registration_group (
    id              SERIAL PRIMARY KEY,
    prefix          VARCHAR(3) NOT NULL REFERENCES isbn_prefix(prefix),
    group_code      VARCHAR(6) NOT NULL,
    country_region  TEXT NOT NULL,
    language        TEXT,
    UNIQUE (prefix, group_code)
);

CREATE TABLE IF NOT EXISTS decode_history (
    id               SERIAL PRIMARY KEY,
    isbn_input       VARCHAR(20) NOT NULL,
    prefix           VARCHAR(3),
    group_code       VARCHAR(6),
    registrant       TEXT,
    publication      TEXT,
    check_digit      CHAR(1),
    country_region   TEXT,
    language         TEXT,
    is_valid         BOOLEAN NOT NULL DEFAULT FALSE,
    decoded_at       TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Speed up history listing (ORDER BY decoded_at DESC)
CREATE INDEX IF NOT EXISTS idx_decode_history_decoded_at ON decode_history (decoded_at DESC);

-- ── Seed: Prefixes ──────────────────────────────────────────────────────────
INSERT INTO isbn_prefix (prefix, description) VALUES
    ('978', 'Bookland EAN – original ISBN space'),
    ('979', 'Bookland EAN – extended ISBN space')
ON CONFLICT DO NOTHING;

-- ── Seed: Registration Groups (978) ─────────────────────────────────────────
INSERT INTO registration_group (prefix, group_code, country_region, language) VALUES
-- English language
('978', '0',  'English-speaking countries',       'English'),
('978', '1',  'English-speaking countries',       'English'),
-- Western Europe
('978', '2',  'French-speaking countries',        'French'),
('978', '3',  'German-speaking countries',        'German'),
('978', '4',  'Japan',                            'Japanese'),
('978', '5',  'Russian Federation & former USSR', 'Russian'),
('978', '7',  'China',                            'Chinese'),
-- Small language groups
('978', '80', 'Czech Republic & Slovakia',        'Czech / Slovak'),
('978', '81', 'India',                            'English / Hindi'),
('978', '82', 'Norway',                           'Norwegian'),
('978', '83', 'Poland',                           'Polish'),
('978', '84', 'Spain',                            'Spanish'),
('978', '85', 'Brazil',                           'Portuguese'),
('978', '86', 'Serbia & former Yugoslavia',       'Serbian'),
('978', '87', 'Denmark',                          'Danish'),
('978', '88', 'Italy',                            'Italian'),
('978', '89', 'South Korea',                      'Korean'),
('978', '90', 'Netherlands & Flanders',           'Dutch'),
('978', '91', 'Sweden',                           'Swedish'),
('978', '92', 'International organizations',      'Multiple'),
('978', '93', 'India',                            'English / Hindi'),
('978', '94', 'Netherlands',                      'Dutch'),
-- 3-digit groups
('978', '950', 'Argentina',                       'Spanish'),
('978', '951', 'Finland',                         'Finnish'),
('978', '952', 'Finland',                         'Finnish'),
('978', '953', 'Croatia',                         'Croatian'),
('978', '954', 'Bulgaria',                        'Bulgarian'),
('978', '955', 'Sri Lanka',                       'Sinhala / Tamil'),
('978', '956', 'Chile',                           'Spanish'),
('978', '957', 'Taiwan',                          'Chinese'),
('978', '958', 'Colombia',                        'Spanish'),
('978', '959', 'Cuba',                            'Spanish'),
('978', '960', 'Greece',                          'Greek'),
('978', '961', 'Slovenia',                        'Slovenian'),
('978', '962', 'Hong Kong',                       'Chinese / English'),
('978', '963', 'Hungary',                         'Hungarian'),
('978', '964', 'Iran',                            'Persian'),
('978', '965', 'Israel',                          'Hebrew'),
('978', '966', 'Ukraine',                         'Ukrainian'),
('978', '967', 'Malaysia',                        'Malay'),
('978', '968', 'Mexico',                          'Spanish'),
('978', '969', 'Pakistan',                        'Urdu / English'),
('978', '970', 'Mexico',                          'Spanish'),
('978', '971', 'Philippines',                     'Filipino / English'),
('978', '972', 'Portugal',                        'Portuguese'),
('978', '973', 'Romania',                         'Romanian'),
('978', '974', 'Thailand',                        'Thai'),
('978', '975', 'Turkey',                          'Turkish'),
('978', '976', 'Caribbean community',             'English'),
('978', '977', 'Egypt',                           'Arabic'),
('978', '978', 'Nigeria',                         'English'),
('978', '979', 'Indonesia',                       'Indonesian'),
('978', '980', 'Venezuela',                       'Spanish'),
('978', '981', 'Singapore',                       'English / Malay / Chinese'),
('978', '982', 'South Pacific',                   'English'),
('978', '983', 'Malaysia',                        'Malay'),
('978', '984', 'Bangladesh',                      'Bengali'),
('978', '985', 'Belarus',                         'Belarusian'),
('978', '986', 'Taiwan',                          'Chinese'),
('978', '987', 'Argentina',                       'Spanish'),
('978', '988', 'Hong Kong',                       'Chinese / English'),
('978', '989', 'Portugal',                        'Portuguese')
ON CONFLICT DO NOTHING;

-- ── Seed: Registration Groups (979) ─────────────────────────────────────────
INSERT INTO registration_group (prefix, group_code, country_region, language) VALUES
('979', '10', 'France',                           'French'),
('979', '11', 'South Korea',                      'Korean'),
('979', '12', 'Italy',                            'Italian'),
('979', '8',  'United States',                    'English')
ON CONFLICT DO NOTHING;
