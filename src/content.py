# Site content for 4700 Enterprises, from the approved copy doc
# "4700 Enterprises site copy and 10-year story" (rev 176, approved Dec 25, 2026).
# Spotify is the source for every year and count (Shekelton, Dec 18).
# Anything marked TODO is a placeholder that still needs a real file or link.

EMAIL = "publishingfor4700@gmail.com"
HANDLE = "@4700enterprises"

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
        "buttons": [("Listen", ""), ("Watch Cordial", ""), ("Follow @369baloww_ale", "https://www.instagram.com/369baloww_ale/")],
    },
    {
        "slug": "biig-geech", "name": "Biig Geech", "meta": "Recording artist · South Florida · With 4700 since 2023",
        "bio": [
            "Biig Geech is an artist from South Florida with a powerful presence and a style that is all his own. He has been making music for more than 10 years, and he has been with 4700 since 2023. That experience shows in every record he puts out.",
            "From 2024 to 2026 he released 2 albums and 9 singles, including Geechie\u2019s Laboratory with Suppa in 2025 and Lang in 2026. His latest release, the album Earth Tones, came out this October.",
        ],
        "stats": [("2", "albums"), ("9", "singles"), ("2024 to 2026", "")],
        "buttons": [("Listen to Earth Tones", ""), ("Follow @geechietaughtme_", "https://www.instagram.com/geechietaughtme_/")],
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
# Spotify and Apple Music links: TODO, one per release.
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

PRESS_SHORT = "4700 Enterprises is an independent media company from South Florida, founded in 2017 by Shekelton \u201cBlackmon Don\u201d Jean and Tavares \u201cSuppa\u201d Kidd. Home to artists Baloww and Biig Geech and a team of six producers, 4700 also runs a beat store, creative services and AI tools for independent artists."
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
COVERS = {
    "Baloww Pendergrass": "cover-baloww-pendergrass",
    "Geechie\u2019s Laboratory": "cover-geechies-laboratory",
    "Right On Brother": "cover-right-on-brother",
    "Babe": "cover-babe",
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
    "beats_t": "Your next single starts here",
    "services_t": "Your record deserves a team",
    "timeline_t": "Ten years, no shortcuts",
    "merch_lead": "The 4700 Enterprises hoodie, crew shirt and long sleeve. Printed when you order, shipped to your door.",
}

# a short hook under each page title
HOOKS = {
    "roster": "Two voices. Six producers. One family.",
    "releases": "Every album and single since 2017, in one place.",
    "beats": "Lease today. Record tonight.",
    "merch": "Wear the label.",
    "services": "From the first session to release day.",
    "about": "Ten years independent, and just getting started.",
    "contact": "Pick a reason, and we’ll get back to you.",
    "press": "Everything you need, nothing you don’t.",
}

QUICK = [("releases", "Listen"), ("beats", "Beats"), ("merch", "Merch"), ("contact", "Contact")]


# Policies page. Refund and return terms approved by Shekelton Dec 27, 2026 ("These work"),
# from the Stripe website review draft. [FILL IN] items are his to give.
POLICY_FILL = {"phone": "[Support phone to add]", "address": "[Public address to add]", "ship_days": "[Printful production days to add]", "cards": "Visa, Mastercard, American Express and Discover"}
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
