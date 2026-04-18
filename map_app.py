# map_app.py — Cultural Map Navigator Backend
# Ministry of Tourism India — Authentic Heritage Data
#
# Setup:
#   pip install flask flask-cors
#   python map_app.py
#   Open: http://127.0.0.1:5001
#
# Place cultural_map.html in templates/cultural_map.html

from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import math, json, datetime

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# ═══════════════════════════════════════════════════════════════
#  COMPLETE MONUMENT DATABASE
#  Source: Ministry of Tourism, India — Table 5.2.3 (2021)
#  All visitor numbers are authentic government data
# ═══════════════════════════════════════════════════════════════
MONUMENTS = [
    # ── AGRA CIRCLE ──────────────────────────────────────────
    {"id":"taj_mahal","name":"Taj Mahal","circle":"Agra","state":"Uttar Pradesh",
     "lat":27.1751,"lng":78.0421,"cat":"tomb","subcategory":"Mughal Mausoleum",
     "icon":"🕌","color":"#4da6ff","unesco":True,
     "dom19":4429710,"for19":645415,"dom21":1259892,"for21":9034,
     "growth_dom":-71.56,"growth_for":-98.60,
     "era":"1632–1653 CE","dynasty":"Mughal","built_by":"Shah Jahan",
     "best_time":"Oct–Mar","timings":"6:00am – 6:30pm","entry":"₹50/₹1100",
     "closed":"Friday","tags":["UNESCO","World Heritage","Mughal","Marble","Seven Wonders"],
     "desc":"The jewel of Muslim art in India — an ivory-white marble mausoleum built by Mughal emperor Shah Jahan as a monument to his beloved wife Mumtaz Mahal. Recognized as one of the New Seven Wonders of the World.",
     "highlights":["Main Mausoleum","Charbagh Gardens","Mosque & Jawab","Four Minarets","Pietra Dura Inlay"]},

    {"id":"agra_fort","name":"Agra Fort","circle":"Agra","state":"Uttar Pradesh",
     "lat":27.1795,"lng":78.0211,"cat":"fort","subcategory":"Mughal Fort",
     "icon":"🏰","color":"#f5a623","unesco":True,
     "dom19":1627154,"for19":386522,"dom21":371242,"for21":2810,
     "growth_dom":-77.18,"growth_for":-99.27,
     "era":"1565 CE","dynasty":"Mughal","built_by":"Akbar",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Mughal","Red Sandstone"],
     "desc":"A UNESCO World Heritage Site and the main residence of the Mughal emperors until 1638. Built by Akbar, it contains several breathtaking palaces, audience halls, and two mosques within its massive enclosure.",
     "highlights":["Jahangir Palace","Khas Mahal","Musamman Burj","Diwan-i-Khas","Pearl Mosque"]},

    {"id":"fatehpur_sikri","name":"Fatehpur Sikri","circle":"Agra","state":"Uttar Pradesh",
     "lat":27.0946,"lng":77.6608,"cat":"palace","subcategory":"Mughal City",
     "icon":"🏛️","color":"#ff7700","unesco":True,
     "dom19":454376,"for19":184751,"dom21":107835,"for21":574,
     "growth_dom":-76.27,"growth_for":-99.69,
     "era":"1571–1585 CE","dynasty":"Mughal","built_by":"Emperor Akbar",
     "best_time":"Oct–Mar","timings":"Sunrise–Sunset","entry":"₹40/₹610",
     "closed":"None","tags":["UNESCO","World Heritage","Mughal","Ghost City"],
     "desc":"Built by Mughal Emperor Akbar in 1571 as his capital, this ghost city of red sandstone served the empire for only 14 years before being abandoned. Its architecture masterfully blends Hindu, Islamic and Jain styles.",
     "highlights":["Buland Darwaza","Jama Masjid","Panch Mahal","Diwan-i-Khas","Birbal's House"]},

    {"id":"akbar_tomb","name":"Akbar Tomb Sikandra","circle":"Agra","state":"Uttar Pradesh",
     "lat":27.2482,"lng":77.9725,"cat":"tomb","subcategory":"Mughal Tomb",
     "icon":"🕌","color":"#4da6ff","unesco":False,
     "dom19":229270,"for19":19625,"dom21":99509,"for21":321,
     "growth_dom":-56.60,"growth_for":-98.36,
     "era":"1613 CE","dynasty":"Mughal","built_by":"Jahangir",
     "best_time":"Oct–Mar","timings":"Sunrise–Sunset","entry":"₹20/₹310",
     "closed":"None","tags":["Mughal","Emperor Akbar","Garden Tomb"],
     "desc":"The mausoleum of the great Mughal Emperor Akbar, started by himself and completed by his son Jahangir. Set in a large garden, it represents a unique blend of Hindu, Christian, Islamic, and Buddhist architectural elements.",
     "highlights":["Main Mausoleum","Charbagh Garden","Four Gateways","Deer Park"]},

    {"id":"itmad_tomb","name":"Itmad-ud-Daulah Tomb","circle":"Agra","state":"Uttar Pradesh",
     "lat":27.1940,"lng":78.0332,"cat":"tomb","subcategory":"Mughal Tomb",
     "icon":"🕌","color":"#4da6ff","unesco":False,
     "dom19":132800,"for19":82692,"dom21":41016,"for21":410,
     "growth_dom":-69.11,"growth_for":-99.50,
     "era":"1628 CE","dynasty":"Mughal","built_by":"Nur Jahan",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹30/₹310",
     "closed":"None","tags":["Baby Taj","Mughal","Marble Inlay","Nur Jahan"],
     "desc":"Often called the 'Baby Taj', this mausoleum was built by Empress Nur Jahan for her father Ghiyas Beg. It was the first Mughal structure built entirely in marble with exquisite pietra dura (stone inlay) work.",
     "highlights":["Marble Lattice Screens","Pietra Dura Inlay","Four Towers","Riverside Garden"]},

    # ── LUCKNOW / JHANSI CIRCLES ─────────────────────────────
    {"id":"residency_lucknow","name":"Residency Building","circle":"Lucknow","state":"Uttar Pradesh",
     "lat":26.8697,"lng":80.9284,"cat":"palace","subcategory":"Colonial",
     "icon":"🏛️","color":"#ff7700","unesco":False,
     "dom19":116348,"for19":3367,"dom21":57194,"for21":37,
     "growth_dom":-50.84,"growth_for":-98.90,
     "era":"1780 CE","dynasty":"Colonial British","built_by":"Nawab Asaf-ud-Daula",
     "best_time":"Oct–Mar","timings":"9:00am – 5:30pm","entry":"₹25/₹300",
     "closed":"Monday","tags":["1857 Mutiny","Colonial","Nawabi","Ruins"],
     "desc":"The Residency is a group of buildings that served as the residence of the British Resident General. It became famous during the Siege of Lucknow in 1857 during the First War of Indian Independence.",
     "highlights":["Main Residency Building","Baillie Guard Gate","Banqueting Hall","Cemetery"]},

    {"id":"rani_jhansi_fort","name":"Rani Jhansi Fort","circle":"Jhansi","state":"Uttar Pradesh",
     "lat":25.4534,"lng":78.5741,"cat":"fort","subcategory":"Maratha Fort",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":361294,"for19":705,"dom21":174622,"for21":107,
     "growth_dom":-51.67,"growth_for":-84.82,
     "era":"17th Century","dynasty":"Bundela Rajput","built_by":"Raja Bir Singh Deo",
     "best_time":"Oct–Mar","timings":"8:00am – 6:00pm","entry":"₹25/₹200",
     "closed":"None","tags":["Rani Lakshmibai","1857","Maratha","Hill Fort"],
     "desc":"The fort of Jhansi, forever associated with Rani Lakshmibai, the legendary queen who led troops against British forces in the 1857 uprising. The fort offers magnificent views of the city.",
     "highlights":["Shiva Temple","Panchdeva Temple","Kadak Bijli Cannon","City Museum"]},

    # ── SARNATH CIRCLE ───────────────────────────────────────
    {"id":"sarnath_excavations","name":"Excavated Remains at Sarnath","circle":"Sarnath","state":"Uttar Pradesh",
     "lat":25.3810,"lng":83.0240,"cat":"cave","subcategory":"Buddhist Site",
     "icon":"🪨","color":"#a855f7","unesco":False,
     "dom19":485309,"for19":100590,"dom21":170590,"for21":384,
     "growth_dom":-64.85,"growth_for":-99.62,
     "era":"3rd Century BCE","dynasty":"Mauryan","built_by":"Emperor Ashoka",
     "best_time":"Oct–Mar","timings":"Sunrise–Sunset","entry":"₹40/₹600",
     "closed":"None","tags":["Buddhist","Ashoka","Deer Park","First Sermon"],
     "desc":"Sarnath is the place where Gautama Buddha first taught the Dharma after his enlightenment. Emperor Ashoka built several structures here. The Dhamek Stupa (5th century CE) marks the exact spot of the Buddha's first sermon.",
     "highlights":["Dhamek Stupa","Chaukhandi Stupa","Ashoka Pillar","Sarnath Museum","Deer Park"]},

    # ── THRISSUR (KERALA) CIRCLE ─────────────────────────────
    {"id":"bekal_fort","name":"Bekal Fort","circle":"Thrissur","state":"Kerala",
     "lat":12.3903,"lng":75.0360,"cat":"fort","subcategory":"Coastal Fort",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":334846,"for19":728,"dom21":115333,"for21":242,
     "growth_dom":-65.56,"growth_for":-66.76,
     "era":"17th Century","dynasty":"Kolathiri Rajas","built_by":"Shivappa Nayaka",
     "best_time":"Oct–Mar","timings":"8:00am – 6:30pm","entry":"₹25/₹300",
     "closed":"None","tags":["Coastal","Arabian Sea","Kasargod","Largest Fort Kerala"],
     "desc":"The largest fort in Kerala, Bekal Fort juts dramatically into the Arabian Sea. Built in the 17th century, it offers spectacular views of the Arabian Sea and the adjoining beach. A keyhole-shaped observation tower is its most distinctive feature.",
     "highlights":["Observation Tower","Sea Walls","Bekal Beach","Hosdurg Palace"]},

    {"id":"mattancherry_palace","name":"Mattancherry Palace Museum","circle":"Thrissur","state":"Kerala",
     "lat":9.9577,"lng":76.2605,"cat":"palace","subcategory":"Dutch Palace",
     "icon":"🏛️","color":"#ff7700","unesco":False,
     "dom19":300465,"for19":79355,"dom21":23026,"for21":177,
     "growth_dom":-92.34,"growth_for":-99.78,
     "era":"1555 CE","dynasty":"Portuguese/Dutch","built_by":"Portuguese",
     "best_time":"Nov–Feb","timings":"10:00am – 5:00pm","entry":"Free",
     "closed":"Friday","tags":["Dutch Palace","Kochi","Kerala Murals","Portuguese"],
     "desc":"Known as the Dutch Palace, this was originally built by the Portuguese and later renovated by the Dutch. It contains some of the finest examples of Kerala mural paintings depicting scenes from the Ramayana and Mahabharata.",
     "highlights":["Kerala Murals","Coronation Hall","Ladies Bedchamber","Palanquin Hall"]},

    # ── CHENNAI CIRCLE ───────────────────────────────────────
    {"id":"mamallapuram","name":"Group of Monuments Mamallapuram","circle":"Chennai","state":"Tamil Nadu",
     "lat":12.6269,"lng":80.1927,"cat":"temple","subcategory":"Pallava Rock-cut",
     "icon":"🛕","color":"#00c97a","unesco":True,
     "dom19":1260358,"for19":53422,"dom21":808145,"for21":29145,
     "growth_dom":-35.88,"growth_for":-45.44,
     "era":"7th–8th Century CE","dynasty":"Pallava","built_by":"Narasimhavarman I",
     "best_time":"Oct–Feb","timings":"6:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Pallava","Shore Temple","Rock-cut"],
     "desc":"A UNESCO World Heritage Site on the Bay of Bengal coast. Built by Pallava kings in the 7th–8th centuries, it features the magnificent Shore Temple, the Five Rathas carved from single boulders, and the world's largest bas-relief — Arjuna's Penance.",
     "highlights":["Shore Temple","Five Rathas","Arjuna's Penance","Varaha Cave","Mahishasuramardini Cave"]},

    # ── TIRUCHIRAPPALLI CIRCLE ───────────────────────────────
    {"id":"rock_fort_dindigul","name":"Fort on Rock, Dindigul","circle":"Tiruchirappalli","state":"Tamil Nadu",
     "lat":10.3572,"lng":77.9803,"cat":"fort","subcategory":"Rock Fort",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":24657,"for19":94,"dom21":25603,"for21":99,
     "growth_dom":3.84,"growth_for":5.32,
     "era":"17th Century","dynasty":"Nayak","built_by":"Mysore Kings",
     "best_time":"Oct–Mar","timings":"9:00am – 5:00pm","entry":"₹10/₹100",
     "closed":"None","tags":["Rock Fort","Tamil Nadu","Nayak","Mysore"],
     "desc":"Perched atop a massive granite rock rising 93 metres, Dindigul Fort was built by the Nayak kings and later strengthened by Hyder Ali. It commands panoramic views of the surrounding plains and played a strategic role in Mysore's military campaigns.",
     "highlights":["Main Fort","Garrison","Panoramic Views","British Barracks"]},

    # ── BHOPAL CIRCLE ────────────────────────────────────────
    {"id":"sanchi","name":"Buddhist Monuments Sanchi","circle":"Bhopal","state":"Madhya Pradesh",
     "lat":23.4793,"lng":77.7385,"cat":"cave","subcategory":"Buddhist Stupa",
     "icon":"🪨","color":"#a855f7","unesco":True,
     "dom19":250706,"for19":3986,"dom21":58979,"for21":41,
     "growth_dom":-76.47,"growth_for":-98.97,
     "era":"3rd Century BCE","dynasty":"Mauryan","built_by":"Emperor Ashoka",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Buddhist","Ashoka","Great Stupa"],
     "desc":"A UNESCO World Heritage Site containing the Great Stupa — the oldest stone structure in India built by Emperor Ashoka in the 3rd century BCE. The four elaborately carved gateways (toranas) are masterpieces of early Indian art.",
     "highlights":["Great Stupa","Four Toranas","Stupa 2","Stupa 3","Archaeological Museum"]},

    {"id":"gwalior_fort","name":"Gwalior Fort","circle":"Bhopal","state":"Madhya Pradesh",
     "lat":26.2345,"lng":78.1672,"cat":"fort","subcategory":"Rock Fort",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":255734,"for19":7744,"dom21":101464,"for21":130,
     "growth_dom":-60.32,"growth_for":-98.32,
     "era":"8th Century CE","dynasty":"Tomara Rajput","built_by":"Raja Man Singh Tomar",
     "best_time":"Oct–Mar","timings":"6:00am – 5:30pm","entry":"₹75/₹250",
     "closed":"None","tags":["Man Singh Palace","Rock Fort","Rajput","Mediaeval"],
     "desc":"Described by Babur as 'the pearl amongst fortresses in India', Gwalior Fort stands 100 metres above the plain. The Man Singh Palace is a breathtaking example of Rajput architecture with its turquoise-tiled towers.",
     "highlights":["Man Singh Palace","Sas Bahu Temples","Gujari Mahal Museum","Teli ka Mandir","Jain Sculptures"]},

    {"id":"mandu_palace","name":"Royal Palace Mandu","circle":"Bhopal","state":"Madhya Pradesh",
     "lat":22.3561,"lng":75.3923,"cat":"palace","subcategory":"Afghan Sultanate",
     "icon":"🏛️","color":"#ff7700","unesco":False,
     "dom19":408302,"for19":2427,"dom21":181868,"for21":128,
     "growth_dom":-55.46,"growth_for":-94.73,
     "era":"15th Century","dynasty":"Malwa Sultanate","built_by":"Hoshang Shah",
     "best_time":"Jul–Mar","timings":"Sunrise–Sunset","entry":"₹40/₹600",
     "closed":"None","tags":["Afghan Architecture","Monsoon Destination","Rupmati","Love Story"],
     "desc":"Mandu, the city of joy, houses some of the finest examples of Afghan architecture in India. The story of prince Baz Bahadur and the singer Rupmati has made this a monument to eternal love. Perched on a plateau, it offers sweeping views of the Narmada valley.",
     "highlights":["Jahaz Mahal","Hindola Mahal","Rupmati Pavilion","Baz Bahadur Palace","Hoshang Shah's Tomb"]},

    # ── JABALPUR CIRCLE ──────────────────────────────────────
    {"id":"khajuraho","name":"Western Group of Temples Khajuraho","circle":"Jabalpur","state":"Madhya Pradesh",
     "lat":24.8318,"lng":79.9199,"cat":"temple","subcategory":"Chandela Temple",
     "icon":"🛕","color":"#00c97a","unesco":True,
     "dom19":244995,"for19":41741,"dom21":128515,"for21":275,
     "growth_dom":-47.54,"growth_for":-99.34,
     "era":"950–1050 CE","dynasty":"Chandela Rajput","built_by":"Chandela Kings",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Chandela","Nagara Style","Erotic Sculpture"],
     "desc":"Built between 950–1050 CE by the Chandela dynasty, these temples are famous for their Nagara-style shikharas and extraordinary sculptural program. The erotic sculptures represent only ~10% of the total artwork — the rest depicts celestial beings, daily life, and the divine.",
     "highlights":["Kandariya Mahadeva","Lakshmana Temple","Chitragupta Temple","Devi Jagadamba","Eastern Group"]},

    # ── DHARWAD CIRCLE ───────────────────────────────────────
    {"id":"pattadakal","name":"Group of Monuments Pattadakal","circle":"Dharwad","state":"Karnataka",
     "lat":15.9488,"lng":75.8177,"cat":"temple","subcategory":"Chalukyan Temple",
     "icon":"🛕","color":"#00c97a","unesco":True,
     "dom19":262144,"for19":4310,"dom21":123110,"for21":61,
     "growth_dom":-53.04,"growth_for":-98.58,
     "era":"7th–8th Century CE","dynasty":"Chalukya","built_by":"Chalukya Kings",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Chalukyan","North+South Fusion"],
     "desc":"A UNESCO World Heritage Site with 10 temples representing the final phase of early Chalukyan architecture. Built in the 7th–8th centuries CE, they represent the earliest and most harmonious blending of North and South Indian temple styles.",
     "highlights":["Virupaksha Temple","Sangameshwara Temple","Mallikarjuna Temple","Papanatha Temple"]},

    {"id":"gol_gumbaz","name":"Gol Gumbaz Vijayapura","circle":"Dharwad","state":"Karnataka",
     "lat":16.8285,"lng":75.7254,"cat":"tomb","subcategory":"Adil Shahi Tomb",
     "icon":"🕌","color":"#4da6ff","unesco":False,
     "dom19":813943,"for19":1683,"dom21":283256,"for21":75,
     "growth_dom":-65.20,"growth_for":-95.54,
     "era":"1656 CE","dynasty":"Adil Shahi","built_by":"Mohammed Adil Shah",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹30/₹300",
     "closed":"Friday","tags":["Second Largest Dome","Whispering Gallery","Bijapur","Adil Shahi"],
     "desc":"The mausoleum of Mohammed Adil Shah contains the second-largest pre-modern dome in the world (after St. Peter's Basilica in Rome). Its famous Whispering Gallery amplifies even the faintest sound to be heard across the entire dome — 37 metres in diameter.",
     "highlights":["Main Dome","Whispering Gallery","Four Octagonal Towers","Naqqar Khana","Garden"]},

    {"id":"badami_caves","name":"Jaina & Vaishnava Cave Badami","circle":"Dharwad","state":"Karnataka",
     "lat":15.9180,"lng":75.6791,"cat":"cave","subcategory":"Chalukyan Cave",
     "icon":"🪨","color":"#a855f7","unesco":False,
     "dom19":372051,"for19":6758,"dom21":172259,"for21":167,
     "growth_dom":-53.70,"growth_for":-97.53,
     "era":"6th Century CE","dynasty":"Chalukya","built_by":"Mangalesa",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["Rock-cut","Chalukyan","Cave Temple","Badami"],
     "desc":"Four magnificent rock-cut cave temples cut from the sandstone cliffs of Badami by the Chalukyas in the 6th century CE. They represent the earliest Chalukyan art, with Cave 3 dedicated to Vishnu being the most elaborate.",
     "highlights":["Cave 1 — Shiva","Cave 2 — Vishnu","Cave 3 — Vishnu/Vaishnava","Cave 4 — Jain","Agastya Lake"]},

    # ── HAMPI CIRCLE ─────────────────────────────────────────
    {"id":"hampi","name":"Group of Monuments Hampi","circle":"Hampi","state":"Karnataka",
     "lat":15.3350,"lng":76.4600,"cat":"temple","subcategory":"Vijayanagara Ruins",
     "icon":"🏛️","color":"#00c97a","unesco":True,
     "dom19":587238,"for19":27006,"dom21":273456,"for21":627,
     "growth_dom":-53.43,"growth_for":-97.68,
     "era":"14th–16th Century","dynasty":"Vijayanagara","built_by":"Vijayanagara Kings",
     "best_time":"Oct–Feb","timings":"6:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Vijayanagara","Boulder Landscape","Ruins"],
     "desc":"The former Vijayanagara Empire capital — at its peak the second-largest city in the world after Beijing. Among surreal boulder landscapes stand 1,600 surviving monuments. Portuguese and Persian travellers described it as surpassing Rome in wealth and beauty.",
     "highlights":["Virupaksha Temple","Vittala Temple","Stone Chariot","Elephant Stables","Lotus Mahal"]},

    # ── BANGALORE CIRCLE ─────────────────────────────────────
    {"id":"tipu_palace","name":"Palace of Tipu Sultan","circle":"Banglore","state":"Karnataka",
     "lat":12.9616,"lng":77.5734,"cat":"palace","subcategory":"Mysore Palace",
     "icon":"🏛️","color":"#ff7700","unesco":False,
     "dom19":256964,"for19":10719,"dom21":38706,"for21":270,
     "growth_dom":-84.94,"growth_for":-97.48,
     "era":"1791 CE","dynasty":"Mysore Sultanate","built_by":"Tipu Sultan",
     "best_time":"Oct–Mar","timings":"10:00am – 5:00pm","entry":"₹15/₹200",
     "closed":"Friday","tags":["Tipu Sultan","Mysore","Teak Wood","Tiger Throne"],
     "desc":"The summer palace of Tipu Sultan, built entirely of teak wood with arched corridors and ornate pillars. Tipu Sultan, the Tiger of Mysore, was one of India's first rulers to use rockets as weapons of war against the British.",
     "highlights":["Teak Pillars","Ornate Arches","Tiger Throne Room","Museum Exhibits"]},

    {"id":"dariya_daulath","name":"Dariya Daulath Bagh","circle":"Banglore","state":"Karnataka",
     "lat":12.4163,"lng":76.5862,"cat":"palace","subcategory":"Mysore Summer Palace",
     "icon":"🏛️","color":"#ff7700","unesco":False,
     "dom19":646560,"for19":14016,"dom21":89006,"for21":306,
     "growth_dom":-86.23,"growth_for":-97.82,
     "era":"1784 CE","dynasty":"Mysore Sultanate","built_by":"Hyder Ali / Tipu Sultan",
     "best_time":"Oct–Mar","timings":"10:00am – 5:00pm","entry":"₹15/₹200",
     "closed":"Friday","tags":["Hyder Ali","Tipu Sultan","Battle Murals","Srirangapatna"],
     "desc":"The summer palace of Hyder Ali and Tipu Sultan at Srirangapatna. Famous for its extraordinary murals depicting the Battle of Polilur (1780) covering entire walls in vivid detail — Tipu's finest military victory over the British.",
     "highlights":["Battle of Polilur Murals","Teak Pillars","Reception Hall","Tipu's Artifacts"]},

    {"id":"chitradurga_fort","name":"Fortress and Temple Chitradurga","circle":"Banglore","state":"Karnataka",
     "lat":14.2290,"lng":76.3984,"cat":"fort","subcategory":"Rock Fort",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":338340,"for19":1095,"dom21":144862,"for21":297,
     "growth_dom":-57.18,"growth_for":-72.88,
     "era":"10th–18th Century","dynasty":"Nayaka/Hyder Ali","built_by":"Nayaka Chiefs",
     "best_time":"Oct–Mar","timings":"8:00am – 6:00pm","entry":"₹25/₹200",
     "closed":"None","tags":["Rock Fort","Nayaka","Hyder Ali","Seven Walls"],
     "desc":"Known as the 'Stone Fortress', Chitradurga Fort is built over seven encircling walls constructed between the 10th and 18th centuries. Set dramatically amid gigantic granite boulders, it contains 19 gateways and dozens of temples within its walls.",
     "highlights":["Seven Walls","19 Gateways","Obavvana Kindi","Hidimbeshwara Temple","Reservoir"]},

    # ── RAIGANJ CIRCLE ───────────────────────────────────────
    {"id":"hazarduari","name":"Hazarduari Palace","circle":"Raiganj","state":"West Bengal",
     "lat":24.1782,"lng":88.2761,"cat":"palace","subcategory":"Nawabi Palace",
     "icon":"🏛️","color":"#ff7700","unesco":False,
     "dom19":674113,"for19":1723,"dom21":361546,"for21":649,
     "growth_dom":-46.37,"growth_for":-62.33,
     "era":"1837 CE","dynasty":"Nawabs of Murshidabad","built_by":"Duncan McLeod",
     "best_time":"Oct–Mar","timings":"10:00am – 5:00pm","entry":"₹10/₹100",
     "closed":"Friday","tags":["1000 Doors","Nawabi","Museum","Murshidabad"],
     "desc":"Built in 1837 for the Nawab of Murshidabad by British architect Duncan McLeod, this palace is famous for having 1,000 doors — 900 real and 100 false (built for ventilation and security). Now a major museum with Nawabi artifacts.",
     "highlights":["1000 Doors","Portrait Gallery","Armoury","Nawabi Artifacts","Throne Room"]},

    {"id":"cooch_bihar","name":"Cooch Behar Palace","circle":"Raiganj","state":"West Bengal",
     "lat":26.3218,"lng":89.4456,"cat":"palace","subcategory":"Indo-Saracenic Palace",
     "icon":"🏛️","color":"#ff7700","unesco":False,
     "dom19":465553,"for19":52,"dom21":126135,"for21":161,
     "growth_dom":-72.91,"growth_for":209.62,
     "era":"1887 CE","dynasty":"Koch Kingdom","built_by":"Maharaja Nripendra Narayan",
     "best_time":"Oct–Mar","timings":"10:00am – 5:00pm","entry":"₹10/₹50",
     "closed":"Monday","tags":["Indo-Saracenic","Koch Kingdom","Bengali Renaissance","Neo-Classical"],
     "desc":"Built in 1887 and inspired by Buckingham Palace and the Italian Renaissance, the Cooch Behar Palace (also called Victor Jubilee Palace) is one of the finest examples of Indo-Saracenic architecture in Northeast India.",
     "highlights":["Main Durbar Hall","Central Dome","Italianate Gardens","Royal Family Museum"]},

    # ── KOLKATA CIRCLE ───────────────────────────────────────
    {"id":"bishnupur_temples","name":"Bishnupur Temples","circle":"Kolkata","state":"West Bengal",
     "lat":23.0780,"lng":87.3151,"cat":"temple","subcategory":"Terracotta Temple",
     "icon":"🛕","color":"#00c97a","unesco":False,
     "dom19":154986,"for19":505,"dom21":117107,"for21":237,
     "growth_dom":-24.44,"growth_for":-53.07,
     "era":"17th–18th Century","dynasty":"Malla Kings","built_by":"Malla Kings",
     "best_time":"Oct–Mar","timings":"6:00am – 6:30pm","entry":"₹25/₹300",
     "closed":"None","tags":["Terracotta","Malla Kingdom","Bengal Art","Unique Architecture"],
     "desc":"Bishnupur is famous for its extraordinary temples built by the Malla kings using locally fired terracotta bricks — a technique born of necessity (no stone was available) that created one of India's most distinctive architectural traditions.",
     "highlights":["Rasmancha","Jor Bangla Temple","Shyam Rai Temple","Madan Mohan Temple","Bishnupur Museum"]},

    # ── VADODARA CIRCLE ──────────────────────────────────────
    {"id":"rani_ki_vav","name":"Rani Ki Vav Patan","circle":"Vadodara","state":"Gujarat",
     "lat":23.8587,"lng":72.1025,"cat":"steps","subcategory":"Stepwell",
     "icon":"🌊","color":"#14bdac","unesco":True,
     "dom19":337134,"for19":3816,"dom21":96900,"for21":143,
     "growth_dom":-71.26,"growth_for":-96.25,
     "era":"11th Century CE","dynasty":"Solanki","built_by":"Queen Udayamati",
     "best_time":"Oct–Mar","timings":"Sunrise–Sunset","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Stepwell","Queen Udayamati","500 Sculptures"],
     "desc":"A UNESCO World Heritage Site and one of India's most spectacular stepwells, built as a memorial to King Bhimdev I (1022–1063 CE) by his widowed queen. It has seven levels of stairs adorned with more than 500 principal sculptures of Vishnu, apsaras, and geometric patterns.",
     "highlights":["Seven Levels of Stairs","500+ Sculptures","Vishnu Panels","Apsara Sculptures","Geometric Patterns"]},

    {"id":"adalaj_stepwell","name":"Adalaj Step Well","circle":"Vadodara","state":"Gujarat",
     "lat":23.1680,"lng":72.5800,"cat":"steps","subcategory":"Stepwell",
     "icon":"🌊","color":"#14bdac","unesco":False,
     "dom19":388042,"for19":7907,"dom21":86840,"for21":204,
     "growth_dom":-77.62,"growth_for":-97.42,
     "era":"1499 CE","dynasty":"Solanki/Vanghalas","built_by":"Queen Rudabai",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"Free",
     "closed":"None","tags":["Indo-Islamic","Free Entry","Cool Interior","Water Architecture"],
     "desc":"Built in 1499 CE by Queen Rudabai for the public good, Adalaj Stepwell (Rudabai Vav) is an intricately carved five-storey stepwell. It remains remarkably cool in summer — an ancient air-conditioning system using water evaporation.",
     "highlights":["Five Storeys","Indo-Islamic Carvings","Natural Cooling","Lotus Motifs","Queen's Chamber"]},

    {"id":"modhera_sun_temple","name":"Sun Temple Modhera","circle":"Vadodara","state":"Gujarat",
     "lat":23.5841,"lng":72.1303,"cat":"temple","subcategory":"Solanki Temple",
     "icon":"🛕","color":"#00c97a","unesco":False,
     "dom19":208028,"for19":3732,"dom21":85407,"for21":103,
     "growth_dom":-58.94,"growth_for":-97.24,
     "era":"1026 CE","dynasty":"Solanki","built_by":"King Bhima I",
     "best_time":"Oct–Mar","timings":"7:00am – 6:00pm","entry":"₹25/₹300",
     "closed":"None","tags":["Sun God","Equinox Alignment","Solanki","Gujarat"],
     "desc":"Built in 1026 CE by Solanki king Bhima I, this temple dedicated to Surya (Sun God) is astronomically aligned so that at the vernal and autumnal equinoxes, the rising sun directly illuminates the image of the Sun God in the innermost shrine.",
     "highlights":["Sun Shrine","Equinox Alignment","Torana Gateway","Sabha Mandapa","Kund Stepwell"]},

    {"id":"champaner","name":"Champaner Monuments Pavagadh","circle":"Vadodara","state":"Gujarat",
     "lat":22.4878,"lng":73.5368,"cat":"palace","subcategory":"Gujarat Sultanate",
     "icon":"🏛️","color":"#ff7700","unesco":True,
     "dom19":59402,"for19":1948,"dom21":39014,"for21":81,
     "growth_dom":-34.32,"growth_for":-95.84,
     "era":"15th–16th Century","dynasty":"Gujarat Sultanate","built_by":"Mahmud Begada",
     "best_time":"Oct–Mar","timings":"8:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Gujarat Sultanate","Jami Masjid"],
     "desc":"A UNESCO World Heritage Site of archaeological, historic, and living cultural heritage. The fortified city built by Sultan Mahmud Begada contains an exceptional collection of largely unexcavated archaeological, historic, and living cultural heritage.",
     "highlights":["Jami Masjid","Pavagadh Hill","Kalika Mata Temple","Machi Haveli","City Walls"]},

    # ── BHUBANESWAR CIRCLE ───────────────────────────────────
    {"id":"konark_sun_temple","name":"Sun Temple Konark","circle":"Bhubaneswar","state":"Odisha",
     "lat":19.8876,"lng":86.0946,"cat":"temple","subcategory":"Kalinga Temple",
     "icon":"🛕","color":"#00c97a","unesco":True,
     "dom19":1997427,"for19":5294,"dom21":530886,"for21":142,
     "growth_dom":-73.42,"growth_for":-97.32,
     "era":"13th Century CE","dynasty":"Eastern Ganga","built_by":"King Narasimhadeva I",
     "best_time":"Oct–Mar","timings":"6:00am – 8:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Kalinga","Chariot Design","Black Pagoda"],
     "desc":"A 13th-century CE marvel of Kalinga architecture, designed as the cosmic chariot of the Sun God Surya. Its 24 exquisitely carved stone wheels and 7 horses represent the days of the week and hours of the day. Called the 'Black Pagoda' by European sailors.",
     "highlights":["Stone Chariot Wheels","Main Temple","Dance Hall","Nata Mandir","Museum"]},

    {"id":"udaigiri_khandagiri","name":"Udaigiri and Khandagiri Caves","circle":"Bhubaneswar","state":"Odisha",
     "lat":20.2530,"lng":85.7648,"cat":"cave","subcategory":"Jain Caves",
     "icon":"🪨","color":"#a855f7","unesco":False,
     "dom19":311115,"for19":2489,"dom21":73727,"for21":57,
     "growth_dom":-76.30,"growth_for":-97.71,
     "era":"1st Century BCE","dynasty":"Mahameghavahana","built_by":"King Kharavela",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹15/₹200",
     "closed":"None","tags":["Jain","Rock-cut","1st Century BCE","Hathigumpha Inscription"],
     "desc":"Twin hills containing a number of rock-cut caves mostly serving as residential blocks for Jain monks, patronised by King Kharavela in the 1st century BCE. The Hathigumpha (Elephant Cave) inscription of Kharavela is one of India's most important ancient historical documents.",
     "highlights":["Hathigumpha","Ranigumpha","Ganesha Gumpha","Tiger Cave","Ananta Gumpha"]},

    # ── AURANGABAD CIRCLE ────────────────────────────────────
    {"id":"ajanta_caves","name":"Ajanta Caves","circle":"Aurangabad","state":"Maharashtra",
     "lat":20.5522,"lng":75.7033,"cat":"cave","subcategory":"Buddhist Cave",
     "icon":"🪨","color":"#a855f7","unesco":True,
     "dom19":273344,"for19":15899,"dom21":47554,"for21":82,
     "growth_dom":-82.60,"growth_for":-99.48,
     "era":"2nd BCE – 6th CE","dynasty":"Multiple Dynasties","built_by":"Buddhist Monks",
     "best_time":"Nov–Mar","timings":"9:00am – 5:30pm","entry":"₹40/₹600",
     "closed":"Monday","tags":["UNESCO","World Heritage","Buddhist","Fresco","Rock-cut"],
     "desc":"30 rock-cut Buddhist cave monuments containing paintings and sculptures described as masterpieces of Buddhist religious art. The site was abandoned and rediscovered in 1819 — 1,300 years of jungle isolation preserved its extraordinary frescoes perfectly.",
     "highlights":["Cave 1 Bodhisattva Padmapani","Cave 2 Paintings","Cave 16 Dying Princess","Cave 17 Jataka Tales","Cave 26 Parinirvana Buddha"]},

    {"id":"ellora_caves","name":"Ellora Caves","circle":"Aurangabad","state":"Maharashtra",
     "lat":20.0268,"lng":75.1797,"cat":"cave","subcategory":"Multi-religious Cave",
     "icon":"🪨","color":"#a855f7","unesco":True,
     "dom19":1259261,"for19":21426,"dom21":163313,"for21":159,
     "growth_dom":-87.03,"growth_for":-99.26,
     "era":"600–1000 CE","dynasty":"Rashtrakuta/Chalukya","built_by":"Multiple Dynasties",
     "best_time":"Nov–Mar","timings":"6:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"Tuesday","tags":["UNESCO","World Heritage","Multi-faith","Kailash Temple","Rock-cut"],
     "desc":"34 monasteries and temples of Buddhist, Hindu, and Jain faiths excavated over four centuries. The Kailash Temple (Cave 16) — dedicated to Shiva and carved from a single rock — is the world's largest monolithic rock excavation, carved top-down.",
     "highlights":["Kailash Temple (Cave 16)","Buddhist Caves 1–12","Hindu Caves 13–29","Jain Caves 30–34","Rameshvara Cave"]},

    {"id":"bibi_maqbara","name":"Bibi ka Maqbara","circle":"Aurangabad","state":"Maharashtra",
     "lat":19.9038,"lng":75.3192,"cat":"tomb","subcategory":"Mughal Tomb",
     "icon":"🕌","color":"#4da6ff","unesco":False,
     "dom19":1111778,"for19":9530,"dom21":203791,"for21":100,
     "growth_dom":-81.67,"growth_for":-98.95,
     "era":"1660 CE","dynasty":"Mughal","built_by":"Azam Shah",
     "best_time":"Oct–Mar","timings":"Sunrise–Sunset","entry":"₹25/₹300",
     "closed":"None","tags":["Mini Taj","Deccan","Mughal","Aurangzeb"],
     "desc":"Known as the 'Mini Taj' or 'Taj of the Deccan', this mausoleum was built by Prince Azam Shah for his mother Dilras Banu Begum (Rabia-ud-Daurani). Its resemblance to the Taj Mahal earned it the nickname 'Mini Taj', though the marble was used only for the plinth and finial.",
     "highlights":["Main Tomb","Charbagh Garden","Four Minarets","Ornamental Fountain","Inner Chamber"]},

    # ── MUMBAI CIRCLE ────────────────────────────────────────
    {"id":"elephanta_caves","name":"Elephanta Caves","circle":"Mumbai","state":"Maharashtra",
     "lat":18.9633,"lng":72.9315,"cat":"cave","subcategory":"Hindu Cave",
     "icon":"🪨","color":"#a855f7","unesco":True,
     "dom19":686862,"for19":37891,"dom21":82136,"for21":281,
     "growth_dom":-88.04,"growth_for":-99.26,
     "era":"5th–7th Century CE","dynasty":"Kalachuri/Chalukya","built_by":"Unknown",
     "best_time":"Nov–Apr","timings":"9:00am – 5:30pm","entry":"₹40/₹600",
     "closed":"Monday","tags":["UNESCO","World Heritage","Shiva","Island","Trimurti"],
     "desc":"Located on Elephanta Island in Mumbai Harbour, these cave temples are dedicated primarily to Shiva. The main cave contains the awe-inspiring 6-metre Trimurti sculpture representing the three aspects of Shiva: Creator, Preserver, and Destroyer.",
     "highlights":["Trimurti","Shiva-Parvati Marriage","Nataraja","Andhakasuravadha","Main Mandapa"]},

    {"id":"shaniwar_wada","name":"Shaniwarwada","circle":"Mumbai","state":"Maharashtra",
     "lat":18.5195,"lng":73.8553,"cat":"fort","subcategory":"Peshwa Fortified Palace",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":1128072,"for19":8505,"dom21":160547,"for21":87,
     "growth_dom":-85.77,"growth_for":-98.98,
     "era":"1732 CE","dynasty":"Maratha Peshwa","built_by":"Peshwa Baji Rao I",
     "best_time":"Oct–Mar","timings":"8:00am – 6:30pm","entry":"₹5/₹125",
     "closed":"None","tags":["Maratha Peshwa","Pune","Fortified Palace","Light and Sound"],
     "desc":"The seat of the Peshwa rulers of the Maratha Empire from 1730 to 1818. The original seven-storey palace was destroyed by fire in 1828. The surviving fortification walls and gates give an idea of its former grandeur. Famous for its nightly light and sound show.",
     "highlights":["Main Gateway (Delhi Darwaza)","Hasti Darwaza","Nagarkhana Darwaza","Fountain Garden","Light & Sound Show"]},

    # ── DELHI CIRCLE ─────────────────────────────────────────
    {"id":"red_fort","name":"Red Fort","circle":"Delhi","state":"Delhi",
     "lat":28.6562,"lng":77.2410,"cat":"fort","subcategory":"Mughal Fort",
     "icon":"🏰","color":"#f5a623","unesco":True,
     "dom19":2200044,"for19":91364,"dom21":187380,"for21":1438,
     "growth_dom":-91.48,"growth_for":-98.43,
     "era":"1639–1648 CE","dynasty":"Mughal","built_by":"Shah Jahan",
     "best_time":"Oct–Mar","timings":"9:30am – 4:30pm","entry":"₹35/₹500",
     "closed":"Monday","tags":["UNESCO","World Heritage","Mughal","Red Sandstone","Independence Day"],
     "desc":"The Red Fort served as the main residence of Mughal Emperors for nearly 200 years. Built by Shah Jahan, its massive red sandstone walls enclose palaces, audience halls, and exquisite marble structures. India's Prime Minister addresses the nation from here every Independence Day.",
     "highlights":["Lahori Gate","Diwan-i-Aam","Diwan-i-Khas","Rang Mahal","Moti Masjid"]},

    {"id":"qutub_minar","name":"Qutub Minar","circle":"Delhi","state":"Delhi",
     "lat":28.5244,"lng":77.1855,"cat":"tomb","subcategory":"Islamic Minaret",
     "icon":"🕌","color":"#4da6ff","unesco":True,
     "dom19":2048146,"for19":255318,"dom21":476063,"for21":2849,
     "growth_dom":-76.76,"growth_for":-98.88,
     "era":"1193 CE","dynasty":"Mamluk","built_by":"Qutb ud-Din Aibak",
     "best_time":"Oct–Mar","timings":"7:00am – 5:00pm","entry":"₹35/₹550",
     "closed":"None","tags":["UNESCO","World Heritage","Tallest Brick Minaret","Mamluk","Iron Pillar"],
     "desc":"The world's tallest brick minaret at 73 metres, Qutub Minar was begun by Qutb ud-Din Aibak in 1193 and completed by his successor Iltutmish. The complex contains India's first mosque and the mysterious Iron Pillar that has resisted corrosion for 1,600 years.",
     "highlights":["Qutub Minar","Quwwat-ul-Islam Mosque","Iron Pillar","Iltutmish Tomb","Alai Minar"]},

    {"id":"humayun_tomb","name":"Humayun's Tomb","circle":"Delhi","state":"Delhi",
     "lat":28.5933,"lng":77.2507,"cat":"tomb","subcategory":"Mughal Tomb",
     "icon":"🕌","color":"#4da6ff","unesco":True,
     "dom19":658318,"for19":202288,"dom21":243836,"for21":2381,
     "growth_dom":-62.96,"growth_for":-98.82,
     "era":"1570 CE","dynasty":"Mughal","built_by":"Haji Begum",
     "best_time":"Oct–Mar","timings":"Sunrise–Sunset","entry":"₹35/₹550",
     "closed":"None","tags":["UNESCO","World Heritage","First Garden Tomb","Mughal","Taj Inspiration"],
     "desc":"The first garden-tomb in the Indian subcontinent, Humayun's Tomb served as the inspiration for the Taj Mahal. Built by his widow, it introduced the concept of a high double-shell dome and the charbagh (four-part garden) layout to Mughal architecture.",
     "highlights":["Main Dome","Charbagh Garden","Barber's Tomb","Arab Sarai","Isa Khan Tomb"]},

    {"id":"purana_qila","name":"Purana Qila","circle":"Delhi","state":"Delhi",
     "lat":28.6103,"lng":77.2424,"cat":"fort","subcategory":"Sur Empire Fort",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":662300,"for19":5493,"dom21":200846,"for21":936,
     "growth_dom":-69.67,"growth_for":-82.96,
     "era":"16th Century","dynasty":"Sur Empire/Mughal","built_by":"Sher Shah Suri",
     "best_time":"Oct–Mar","timings":"7:00am – 5:00pm","entry":"₹20/₹300",
     "closed":"None","tags":["Sher Shah Suri","Humayun","Old Delhi","Indraprastha"],
     "desc":"One of the oldest forts in Delhi, believed to stand on the ancient site of Indraprastha — the legendary Pandava capital of the Mahabharata. Built by Sher Shah Suri who briefly wrested control of Delhi from the Mughals.",
     "highlights":["Sher Mandal Library","Qila-i-Kuhna Mosque","Humayun's Library","Sher Gate","Museum"]},

    {"id":"jantar_mantar_delhi","name":"Jantar Mantar Delhi","circle":"Delhi","state":"Delhi",
     "lat":28.6269,"lng":77.2167,"cat":"palace","subcategory":"Astronomical Observatory",
     "icon":"🔭","color":"#ff7700","unesco":True,
     "dom19":203197,"for19":6516,"dom21":76108,"for21":230,
     "growth_dom":-62.54,"growth_for":-96.47,
     "era":"1724 CE","dynasty":"Rajput","built_by":"Maharaja Jai Singh II",
     "best_time":"Oct–Mar","timings":"Sunrise–Sunset","entry":"₹15/₹200",
     "closed":"None","tags":["UNESCO","World Heritage","Observatory","Jai Singh II","Astronomy"],
     "desc":"Built by Maharaja Jai Singh II in 1724, Jantar Mantar is an astronomical observation site with 13 architectural astronomy instruments. These instruments could measure time, predict eclipses, track stars' locations, and determine celestial altitudes.",
     "highlights":["Samrat Yantra (Giant Sundial)","Jai Prakash Yantra","Ram Yantra","Misra Yantra","Kapala Yantra"]},

    # ── HYDERABAD CIRCLE ─────────────────────────────────────
    {"id":"charminar","name":"Charminar","circle":"Hyderabad","state":"Telangana",
     "lat":17.3616,"lng":78.4747,"cat":"tomb","subcategory":"Qutb Shahi Monument",
     "icon":"🕌","color":"#4da6ff","unesco":False,
     "dom19":1151933,"for19":7803,"dom21":297548,"for21":182,
     "growth_dom":-74.17,"growth_for":-97.67,
     "era":"1591 CE","dynasty":"Qutb Shahi","built_by":"Muhammad Quli Qutb Shah",
     "best_time":"Oct–Mar","timings":"9:30am – 5:30pm","entry":"₹25/₹300",
     "closed":"Friday","tags":["Icon of Hyderabad","Qutb Shahi","Four Minarets","Laad Bazaar"],
     "desc":"The symbol of Hyderabad, built in 1591 to mark the end of a deadly plague epidemic. The 'Four Minarets' monument stands at the intersection of the original four roads of the city. Its upper storeys house a mosque and offer panoramic views of the old city and the Laad Bazaar.",
     "highlights":["Four Minarets","Upper Mosque","City Views","Laad Bazaar","Chowmahalla Palace Nearby"]},

    {"id":"golconda_fort","name":"Golconda Fort","circle":"Hyderabad","state":"Telangana",
     "lat":17.3833,"lng":78.4011,"cat":"fort","subcategory":"Qutb Shahi Fort",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":1630419,"for19":20572,"dom21":527096,"for21":912,
     "growth_dom":-67.67,"growth_for":-95.57,
     "era":"16th Century","dynasty":"Qutb Shahi","built_by":"Qutb Shahi Kings",
     "best_time":"Oct–Mar","timings":"8:00am – 5:30pm","entry":"₹30/₹500",
     "closed":"None","tags":["Diamond Fort","Acoustic System","Qutb Shahi","Koh-i-Noor"],
     "desc":"Once the most powerful fortress of medieval Deccan and a major centre of the diamond trade (the Koh-i-Noor originated here). Famous for its incredible acoustic system — a handclap at the entrance can be heard atop the 120-metre fort 1 km away.",
     "highlights":["Acoustic Clapping System","Bala Hisar Palace","Fateh Darwaza","Taramati Mosque","Seven Gates"]},

    # ── GOA ──────────────────────────────────────────────────
    {"id":"fort_aguada","name":"Fort Aguada","circle":"Goa","state":"Goa",
     "lat":15.5021,"lng":73.7731,"cat":"fort","subcategory":"Portuguese Fort",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":837898,"for19":8104,"dom21":379726,"for21":340,
     "growth_dom":-54.68,"growth_for":-95.80,
     "era":"1612 CE","dynasty":"Portuguese","built_by":"Portuguese Empire",
     "best_time":"Nov–Mar","timings":"9:30am – 6:00pm","entry":"Free",
     "closed":"None","tags":["Portuguese","Coastal Fort","Lighthouse","Arabian Sea"],
     "desc":"Built by the Portuguese in 1612 to guard against the Dutch and Marathas, Fort Aguada has an impressive moat, ramparts, bastions, and the oldest surviving lighthouse on the Indian subcontinent. The name means 'water fort' due to its freshwater springs.",
     "highlights":["Lighthouse (1612)","Ramparts","Sinquerim Beach Views","Barrel-vaulted Cistern","Northern Bastion"]},

    # ── JODHPUR CIRCLE ───────────────────────────────────────
    {"id":"chittorgarh_fort","name":"Chittorgarh Fort","circle":"Jodhpur","state":"Rajasthan",
     "lat":24.8789,"lng":74.6452,"cat":"fort","subcategory":"Rajput Fort",
     "icon":"🏰","color":"#f5a623","unesco":True,
     "dom19":565133,"for19":15188,"dom21":223328,"for21":206,
     "growth_dom":-60.48,"growth_for":-98.64,
     "era":"7th Century CE","dynasty":"Mewar Rajput","built_by":"Bappa Rawal",
     "best_time":"Oct–Mar","timings":"7:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Largest Fort India","Mewar","Jauhar"],
     "desc":"The largest fort in India and a UNESCO World Heritage Site, Chittorgarh has withstood three legendary sieges by Mughal emperors. Three acts of Jauhar (mass self-immolation by Rajput women to avoid capture) took place here. A monument to Rajput valor.",
     "highlights":["Vijay Stambha (Victory Tower)","Kirti Stambha","Rani Padmini Palace","Meera Temple","Kalika Mata Temple"]},

    {"id":"kumbhalgarh_fort","name":"Kumbhalgarh Fort","circle":"Jodhpur","state":"Rajasthan",
     "lat":25.1458,"lng":73.5870,"cat":"fort","subcategory":"Rajput Fort",
     "icon":"🏰","color":"#f5a623","unesco":True,
     "dom19":495276,"for19":11208,"dom21":203050,"for21":208,
     "growth_dom":-59.00,"growth_for":-98.14,
     "era":"15th Century","dynasty":"Mewar Rajput","built_by":"Rana Kumbha",
     "best_time":"Oct–Mar","timings":"9:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Second Longest Wall","Mewar","Maharana Pratap"],
     "desc":"A UNESCO World Heritage Site with walls extending 36 km — making it the world's second-longest continuous wall after the Great Wall of China. Built by Maharana Kumbha in the 15th century, it served as a refuge for the Mewar royal family during invasions.",
     "highlights":["36km Wall","Badal Mahal","Vedi Temple","Neelkanth Mahadeva Temple","360° Views"]},

    # ── JAIPUR CIRCLE ────────────────────────────────────────
    {"id":"bhangarh_fort","name":"Ancient Site Bhangarh","circle":"Jaipur","state":"Rajasthan",
     "lat":27.0953,"lng":76.2875,"cat":"fort","subcategory":"Abandoned City",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":190833,"for19":1893,"dom21":53946,"for21":85,
     "growth_dom":-71.73,"growth_for":-95.51,
     "era":"17th Century","dynasty":"Kachwaha Rajput","built_by":"Bhagwant Das",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹25/₹100",
     "closed":"None","tags":["Most Haunted","Abandoned","Rajput","Alwar"],
     "desc":"Founded in 1631, Bhangarh Fort is famous as India's most haunted location. The ASI (Archaeological Survey of India) has posted boards prohibiting entry after sunset. Once a thriving city, it was abandoned following a mysterious disaster. Its ruins are remarkably intact.",
     "highlights":["Main Fort","Temples","Market Street","Gopinath Temple","Mangla Devi Temple"]},

    {"id":"abhaneri_baori","name":"Baori at Abhaneri","circle":"Jaipur","state":"Rajasthan",
     "lat":27.0044,"lng":76.6033,"cat":"steps","subcategory":"Stepwell",
     "icon":"🌊","color":"#14bdac","unesco":False,
     "dom19":66821,"for19":85732,"dom21":44284,"for21":115,
     "growth_dom":-33.73,"growth_for":-99.87,
     "era":"9th Century CE","dynasty":"Nikumbha Rajput","built_by":"Raja Chanda",
     "best_time":"Oct–Mar","timings":"8:00am – 6:00pm","entry":"Free",
     "closed":"None","tags":["Chand Baori","3500 Steps","13 Storeys","Geometric Design"],
     "desc":"Chand Baori at Abhaneri is one of the largest and most beautiful stepwells in India. Built by Raja Chanda in the 9th century, it descends 20 metres with 3,500 narrow steps arranged in perfect symmetry over 13 storeys. It appeared in The Dark Knight Rises.",
     "highlights":["3500 Steps","13 Storeys","Symmetrical Design","Royal Gallery","Harshat Mata Temple"]},

    # ── GUWAHATI CIRCLE ──────────────────────────────────────
    {"id":"ahom_palace","name":"Ahom Raja's Palace","circle":"Guwahati","state":"Assam",
     "lat":26.5845,"lng":94.1752,"cat":"palace","subcategory":"Ahom Kingdom",
     "icon":"🏛️","color":"#ff7700","unesco":False,
     "dom19":44700,"for19":175,"dom21":25443,"for21":69,
     "growth_dom":-43.08,"growth_for":-60.57,
     "era":"13th–19th Century","dynasty":"Ahom Kingdom","built_by":"Ahom Kings",
     "best_time":"Nov–Mar","timings":"9:00am – 5:00pm","entry":"₹15/₹100",
     "closed":"None","tags":["Ahom Kingdom","600 Years","Northeast India","Never Conquered"],
     "desc":"Remnants of the royal palace complex of the Ahom Kingdom that ruled Assam for 600 years — longer than any other dynasty in South Asia. Remarkably, the Ahoms repelled 17 Mughal invasions and were never conquered.",
     "highlights":["Kareng Ghar","Rang Ghar","Talatal Ghar","Ahom Museum","Sibasagar Lake"]},

    # ── PATNA CIRCLE ─────────────────────────────────────────
    {"id":"nalanda","name":"Excavated Remains at Nalanda","circle":"Patna","state":"Bihar",
     "lat":25.1354,"lng":85.4438,"cat":"cave","subcategory":"Buddhist University",
     "icon":"🪨","color":"#a855f7","unesco":True,
     "dom19":437506,"for19":26903,"dom21":105748,"for21":105816,
     "growth_dom":-75.83,"growth_for":293.32,
     "era":"5th–12th Century CE","dynasty":"Gupta/Pala","built_by":"Gupta Kings",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹40/₹600",
     "closed":"None","tags":["UNESCO","World Heritage","Ancient University","Buddhist","Xuanzang"],
     "desc":"Nalanda was the greatest centre of learning in the ancient world — a residential university that accommodated 10,000 students and 2,000 teachers at its peak. Scholars came from China, Tibet, Korea, and Southeast Asia. It was destroyed by the Turkish invader Bakhtiyar Khilji in 1193.",
     "highlights":["Stupa Site 3","Monastery 1","Nalanda Museum","Xuanzang Memorial","Sariputta Stupa"]},

    {"id":"sher_shah_tomb","name":"Sher Shah's Tomb","circle":"Patna","state":"Bihar",
     "lat":25.0367,"lng":84.0166,"cat":"tomb","subcategory":"Sur Empire Tomb",
     "icon":"🕌","color":"#4da6ff","unesco":False,
     "dom19":208177,"for19":153,"dom21":95051,"for21":95133,
     "growth_dom":-54.34,"growth_for":62078.43,
     "era":"1545 CE","dynasty":"Sur Empire","built_by":"Islam Shah Suri",
     "best_time":"Oct–Mar","timings":"6:00am – 6:00pm","entry":"₹25/₹300",
     "closed":"None","tags":["Sher Shah Suri","Grand Trunk Road","Sasaram","Sur Empire"],
     "desc":"The mausoleum of Sher Shah Suri — the ruler who temporarily ousted the Mughal emperor Humayun and built the Grand Trunk Road connecting Chittagong to Kabul. Standing on an island in a lake, this massive structure is considered the finest example of Pathan architecture in India.",
     "highlights":["Main Dome","Island Setting","Octagonal Structure","Reflecting Pool","Veranda"]},

    # ── CHANDIGARH CIRCLE ────────────────────────────────────
    {"id":"sheikh_chilli_tomb","name":"Sheikh Chilli's Tomb","circle":"Chandigarh","state":"Haryana",
     "lat":29.9747,"lng":76.8111,"cat":"tomb","subcategory":"Mughal Tomb",
     "icon":"🕌","color":"#4da6ff","unesco":False,
     "dom19":39763,"for19":46,"dom21":30292,"for21":75,
     "growth_dom":-23.82,"growth_for":63.04,
     "era":"17th Century","dynasty":"Mughal","built_by":"Dara Shikoh",
     "best_time":"Oct–Mar","timings":"9:00am – 5:00pm","entry":"₹15/₹200",
     "closed":"Friday","tags":["Mughal","Dara Shikoh","Sufi Saint","Thanesar"],
     "desc":"The tomb of Abd-ur-Rahim, a Sufi saint and the spiritual mentor of Dara Shikoh (Shah Jahan's son). Built in white marble in the 17th century, it is an important example of Mughal architecture outside the major imperial centres.",
     "highlights":["Marble Tomb","Persian Garden","Dara Shikoh Connection","Archaeological Museum"]},

    # ── AMARAVATI CIRCLE ─────────────────────────────────────
    {"id":"undavalli_caves","name":"Undavalli Caves","circle":"Amaravati","state":"Andhra Pradesh",
     "lat":16.5063,"lng":80.6184,"cat":"cave","subcategory":"Rock-cut Cave",
     "icon":"🪨","color":"#a855f7","unesco":False,
     "dom19":109307,"for19":494,"dom21":52924,"for21":89,
     "growth_dom":-51.58,"growth_for":-81.98,
     "era":"4th–5th Century CE","dynasty":"Vishnukundina","built_by":"Vishnukundina Kings",
     "best_time":"Oct–Mar","timings":"9:00am – 5:30pm","entry":"₹15/₹200",
     "closed":"None","tags":["Rock-cut","Vishnu","Krishna River","Gupta Architecture"],
     "desc":"Rock-cut cave temples on the banks of the Krishna River near Vijayawada. The main cave is a four-storey structure with the largest reclining Vishnu (Anantasayana) in India carved from a single granite block — measuring 8 metres in length.",
     "highlights":["Reclining Vishnu","Four-storey Cave","Krishna River Views","Jain Caves","Cave Temples"]},

    # ── SHIMLA CIRCLE ────────────────────────────────────────
    {"id":"kangra_fort","name":"Ruined Fort Kangra","circle":"Shimla","state":"Himachal Pradesh",
     "lat":32.0937,"lng":76.2680,"cat":"fort","subcategory":"Hill Fort",
     "icon":"🏰","color":"#f5a623","unesco":False,
     "dom19":91306,"for19":1758,"dom21":100454,"for21":252,
     "growth_dom":10.02,"growth_for":-85.67,
     "era":"4th Century BCE","dynasty":"Katoch Rajput","built_by":"Katoch Kings",
     "best_time":"Mar–Jun","timings":"9:00am – 6:00pm","entry":"₹25/₹200",
     "closed":"Tuesday","tags":["Oldest Fort India","Himalayan","Katoch Dynasty","Earthquake Survivor"],
     "desc":"One of the oldest forts in India and the largest in the Himalayas, Kangra Fort sits dramatically at the confluence of the Banganga and Manjhi rivers. Dating to around the 4th century BCE, it was said to have been mentioned by Alexander the Great's historians.",
     "highlights":["Main Gate","Maharaja Sansar Chand Museum","Ambika Devi Temple","Lakshmi Narayan Temple","Ramachandra Temple"]},

    # ── JAIPUR ADDITIONAL ───────────────────────────────────
    {"id":"deeg_bhawan","name":"Deeg Bhawan","circle":"Jaipur","state":"Rajasthan",
     "lat":27.4703,"lng":77.3363,"cat":"palace","subcategory":"Jat Palace",
     "icon":"🏛️","color":"#ff7700","unesco":False,
     "dom19":28510,"for19":1067,"dom21":12772,"for21":30,
     "growth_dom":-55.20,"growth_for":-97.19,
     "era":"18th Century","dynasty":"Jat Rulers of Bharatpur","built_by":"Suraj Mal",
     "best_time":"Oct–Mar","timings":"8:00am – 5:30pm","entry":"₹25/₹200",
     "closed":"None","tags":["Jat Architecture","Water Palace","Monsoon Palace","Bharatpur"],
     "desc":"The summer palace of the Jat rulers of Bharatpur, built by Suraj Mal in the 18th century. Famous for its extraordinary monsoon chambers that simulate rainfall using thousands of jets of water, and its superb collection of marble jharokhas.",
     "highlights":["Gopal Bhawan","Nand Bhawan","Sawan-Bhadon Pavilions","Monsoon Architecture","Lotus Fountain"]},
]

# ═══════════════════════════════════════════════════════════════
#  HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════
def haversine(lat1, lng1, lat2, lng2):
    """Calculate distance in km between two coordinates."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def fmt_num(n):
    if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
    if n >= 1_000: return f"{n/1_000:.1f}K"
    return str(n)

# ═══════════════════════════════════════════════════════════════
#  ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route('/')
def index():
    return render_template('cultural_map.html')

# ── All monuments ──────────────────────────────────────────────
@app.route('/api/monuments')
def get_monuments():
    cat    = request.args.get('cat', '')
    circle = request.args.get('circle', '')
    unesco = request.args.get('unesco', '')
    search = request.args.get('q', '').lower()
    state  = request.args.get('state', '')

    result = MONUMENTS[:]

    if cat:     result = [m for m in result if m['cat'] == cat]
    if circle:  result = [m for m in result if m['circle'] == circle]
    if state:   result = [m for m in result if m['state'].lower() == state.lower()]
    if unesco == '1': result = [m for m in result if m.get('unesco')]
    if search:
        result = [m for m in result if
            search in m['name'].lower() or
            search in m['state'].lower() or
            search in m['circle'].lower() or
            any(search in t.lower() for t in m.get('tags', []))]

    return jsonify({'count': len(result), 'monuments': result})

# ── Single monument ────────────────────────────────────────────
@app.route('/api/monuments/<mid>')
def get_monument(mid):
    m = next((x for x in MONUMENTS if x['id'] == mid), None)
    if not m: return jsonify({'error': 'Not found'}), 404
    return jsonify(m)

# ── Nearby monuments ──────────────────────────────────────────
@app.route('/api/monuments/<mid>/nearby')
def get_nearby(mid):
    m = next((x for x in MONUMENTS if x['id'] == mid), None)
    if not m: return jsonify({'error': 'Not found'}), 404
    limit = int(request.args.get('limit', 5))
    others = [x for x in MONUMENTS if x['id'] != mid]
    with_dist = [{'monument': x, 'distance_km': round(haversine(m['lat'], m['lng'], x['lat'], x['lng']), 1)} for x in others]
    with_dist.sort(key=lambda x: x['distance_km'])
    return jsonify({'nearby': with_dist[:limit]})

# ── Route between two monuments ───────────────────────────────
@app.route('/api/route')
def get_route():
    from_id = request.args.get('from')
    to_id   = request.args.get('to')
    m1 = next((x for x in MONUMENTS if x['id'] == from_id), None)
    m2 = next((x for x in MONUMENTS if x['id'] == to_id), None)
    if not m1 or not m2: return jsonify({'error': 'Monument not found'}), 404
    dist = haversine(m1['lat'], m1['lng'], m2['lat'], m2['lng'])
    hours = dist / 60
    return jsonify({
        'from': {'id': m1['id'], 'name': m1['name'], 'lat': m1['lat'], 'lng': m1['lng']},
        'to':   {'id': m2['id'], 'name': m2['name'], 'lat': m2['lat'], 'lng': m2['lng']},
        'distance_km': round(dist, 1),
        'drive_hours':  round(hours, 1),
        'drive_display': f"{int(hours)}h {int((hours % 1) * 60)}m",
        'polyline': [[m1['lat'], m1['lng']], [m2['lat'], m2['lng']]]
    })

# ── Stats overview ────────────────────────────────────────────
@app.route('/api/stats')
def get_stats():
    total_dom = sum(m['dom19'] for m in MONUMENTS)
    total_for = sum(m['for19'] for m in MONUMENTS)
    circles   = list(set(m['circle'] for m in MONUMENTS))
    states    = list(set(m['state']  for m in MONUMENTS))
    cats = {}
    for m in MONUMENTS:
        cats[m['cat']] = cats.get(m['cat'], 0) + 1
    top5 = sorted(MONUMENTS, key=lambda x: x['dom19'], reverse=True)[:5]
    return jsonify({
        'total_monuments': len(MONUMENTS),
        'total_domestic_2019': total_dom,
        'total_foreign_2019':  total_for,
        'total_domestic_fmt': fmt_num(total_dom),
        'total_foreign_fmt':  fmt_num(total_for),
        'circles': len(circles),
        'states':  len(states),
        'unesco_count': sum(1 for m in MONUMENTS if m.get('unesco')),
        'category_breakdown': cats,
        'top5_by_domestic': [{'id': m['id'], 'name': m['name'], 'visitors': m['dom19']} for m in top5],
        'data_year': '2019-20 & 2020-21',
        'source': 'Ministry of Tourism, Government of India'
    })

# ── Circles list ──────────────────────────────────────────────
@app.route('/api/circles')
def get_circles():
    circle_data = {}
    for m in MONUMENTS:
        c = m['circle']
        if c not in circle_data:
            circle_data[c] = {'name': c, 'state': m['state'], 'count': 0, 'total_dom': 0, 'total_for': 0}
        circle_data[c]['count'] += 1
        circle_data[c]['total_dom'] += m['dom19']
        circle_data[c]['total_for'] += m['for19']
    return jsonify({'circles': sorted(circle_data.values(), key=lambda x: x['total_dom'], reverse=True)})

# ── Top monuments ─────────────────────────────────────────────
@app.route('/api/top')
def get_top():
    limit  = int(request.args.get('limit', 10))
    sortby = request.args.get('sort', 'domestic')
    key    = 'dom19' if sortby == 'domestic' else 'for19'
    top = sorted(MONUMENTS, key=lambda x: x[key], reverse=True)[:limit]
    return jsonify({'monuments': top, 'sort': sortby})

# ── Categories ────────────────────────────────────────────────
@app.route('/api/categories')
def get_categories():
    cats = {}
    for m in MONUMENTS:
        c = m['cat']
        if c not in cats:
            cats[c] = {'name': c, 'count': 0, 'color': m['color'], 'icon': m['icon']}
        cats[c]['count'] += 1
    return jsonify({'categories': list(cats.values())})

# ── Search ────────────────────────────────────────────────────
@app.route('/api/search')
def search():
    q = request.args.get('q', '').lower()
    if len(q) < 2: return jsonify({'results': []})
    results = [m for m in MONUMENTS if
        q in m['name'].lower() or q in m['state'].lower() or
        q in m['circle'].lower() or any(q in t.lower() for t in m.get('tags', []))]
    return jsonify({'results': results[:12], 'count': len(results)})

# ── Health check ──────────────────────────────────────────────
@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'monuments': len(MONUMENTS),
                    'timestamp': datetime.datetime.utcnow().isoformat()})

# ═══════════════════════════════════════════════════════════════
if __name__ == '__main__':
    import pathlib
    pathlib.Path('templates').mkdir(exist_ok=True)
    pathlib.Path('static').mkdir(exist_ok=True)
    print("\n🗺️  Cultural Map Navigator")
    print(f"   {len(MONUMENTS)} monuments loaded from Ministry of Tourism data")
    print("   Running at → http://127.0.0.1:5001\n")
    app.run(debug=True, host='127.0.0.1', port=5001)
