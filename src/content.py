# Site content for 4700 Enterprises, from the approved copy doc
# "4700 Enterprises site copy and 10-year story" (rev 176, approved Dec 25, 2026).
# Spotify is the source for every year and count (Shekelton, Dec 18).
# Anything marked TODO is a placeholder that still needs a real file or link.

EMAIL = "publishingfor4700@gmail.com"
HANDLE = "@4700enterprises"
SITE_URL = "https://4700enterprises.net"  # the label's domain, confirmed Dec 27, 2026

# Social links. TODO: confirm each before launch.
# The Dec 20 audit found the YouTube channel; the TikTok account wasn't found then.
SOCIALS = [
    ("Instagram", "https://www.instagram.com/4700enterprises/", True),
    ("TikTok", "https://www.tiktok.com/@4700enterprises", False),
    ("YouTube", "https://www.youtube.com/@4700Enterprises", True),
    ("Spotify", "", False),
    ("Apple Music", "", False),
    ("Linktree", "", False),
]

NAV = [
    ("roster", "Roster"),
    ("releases", "Releases"),
    ("beats", "Beat store"),
    ("merch", "Merch"),
    ("services", "Services"),
    ("about", "About"),
    ("contact", "Contact"),
]

WHAT_WE_DO = [
    ("Music", "The label, and a home base for artists beyond it. Records from Biig Geech and Baloww, plus productions, features and projects with independent artists from outside the roster.", "See the roster", ("roster", "")),
    ("Sounds", "Beats and sample packs from the 4700 producers, with clear licenses you can buy in minutes.", "Visit the beat store", ("beats", "")),
    ("Services", "Studio engineering, marketing, creative brokering, project management and artist management for artists and brands.", "Start a project", ("services", "start")),
    ("Tools", "AI tools built for independent artists to plan, release and promote their music. Coming soon.", "Get on the list", ("services", "tools")),
]

ARTISTS = [
    {
        "slug": "baloww", "name": "Baloww", "meta": "Recording artist · North Miami, FL · With 4700 since 2023",
        "bio": [
            "Baloww is an artist from North Miami, Florida, who has been making music since 2014 and has been part of the 4700 family since 2023. His style is versatile and infectious, and his approach to music has always been genuine and ear bending. Whatever lane a record calls for, it still sounds like Baloww.",
            "Since joining 4700 he has kept a steady run of new music going. From 2024 to 2026 he released 3 albums and 15 singles, including Run Away in 2024, the album Baloww Pendergrass in 2025 and Cordial, which came with its own video. Earlier this year he released his album Love Under Surveillance, along with the single Taki & Mahi Mahi with Blackmon Don.",
        ],
        "stats": [("3", "albums"), ("15", "singles"), ("2024 to 2026", "")],
        "buttons": [("Listen on Spotify", "https://open.spotify.com/artist/6B9ecK99kgCHjGXuIZYv7j"), ("Apple Music", "https://music.apple.com/us/artist/baloww/1371214744"), ("Watch Cordial", ""), ("Follow @369baloww_ale", "https://www.instagram.com/369baloww_ale/")],
    },
    {
        "slug": "biig-geech", "name": "Biig Geech", "meta": "Recording artist · South Florida · With 4700 since 2023",
        "bio": [
            "Biig Geech is an artist from South Florida with a powerful presence and a style that is all his own. He has been making music for more than 10 years, and he has been with 4700 since 2023. That experience shows in every record he puts out.",
            "From 2024 to 2026 he released 2 albums and 9 singles, including Geechie\u2019s Laboratory with Suppa in 2025 and Lang in 2026. His latest release, the album Earth Tones, came out this October.",
        ],
        "stats": [("2", "albums"), ("9", "singles"), ("2024 to 2026", "")],
        "buttons": [("Listen to Earth Tones", "https://open.spotify.com/album/620G1YaQ4BFeCanWmtj1Ln"), ("Apple Music", "https://music.apple.com/us/artist/biig-geech/1508702002"), ("Follow @geechietaughtme_", "https://www.instagram.com/geechietaughtme_/")],
    },
]

PRODUCERS = [
    ("blackmon-don", "Blackmon Don", "Producer, artist, engineer, cofounder · North Miami, FL",
     "Blackmon Don is a producer, artist, engineer and cofounder of 4700 Enterprises from North Miami, Florida. His euphoric, inventive style has made waves in the South Florida scene, and as an engineer he sets the sound standard every 4700 record is held to. His own catalog runs from the album 1st to the 1st in 2020 to Natural Selection in 2025, along with the Velvet FM instrumental series."),
    ("suppa", "Suppa", "Producer, manager, cofounder · Miami Gardens, FL",
     "Suppa is a producer, manager and cofounder of 4700 Enterprises from Miami Gardens, Florida. His infectious drum patterns and fresh approach to production have led to some standout records, and he brings the same sharp ear to managing the label\u2019s artists. Recent projects include Let The Beat Sang and Geechie\u2019s Laboratory with Biig Geech in 2025, and Blue Lily Water and Before The SZN in 2026."),
    ("flaco-royale", "Flaco Royale", "Producer · Miami, FL",
     "Flaco Royale is a producer from Miami, Florida, with a long career in the South Florida scene. His drum patterns and approach to production made him one of the label\u2019s first signings. His debut album, Flacodopolis Vol. 1, came out in 2021 and is still a favorite today, and he followed it with Punto Azul, an instrumental EP, in 2022."),
    ("timothy-branch", "Timothy Branch", "Producer · South Florida",
     "Timothy Branch is a producer from South Florida known for thought provoking instrumentals and detailed song arrangements. His records can be intense and calming at the same time, and his debut single, You Say You Understand, helped define the label\u2019s early sound. He followed it with What You Give, Krystal Lake and The Dying."),
    ("cj-ali", "CJ Ali", "Producer · South Florida",
     "CJ Ali is a producer from South Florida who captures listeners with heartfelt music and a drumming ability that has made for some of the label\u2019s best records. His debut album, Ups and Downs, came out in 2022 as one of the first full projects released under 4700, and he has since released the singles One You Love in 2024 and MYSTERY BOX in 2025."),
    ("miik", "Miik", "Producer, A&R, executive, engineer · Miramar, FL",
     "Miik, who also goes by 2k and Infinite Sound, is a producer, A&R, executive and engineer from Miramar, Florida. His range as both an engineer and a producer has helped shape some of the strongest records in the 4700 catalog. As Infinite Sound MIA, he released the album INFINITESOUNDFOREVER, Vol. 3 in 2026."),
]

# Filter chips on the Releases page: slug -> name
PEOPLE = {
    "baloww": "Baloww", "biig-geech": "Biig Geech", "blackmon-don": "Blackmon Don", "suppa": "Suppa",
    "flaco-royale": "Flaco Royale", "timothy-branch": "Timothy Branch", "cj-ali": "CJ Ali", "miik": "Miik",
}

# Catalog from the copy doc (Spotify, Dec 18). (title, artist slugs, credit line, year, kind, has video)
# Spotify links per release are in SPOTIFY_ALBUM below. Apple Music per release: still to add.
_R = []
def r(title, who, credit, year, kind, video=False):
    _R.append({"t": title, "a": who, "c": credit, "y": year, "k": kind, "v": video})

# Baloww
r("Love Under Surveillance", ["baloww"], "Baloww", 2026, "Album")
r("Baloww Pendergrass", ["baloww"], "Baloww", 2025, "Album")
r("Test Drive", ["baloww"], "Baloww", 2024, "Album")
r("Taki & Mahi Mahi", ["baloww", "blackmon-don"], "Baloww with Blackmon Don", 2026, "Single")
r("Condo in Congo", ["baloww", "blackmon-don"], "Baloww with Blackmon Don", 2025, "Single")
for t in ["Off The Liq", "Put It On Me", "El Hetoww", "Checked Out", "Sangria White", "Get Lit", "Hating On Me", "Mr. Fantastic"]:
    r(t, ["baloww"], "Baloww", 2025, "Single")
r("Cordial", ["baloww"], "Baloww", 2025, "Single", True)
r("Right On Brother", ["baloww"], "Baloww", 2025, "Single")
r("Still Locked In", ["baloww"], "Baloww", 2024, "Single")
r("IDGAF", ["baloww", "suppa"], "Baloww with Suppa", 2024, "Single")
r("Run Away", ["baloww", "suppa"], "Baloww with Suppa", 2024, "Single")
r("Bottle Life", ["baloww"], "Allô Tonton featuring Baloww", 2025, "Feature")
# Biig Geech
r("Earth Tones", ["biig-geech"], "Biig Geech", 2026, "Album")
r("Geechie\u2019s Laboratory", ["biig-geech", "suppa"], "Biig Geech with Suppa", 2025, "Album")
for t in ["Lang", "Go", "Phantom", "Conceited"]:
    r(t, ["biig-geech"], "Biig Geech", 2026, "Single")
r("Double Cup Dreams", ["biig-geech", "suppa"], "Biig Geech, Suppa", 2025, "Single")
r("Don\u2019t Ask Me (You Know You Fine Shyt)", ["biig-geech", "suppa"], "Biig Geech, Suppa", 2025, "Single")
for t in ["Friends Do", "Babe", "Slime"]:
    r(t, ["biig-geech"], "Biig Geech", 2025, "Single")
r("Medusa", ["biig-geech"], "Biig Geech", 2021, "Release")
# Blackmon Don
r("Velvet FM II", ["blackmon-don"], "Blackmon Don", 2025, "Album, instrumentals")
r("Natural Selection", ["blackmon-don"], "Blackmon Don", 2025, "Album")
r("1st to the 1st", ["blackmon-don"], "Blackmon Don", 2020, "Album")
r("Velvet FM", ["blackmon-don"], "Blackmon Don", 2023, "EP, instrumentals")
r("In The Lonely Hour", ["blackmon-don"], "Blackmon Don", 2021, "EP")
r("IN THE AIR", ["blackmon-don"], "Blackmon Don", 2025, "Single")
r("Hard On A Hoe", ["blackmon-don"], "Blackmon Don", 2024, "Single")
r("Roverlite", ["blackmon-don"], "Blackmon Don", 2022, "Single")
for t in ["Sick Reprise", "Lemon Lime", "Gu Kris II"]:
    r(t, ["blackmon-don"], "Blackmon Don", 2020, "Single")
# Suppa
r("Before The SZN", ["suppa"], "Suppa", 2026, "Album")
r("Blue Lily Water", ["suppa"], "Suppa", 2026, "Album")
r("Let The Beat Sang", ["suppa"], "Suppa", 2025, "Album")
r("Suppa Sunday", ["suppa"], "Suppa", 2023, "Album")
for t in ["Stay For A Minute", "Tips & Temptation", "Silk Press", "Table For 1", "Soft Life", "Mixed Signals", "Knock Twice", "Too Good To Stop"]:
    r(t, ["suppa"], "Suppa", 2026, "Single")
for t in ["Rock The World", "Freedom", "Nothing Above Me"]:
    r(t, ["suppa"], "Suppa", 2025, "Single")
r("Pop This Top", ["suppa", "baloww"], "Suppa featuring Baloww", 2025, "Single")
r("Roll Some", ["suppa"], "Suppa", 2024, "Single")
r("Built for It", ["suppa"], "Suppa", 2023, "Single")
r("First Class", ["suppa"], "Suppa", 2022, "Single")
r("Lebron Wade", ["suppa"], "Suppa", 2022, "Single")
# Flaco Royale
r("Punto Azul", ["flaco-royale"], "Flaco Royale", 2022, "EP, instrumental")
r("Flacodopolis Vol. 1", ["flaco-royale"], "Flaco Royale", 2021, "Album")
# Timothy Branch
r("The Dying", ["timothy-branch"], "Timothy Branch", 2023, "Single")
r("Krystal Lake", ["timothy-branch"], "Timothy Branch", 2022, "Single")
r("What You Give", ["timothy-branch"], "Timothy Branch", 2021, "Single")
r("You Say You Understand (YSYU)", ["timothy-branch"], "Timothy Branch", 2021, "Single")
# CJ Ali
r("MYSTERY BOX", ["cj-ali"], "CJ Ali", 2025, "Single")
r("One You Love", ["cj-ali"], "CJ Ali with Sko Gudiño", 2024, "Single")
r("Ups and Downs", ["cj-ali"], "CJ Ali", 2022, "Album")
# Miik (Infinite Sound MIA on Spotify)
r("INFINITESOUNDFOREVER, Vol. 3", ["miik"], "Infinite Sound MIA (Miik)", 2026, "Album")
for t in ["Real Go Getta", "GOAT CYPHER", "Straight Brack Cypher"]:
    r(t, ["miik"], "Infinite Sound MIA (Miik)", 2025, "Single")

_ORDER = {"Album": 0, "Album, instrumentals": 0, "EP": 1, "EP, instrumentals": 1, "EP, instrumental": 1, "Single": 2, "Feature": 3, "Release": 3}
RELEASES = sorted(_R, key=lambda x: (-x["y"], _ORDER.get(x["k"], 9)))

LICENSES = [
    ("Basic lease", "$29.99", "MP3 file. Up to 25,000 streams and one music video. Good for demos and first releases.", None),
    ("Premium lease", "$49.99", "WAV file. Up to 100,000 streams, one music video and paid live shows. Good for a full release.", None),
    ("Unlimited lease", "$149.99", "WAV plus track outs (the separate parts of the beat). Unlimited streams, videos and shows.", None),
    ("Exclusive", "from $499", "The beat is yours alone and comes off the store, with track outs included.", "Make an offer"),
]

PACKS = [
    ("4700 Drum Vault, Vol. 1", "The drums behind ten years of 4700 records"),
    ("South Florida Heat", "Hard hitting drums and percussion"),
    ("Sunday Sessions", "Soulful loops and keys, a nod to Suppa Sunday"),
    ("Earth Tones Kit", "One shots and textures in the spirit of Biig Geech\u2019s new album"),
    ("Ten Year Kit", "A producer team pack with a sound from each 4700 producer"),
]

# TODO: real beat catalog (titles, producers, BPM, key, previews). These rows are samples.
SAMPLE_BEATS = [
    ("B-001", "Sample beat 01", "Producer name", 142, "F minor", "Trap", "2:58"),
    ("B-002", "Sample beat 02", "Producer name", 96, "A minor", "R&B", "3:12"),
    ("B-003", "Sample beat 03", "Producer name", 150, "C# minor", "Drill", "2:44"),
    ("B-004", "Sample beat 04", "Producer name", 88, "E flat major", "Soul", "3:30"),
    ("B-005", "Sample beat 05", "Producer name", 130, "G minor", "Hip-hop", "2:51"),
    ("B-006", "Sample beat 06", "Producer name", 76, "D major", "Boom bap", "3:05"),
]

FAQ = [
    ("How do I get my files?", "Right after checkout, by download link and email."),
    ("Can I upgrade my license later?", f"Yes. Email {EMAIL} with your order number and you only pay the difference."),
    ("Do I need to credit the producer?", "Yes. Please credit as \u201cProd. by [producer name]\u201d wherever the song is released."),
    ("What happens when I reach my stream limit?", "Upgrade to the next license, and your song stays up."),
]

SERVICES = [
    ("Studio Engineering", "Recording, mixing and mastering, held to the same warm, clear, punchy standard as every 4700 release."),
    ("Marketing", "Release plans, content and promotion that give your music a real push before and after release day."),
    ("Creative Brokering", "We match you with vetted creatives from our network for cover art, video, motion graphics and social content."),
    ("Project Management", "We run your single, album or campaign from start to finish, keeping every deadline and deliverable on track."),
    ("Artist Management", "Hands on guidance for independent artists, from planning releases to finding the right opportunities."),
]

STEPS = [
    ("Tell us about the project", "Fill out the short form below."),
    ("We match you", "We pick the right engineer, creative or manager for the job and send you a quote."),
    ("We deliver", "You get updates along the way and files you can use right away."),
]

# Budget and timeline options are not in the copy doc: Claude's picks, for his review.
BUDGETS = ["Under $500", "$500 to $1,500", "$1,500 to $5,000", "$5,000 and up", "Not sure yet"]
TIMELINES = ["As soon as possible", "Within a month", "1 to 3 months", "Not sure yet"]

STORY = [
    ("2017", "The start", "Shekelton \u201cBlackmon Don\u201d Jean, from North Miami, and Tavares \u201cSuppa\u201d Kidd, from Miami Gardens, founded 4700 Enterprises. The vision was simple. Find independent talent, help it grow, and get it in front of a new wave of streamers and music fans. The label took its time to build its foundations, offering production and engineering while the two founders sharpened their own craft."),
    ("2020 to 2021", "The first signings", "After time working in recording studios, Blackmon and Suppa signed the label\u2019s first producers: Flaco Royale, Timothy Branch and CJ Ali. Miik joined the producer team in 2021. Their sound became the cornerstone of 4700, and every one of them is still part of the team today."),
    ("2021 to 2022", "The first releases", "Flaco Royale\u2019s debut album Flacodopolis Vol. 1 landed in 2021 to a warm response and is still a favorite today. Timothy Branch released his debut single, You Say You Understand, the same year. In 2022 Flaco followed with the instrumental EP Punto Azul, and CJ Ali released his debut album, Ups and Downs."),
    ("2023", "Artists join the roster", "4700 signed its first recording artists, Baloww and Biig Geech. For the first time, the label had voices of its own to build around, and both artists got to work right away."),
    ("2024 to 2026", "The run", "The next three years were the busiest in the label\u2019s history. Baloww released 3 albums and 15 singles, from Run Away in 2024 and the album Baloww Pendergrass in 2025 to Cordial and its video in 2025, and his 2026 album Love Under Surveillance. Biig Geech released 2 albums and 9 singles, including Geechie\u2019s Laboratory with Suppa in 2025, Lang in 2026 and Earth Tones this October. Together, that is 5 albums and 24 singles in three years."),
    ("2027", "More than a label", "For our tenth year, 4700 is becoming a media company. The label stays at the center, with Biig Geech and Baloww leading the music and our producers behind them. Around it, we are opening a beat store and sample packs, offering studio engineering, marketing, creative brokering, project management and artist management to artists inside and outside the roster, and building AI tools for independent artists. Same family, bigger doors."),
]

PRESS_SHORT = "4700 Enterprises is an independent media company from South Florida, founded in 2017 by Shekelton \u201cBlackmon Don\u201d Jean and Tavares \u201cSuppa\u201d Kidd. Home to artists Baloww, Biig Geech and Nayla Sky and a team of six producers, 4700 also runs a beat store, creative services and AI tools for independent artists."
PRESS_LONG = "Founded in 2017 by producers Shekelton \u201cBlackmon Don\u201d Jean and Tavares \u201cSuppa\u201d Kidd, 4700 Enterprises started as an independent label with a simple goal: sign, develop and release independent talent the right way. Its producer team, including Flaco Royale, Timothy Branch, CJ Ali and Miik, shaped a warm, clear, hard hitting hip hop sound. In 2023 the label signed its first recording artists, Baloww and Biig Geech, who went on to release 5 albums and 24 singles between them from 2024 to 2026. In 2027, its tenth year, 4700 became a media company, adding a beat store, creative services and AI tools."

FACTS = [
    ("Founded", "2017"),
    ("Based in", "South Florida"),
    ("Founders", "Shekelton \u201cBlackmon Don\u201d Jean and Tavares \u201cSuppa\u201d Kidd"),
    ("Artists", "Baloww, Biig Geech"),
    ("Producers", "Blackmon Don, Suppa, Flaco Royale, Timothy Branch, CJ Ali, Miik"),
    ("Releases, 2024 to 2026", "5 albums and 24 singles"),
    ("What 4700 does", "Label, beat store and sample packs, studio engineering, marketing, creative brokering, project management, artist management, AI tools (coming soon)"),
    ("Socials", HANDLE),
    ("Press contact", EMAIL),
]

FOUNDERS = [
    ("Shekelton \u201cBlackmon Don\u201d Jean", "Cofounder", "Producer, artist and engineer from North Miami, Florida, known for a euphoric, inventive production style in the South Florida scene."),
    ("Tavares \u201cSuppa\u201d Kidd", "Cofounder", "Producer and manager from Miami Gardens, Florida, known for infectious drum patterns and a sharp ear for records."),
]

# Photos cropped from the Dec 15 site designs (round 3), which used the label's 2024 site and Instagram photos.
# They are low resolution: swap in the original files before launch. Files live in src/photos/.
# Covers: Spotify artwork, read from each artist's Spotify discography page on Dec 27, 2026. Swap in the original artwork files before launch for full quality.
COVERS = {
    'Earth Tones': 'cover-earth-tones',
    'Lang': 'cover-lang',
    'Go': 'cover-go',
    'Phantom': 'cover-phantom',
    'Conceited': 'cover-conceited',
    'Double Cup Dreams': 'cover-double-cup-dreams',
    'Don’t Ask Me (You Know You Fine Shyt)': 'cover-dont-ask-me-you-know-you-fine-shyt',
    'Friends Do': 'cover-friends-do',
    'Geechie’s Laboratory': 'cover-geechies-laboratory',
    'Babe': 'cover-babe',
    'Slime': 'cover-slime',
    'Medusa': 'cover-medusa',
    'Taki & Mahi Mahi': 'cover-taki-mahi-mahi',
    'Love Under Surveillance': 'cover-love-under-surveillance',
    'Condo in Congo': 'cover-condo-in-congo',
    'Bottle Life': 'cover-bottle-life',
    'Off The Liq': 'cover-off-the-liq',
    'Put It On Me': 'cover-put-it-on-me',
    'El Hetoww': 'cover-el-hetoww',
    'Checked Out': 'cover-checked-out',
    'Sangria White': 'cover-sangria-white',
    'Get Lit': 'cover-get-lit',
    'Hating On Me': 'cover-hating-on-me',
    'Baloww Pendergrass': 'cover-baloww-pendergrass',
    'Mr. Fantastic': 'cover-mr-fantastic',
    'Cordial': 'cover-cordial',
    'Right On Brother': 'cover-right-on-brother',
    'Still Locked In': 'cover-still-locked-in',
    'Test Drive': 'cover-test-drive',
    'IDGAF': 'cover-idgaf',
    'Run Away': 'cover-run-away',
    'Velvet FM II': 'cover-velvet-fm-ii',
    'Natural Selection': 'cover-natural-selection',
    'IN THE AIR': 'cover-in-the-air',
    'Hard On A Hoe': 'cover-hard-on-a-hoe',
    'Velvet FM': 'cover-velvet-fm',
    'Roverlite': 'cover-roverlite',
    'In The Lonely Hour': 'cover-in-the-lonely-hour',
    'Sick Reprise': 'cover-sick-reprise',
    'Lemon Lime': 'cover-lemon-lime',
    '1st to the 1st': 'cover-1st-to-the-1st',
    'Gu Kris II': 'cover-gu-kris-ii',
    'Stay For A Minute': 'cover-stay-for-a-minute',
    'Tips & Temptation': 'cover-tips-temptation',
    'Silk Press': 'cover-silk-press',
    'Table For 1': 'cover-table-for-1',
    'Before The SZN': 'cover-before-the-szn',
    'Soft Life': 'cover-soft-life',
    'Mixed Signals': 'cover-mixed-signals',
    'Knock Twice': 'cover-knock-twice',
    'Too Good To Stop': 'cover-too-good-to-stop',
    'Blue Lily Water': 'cover-blue-lily-water',
    'Rock The World': 'cover-rock-the-world',
    'Pop This Top': 'cover-pop-this-top',
    'Let The Beat Sang': 'cover-let-the-beat-sang',
    'Freedom': 'cover-freedom',
    'Nothing Above Me': 'cover-nothing-above-me',
    'Roll Some': 'cover-roll-some',
    'Suppa Sunday': 'cover-suppa-sunday',
    'Built for It': 'cover-built-for-it',
    'First Class': 'cover-first-class',
    'Lebron Wade': 'cover-lebron-wade',
    'Punto Azul': 'cover-punto-azul',
    'Flacodopolis Vol. 1': 'cover-flacodopolis-vol-1',
    'The Dying': 'cover-the-dying',
    'Krystal Lake': 'cover-krystal-lake',
    'What You Give': 'cover-what-you-give',
    'You Say You Understand (YSYU)': 'cover-you-say-you-understand-ysyu',
    'MYSTERY BOX': 'cover-mystery-box',
    'One You Love': 'cover-one-you-love',
    'Ups and Downs': 'cover-ups-and-downs',
    'INFINITESOUNDFOREVER, Vol. 3': 'cover-infinitesoundforever-vol-3',
    'Real Go Getta': 'cover-real-go-getta',
    'GOAT CYPHER': 'cover-goat-cypher',
    'Straight Brack Cypher': 'cover-straight-brack-cypher',
}
ARTIST_PHOTOS = {
    "baloww": ("artist-baloww", "baloww-outside"),
    "biig-geech": ("artist-biig-geech", "geech-garden"),
}
PRODUCER_PHOTOS = {
    "blackmon-don": "f-blackmon-don", "suppa": "f-suppa", "flaco-royale": "f-flaco-royale",
    "cj-ali": "f-cj-ali", "timothy-branch": "f-timothy-branch",
}
GROUP_PHOTO = "group"

# Short timeline for the home page and About page strip (from the approved 10-year story)
TIMELINE = [
    ("2017", "Founded", "Blackmon Don and Suppa start 4700 Enterprises."),
    ("2020", "First signings", "Flaco Royale, Timothy Branch and CJ Ali sign. Miik joins in 2021."),
    ("2021", "First releases", "Flacodopolis Vol. 1, You Say You Understand, then Punto Azul and Ups and Downs."),
    ("2023", "Artists join", "Baloww and Biig Geech sign as the first recording artists."),
    ("2024", "The run", "5 albums and 24 singles in three years."),
    ("2027", "Media company", "Beat store, creative services and AI tools."),
]

ROUTES = [
    ("C-01", "Projects and services", "Studio engineering, marketing and more. Fastest way to a quote.", "Projects"),
    ("C-02", "Beat store help", "Questions about a purchase or a license.", "Beat store"),
    ("C-03", "Press and media", "Interviews, features and the press kit.", "Press"),
    ("C-04", "Everything else", "Anything that doesn\u2019t fit the others.", "Other"),
]

# Tags under each service, taken from the approved service descriptions
SERVICE_TAGS = {
    "Studio Engineering": ["Recording", "Mixing", "Mastering"],
    "Marketing": ["Release plans", "Content", "Promotion"],
    "Creative Brokering": ["Cover art", "Video", "Motion graphics", "Social content"],
    "Project Management": ["Singles", "Albums", "Campaigns"],
    "Artist Management": ["Release planning", "Opportunities"],
}

# Merch store. Products and prices are SAMPLES for the layout (from the Dec 15 designs and the earlier site code), not approved.
# (id, title, category, price in cents, colors, tag, shape for the drawn mockup)
# Merch: the products in the label's Printful account, read Dec 25, 2026.
# Prices are the retail prices set in Printful, in cents, by size.
# (id, title, category, {size: cents}, colors, tag, drawn shape, (color, photo) or None, blank)
_TEE = {"S": 2750, "M": 2750, "L": 2750, "XL": 2750, "2XL": 3000, "3XL": 3250}
_LS = {"S": 2500, "M": 2500, "L": 2500, "XL": 2500, "2XL": 2750}
_HOOD = {"S": 4795, "M": 4795, "L": 4795, "XL": 4795, "2XL": 4995, "3XL": 5195}
MERCH = [
    ("PF-01", "4700 Enterprises Hoodie", "Hoodies", _HOOD, ["Black", "Maroon", "Navy Blazer", "Team Royal"], "", "hoodie", None, "Cotton Heritage M2580 premium pullover hoodie"),
    ("PF-02", "4700 Enterprises Crew Shirt", "Tees", _TEE, ["Black", "Carbon Grey", "Charcoal Heather", "White"], "", "tee", ("Black", "merch-crew-black"), "Cotton Heritage MC1086 heavyweight T-shirt"),
    ("PF-03", "4700 Long Sleeve Shirt", "Long sleeves", _LS, ["Black"], "", "longsleeve", ("Black", "merch-longsleeve-black"), "Next Level 3601 cotton long sleeve T-shirt"),
]
MERCH_SOURCE = "Printful, read Dec 25, 2026"


# ---------- Dec 27 round: new copy (not in the approved copy doc; needs Shekelton's okay) ----------
ROTATE = ["records", "beats", "campaigns", "artists", "tools"]

LANES = [
    ("fan", "I’m a fan", "Press play on ten years of 4700.",
     "New albums, deep cuts from the catalog and merch printed when you order it. Start with Earth Tones and work backwards.",
     [("Hear the music", ("releases",)), ("Shop merch", ("merch",))]),
    ("artist", "I’m an artist", "Your next record starts here.",
     "Lease a beat tonight, book a mix, or bring us the whole project. Our producers and engineers have been doing this independently since 2017.",
     [("Shop beats", ("beats",)), ("Start a project", ("services", "start"))]),
    ("brand", "I’m a brand", "Sound and culture, from the inside.",
     "Campaigns, creative direction and music for brands that want to reach people the real way. Tell us what you’re building.",
     [("See services", ("services",)), ("Talk to us", ("contact",))]),
    ("press", "I’m press", "The story, ready to run.",
     "Bios, the fact sheet, logos and press photos in one place, plus a direct line for interviews.",
     [("Open the press kit", ("press",)), ("Email us", ("contact",))]),
]

WHY = [
    ("Independent since day one", "No major label and no middleman. Every call is made by us and our artists."),
    ("Producers first", "4700 was started by two producers, so the sound always comes first."),
    ("Built for the long run", "Ten years in, we’re building the services and tools we wished we had at the start."),
]

HOME_COPY = {
    "wwd": ("Four ways in. One sound.", "Everything we do starts in the studio and ends with your music in people’s ears."),
    "roster": "The voices and the hands behind the 4700 sound.",
    "beats_t": "Find the beat. Write the song.",
    "services_t": "Your record deserves a team",
    "timeline_t": "Ten years, no shortcuts",
    "merch_lead": "The 4700 Enterprises hoodie, crew shirt and long sleeve. Printed when you order, shipped to your door.",
}

# a short hook under each page title
HOOKS = {
    "roster": "Three voices. Six producers. One family.",
    "releases": "Every album and single since 2017, in one place.",
    "beats": "Lease today. Record tonight.",
    "merch": "Wear the label.",
    "services": "From the first session to release day.",
    "about": "Ten years independent, and just getting started.",
    "contact": "Tell us what you need. We reply within 1 to 3 business days.",
    "press": "Bios, photos and facts, ready to download.",
}

QUICK = [("releases", "Listen"), ("beats", "Beats"), ("merch", "Merch"), ("contact", "Contact")]


# Policies page. Refund and return terms approved by Shekelton Dec 27, 2026 ("These work"),
# from the Stripe website review draft. [FILL IN] items are his to give.
POLICY_FILL = {"phone": "(786) 475-3139", "address": "7750 Okeechobee Blvd, West Palm Beach, FL 33411", "ship_days": "2 to 5", "cards": "Visa, Mastercard, American Express and Discover"}
POLICIES = [
    ("delivery", "Delivery", [
        "Beats and sample packs are digital. Your download link shows right after checkout and is emailed to the address you used. If it doesn’t arrive within 1 hour, email {email} with your order number and we’ll resend it.",
        "Merch is printed to order and shipped by our print partner. Most orders ship within {ship_days} business days, and tracking is emailed when it ships. Shipping costs and countries are shown at checkout.",
    ]),
    ("refunds", "Refunds on digital sales", [
        "Because beats and sample packs are delivered instantly, all digital sales are final once the files are downloaded. We will refund or fix your order if you were charged twice for the same item, or if your files never arrived or are damaged and we can’t resend working ones.",
        "Email {email} within 7 days of purchase with your order number. Approved refunds go back to the original payment method within 5 to 10 business days.",
        "License upgrades: you only pay the difference. Exclusive rights are final once the contract is signed and the files are delivered.",
    ]),
    ("returns", "Merch returns", [
        "Merch is made to order, so we don’t take returns for size or a change of mind.",
        "If an item arrives damaged, misprinted or wrong, email {email} with your order number and a photo within 30 days of delivery, and we’ll send a replacement or a refund.",
    ]),
    ("offer", "The bundle offer", [
        "Buy any two leases, get a third free: add three leases and the lowest-priced one is free, for every three in your cart. No code needed. It can’t be combined with other offers and it can end at any time.",
    ]),
    ("privacy", "Privacy", [
        "We collect your name, email and order details to deliver your purchase and answer your questions. Card payments are handled by Stripe, and we never see or store your full card number.",
        "We don’t sell your information. If you join our email list, you can unsubscribe at any time. Questions go to {email}.",
    ]),
    ("payments", "Payments and security", [
        "All prices are in US dollars (USD). Checkout runs on Stripe over a secure (https) connection. We accept {cards}.",
    ]),
    ("contact", "Contact", [
        "Email {email}. Phone {phone}. We answer within 2 business days.",
        "4700 Enterprises LLC, {address}. Based in South Florida.",
    ]),
]
HOOKS["policies"] = "Straight answers, before you buy."


# Streaming links, from Spotify and Apple Music pages read Dec 27, 2026.
SPOTIFY_ALBUM = {
    'Earth Tones': "https://open.spotify.com/album/620G1YaQ4BFeCanWmtj1Ln",
    'Lang': "https://open.spotify.com/album/0ijvkqrthoeLbbEU7oVIMq",
    'Go': "https://open.spotify.com/album/37huj3WyIE8t6HrUllrtyT",
    'Phantom': "https://open.spotify.com/album/6ai0pMMjWQaHOnGmi5jEb9",
    'Conceited': "https://open.spotify.com/album/7DKPlxApuKc2HlMheLM7rr",
    'Double Cup Dreams': "https://open.spotify.com/album/3yBHtJqDmspTOP65uiBBxW",
    'Don’t Ask Me (You Know You Fine Shyt)': "https://open.spotify.com/album/522VY2BpU2IDllxo5iEd3b",
    'Friends Do': "https://open.spotify.com/album/4MgxKLmsFQINQeO85yopqH",
    'Geechie’s Laboratory': "https://open.spotify.com/album/09W52Hb4cyDEtD2aZKVjBZ",
    'Babe': "https://open.spotify.com/album/2fjZZpe9IFhdEyCHAKmGqe",
    'Slime': "https://open.spotify.com/album/7uoWRD3x77QqZAlZZyskom",
    'Medusa': "https://open.spotify.com/album/5xzozVgG17tmBIEs9PXAmW",
    'Taki & Mahi Mahi': "https://open.spotify.com/album/01JVa7wKYUhX7zDuytODsi",
    'Love Under Surveillance': "https://open.spotify.com/album/1hmxyJwi5iRKcT7ye92ZWP",
    'Condo in Congo': "https://open.spotify.com/album/06nyBoquD0TriIrwi6PaGt",
    'Bottle Life': "https://open.spotify.com/album/3b3n8BIPghdqS6x2cJXNVk",
    'Off The Liq': "https://open.spotify.com/album/6bajchaQaJRsKny8jRZGFm",
    'Put It On Me': "https://open.spotify.com/album/57rESkChXCsgjKgRHsN5fk",
    'El Hetoww': "https://open.spotify.com/album/65E7HKThQ1WeaaNc6l293W",
    'Checked Out': "https://open.spotify.com/album/0SpSIZ4pDF0hZvdpEAgqBI",
    'Sangria White': "https://open.spotify.com/album/6Sn2qbvCp6RjHGEvscdTDD",
    'Get Lit': "https://open.spotify.com/album/4j4KlYEObKcGjKA1i354X6",
    'Hating On Me': "https://open.spotify.com/album/6EjS8yIqvmreYnwOIJC5Ed",
    'Baloww Pendergrass': "https://open.spotify.com/album/1gbnzZXmF77KQlgXvhKx5N",
    'Mr. Fantastic': "https://open.spotify.com/album/7q5sDwh4AoKyigs5laDJqA",
    'Cordial': "https://open.spotify.com/album/0zUxqMJElKmxtRtSj9DDl5",
    'Right On Brother': "https://open.spotify.com/album/5J8sSp5OUkIDdEkHOE10hL",
    'Still Locked In': "https://open.spotify.com/album/7swbWiY3jLdeMoqxPlHv9r",
    'Test Drive': "https://open.spotify.com/album/0HXfPtf5MnsCfK07kUEEyP",
    'IDGAF': "https://open.spotify.com/album/6ZkByrCPKXX4VHfYzX7oN3",
    'Run Away': "https://open.spotify.com/album/7Iaq2XcqFfUcI0JNmxyWpJ",
    'Velvet FM II': "https://open.spotify.com/album/26F7ORswl2uR4gJk9Rn9JQ",
    'Natural Selection': "https://open.spotify.com/album/08wnYljHmksPv5EBiESbdB",
    'IN THE AIR': "https://open.spotify.com/album/3J24nZ5x7UqkdWguaz1W40",
    'Hard On A Hoe': "https://open.spotify.com/album/0fYYJL1zKzSpZdNBSVUkD2",
    'Velvet FM': "https://open.spotify.com/album/1Uwy0GWui8Ij8zFGLQ79Kb",
    'Roverlite': "https://open.spotify.com/album/70LZVsZewfPLBz3F6OmZW0",
    'In The Lonely Hour': "https://open.spotify.com/album/1j8V15oyT8JKikhVB0U8lN",
    'Sick Reprise': "https://open.spotify.com/album/0YFpWwIRmF4rUgMGlrG6RE",
    'Lemon Lime': "https://open.spotify.com/album/7tzhnBS6fSXX4Y6tYJl0ei",
    '1st to the 1st': "https://open.spotify.com/album/4Azrbz5rNkoz5YGimrFDih",
    'Gu Kris II': "https://open.spotify.com/album/0ELElyrPxs5agTMqerCIM0",
    'Stay For A Minute': "https://open.spotify.com/album/2mLtTNJ44y93qHtJYyUgn6",
    'Tips & Temptation': "https://open.spotify.com/album/2Hxmko5NHaBFz5MpRJx4MI",
    'Silk Press': "https://open.spotify.com/album/1zdjZsVO8flgiDfjYVOHjS",
    'Table For 1': "https://open.spotify.com/album/1mjJYKW4Dt69GKepcPjf7p",
    'Before The SZN': "https://open.spotify.com/album/0jVR9dKwKmx10AAp3HGwpq",
    'Soft Life': "https://open.spotify.com/album/00XKdYH0xLIPc2Z5jt7970",
    'Mixed Signals': "https://open.spotify.com/album/4aC07DhbnVplLDrFw0Mgm2",
    'Knock Twice': "https://open.spotify.com/album/5LC7SLBRsGBjzl70ipKjt3",
    'Too Good To Stop': "https://open.spotify.com/album/1hR1ngvdHBlLA4IgyPmTby",
    'Blue Lily Water': "https://open.spotify.com/album/6vUf3SWFl6QIbfQ1114HCf",
    'Rock The World': "https://open.spotify.com/album/4RpEQnAMHd39w1kEJONvic",
    'Pop This Top': "https://open.spotify.com/album/2N1C1axZFNaSJj5ROG8Gin",
    'Let The Beat Sang': "https://open.spotify.com/album/3toW0VVw3wtGF7cCyYCstQ",
    'Freedom': "https://open.spotify.com/album/5eGretGLiFbZ8Sfbl5XYzj",
    'Nothing Above Me': "https://open.spotify.com/album/3S5GLEQPv96YLoRfeaqnsq",
    'Roll Some': "https://open.spotify.com/album/4iJbMHeibz79BA3D5fgYqr",
    'Suppa Sunday': "https://open.spotify.com/album/1q0r9bgh7AmOVovP7pDyof",
    'Built for It': "https://open.spotify.com/album/5GNqHxOjr1f1XkcAfngSH7",
    'First Class': "https://open.spotify.com/album/44KJJekFmAK1HCdCMydcCN",
    'Lebron Wade': "https://open.spotify.com/album/3X2W8Wh9fZCzxWcoLyaaGU",
    'Punto Azul': "https://open.spotify.com/album/6w1Fhee29Gx4m4fMAgwI5c",
    'Flacodopolis Vol. 1': "https://open.spotify.com/album/3NdvpTO57heTqfyiXDKxye",
    'The Dying': "https://open.spotify.com/album/55jaWOHX1rpJ9cCg2itjqA",
    'Krystal Lake': "https://open.spotify.com/album/6BmQbq9FaScVpNeTdFvdpc",
    'What You Give': "https://open.spotify.com/album/2gaRKOyCxRVta446chn9jX",
    'You Say You Understand (YSYU)': "https://open.spotify.com/album/546G35VFfI53d7BmwCUqes",
    'MYSTERY BOX': "https://open.spotify.com/album/3S0hgRlvTB5CH1qzp0m8Tc",
    'One You Love': "https://open.spotify.com/album/3Ba9R6161XEr1rVkC33KXk",
    'Ups and Downs': "https://open.spotify.com/album/6ayZIw7XVEvIkMZw99T786",
    'INFINITESOUNDFOREVER, Vol. 3': "https://open.spotify.com/album/2O5xaOSGW7qnHlxpLYzWao",
    'Real Go Getta': "https://open.spotify.com/album/5EzLGo41AL3QGFr09qlDso",
    'GOAT CYPHER': "https://open.spotify.com/album/6FlGL5v9jOULioIj9PAn2Q",
    'Straight Brack Cypher': "https://open.spotify.com/album/6zl6YUZ3hji9Xeug2OM6zx",
}
SPOTIFY_ARTIST = {
    "biig-geech": "https://open.spotify.com/artist/6EUaX4xNfrAQDMEk1bNPyk",
    "baloww": "https://open.spotify.com/artist/6B9ecK99kgCHjGXuIZYv7j",
    "blackmon-don": "https://open.spotify.com/artist/7qlkrZ8TKxbawf1wYv7ukp",
    "suppa": "https://open.spotify.com/artist/1dOLjg958Ne70iriSPVOxk",
    "flaco-royale": "https://open.spotify.com/artist/0sNLVZXr5doul7FCHXmPjW",
    "timothy-branch": "https://open.spotify.com/artist/4iV2kncTpCD1SPEVt3oB87",
    "cj-ali": "https://open.spotify.com/artist/5zsOB1GedcZmLBzzAYGsce",
    "miik": "https://open.spotify.com/artist/04pVo8zJ2CCYVcxsldpj1b",
}
# Apple Music artist pages found so far. Blackmon Don and the other producers weren't found by search; add them when you have them.
APPLE_ARTIST = {
    "baloww": "https://music.apple.com/us/artist/baloww/1371214744",
    "biig-geech": "https://music.apple.com/us/artist/biig-geech/1508702002",
    "suppa": "https://music.apple.com/us/artist/suppa/1603677576",
}

# Home hero copy (Dec 27 round 8). New copy, needs Shekelton's okay. Title lines split on |.
HERO = {
    "title": "Made in|South Florida.|Played|everywhere.",
    "rot_lead": "We make",
    "lead": "Two Miami producers started 4700 in 2017. Eighty-six releases later, we make records, sell beats and merch, and back independent artists.",
}

# Photos that are black and white files (crops from the Dec 15 designs). On hover they take a holo tint until the color originals arrive.
BW_PHOTOS = {'artist-baloww', 'artist-biig-geech', 'baloww-outside', 'f-blackmon-don', 'f-cj-ali', 'f-flaco-royale', 'f-suppa', 'f-timothy-branch', 'geech-garden', 'group'}


# ---------- CMS ----------
# Content in content/*.json (edited from the Label OS dashboard) replaces the matching values above.
# See src/cms_content.py for the list. PHOTO_FILES maps photo names to files that aren't .jpg.
PHOTO_FILES = {}
from cms_content import apply as _cms_apply  # noqa: E402
FEATURED = {}
APPLE_ALBUM = {}

_cms_apply(globals())
