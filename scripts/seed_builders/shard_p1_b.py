"""Verified OPSC ASO Paper I Seed Shard B (27 topics).

Covers:
- Current National & International Events (5 topics)
- Odisha History, Culture, Economy & Schemes (6 topics)
- Indian Economy (4 topics)
- Defence & Armed Forces (3 topics)
- Science & Inventions (5 topics)
- Environment, Ecology, Biodiversity & Climate Change (4 topics)
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

SOURCE_NOTE = "OPSC ASO Exam-Pattern Practice Question (Verified Answer Key)"

TOPIC_TO_SUBJECT: dict[str, str] = {
    "p1-ca-national": "Current National & International Events",
    "p1-ca-intl": "Current National & International Events",
    "p1-ca-odisha": "Current National & International Events",
    "p1-ca-sports": "Current National & International Events",
    "p1-ca-schemes": "Current National & International Events",
    "p1-odisha-ancient": "Odisha History, Culture, Economy & Schemes",
    "p1-odisha-culture": "Odisha History, Culture, Economy & Schemes",
    "p1-odisha-lit": "Odisha History, Culture, Economy & Schemes",
    "p1-odisha-tribes": "Odisha History, Culture, Economy & Schemes",
    "p1-odisha-econ": "Odisha History, Culture, Economy & Schemes",
    "p1-odisha-schemes": "Odisha History, Culture, Economy & Schemes",
    "p1-econ-basics": "Indian Economy",
    "p1-econ-banking": "Indian Economy",
    "p1-econ-fiscal": "Indian Economy",
    "p1-econ-planning": "Indian Economy",
    "p1-def-ranks": "Defence & Armed Forces",
    "p1-def-tech": "Defence & Armed Forces",
    "p1-def-paramil": "Defence & Armed Forces",
    "p1-sci-physics": "Science & Inventions",
    "p1-sci-chem": "Science & Inventions",
    "p1-sci-bio": "Science & Inventions",
    "p1-sci-space": "Science & Inventions",
    "p1-sci-inv": "Science & Inventions",
    "p1-env-eco": "Environment, Ecology, Biodiversity & Climate Change",
    "p1-env-bio": "Environment, Ecology, Biodiversity & Climate Change",
    "p1-env-climate": "Environment, Ecology, Biodiversity & Climate Change",
    "p1-env-disaster": "Environment, Ecology, Biodiversity & Climate Change",
}

CARDS: list[dict] = [
    # =========================================================================
    # 1. p1-ca-national (10 Current Affairs cards)
    # =========================================================================
    {
        "topic_id": "p1-ca-national",
        "card_type": "mcq",
        "front": "Who assumed charge as the 26th Governor of the Reserve Bank of India (RBI) on 11 December 2024?",
        "back": "Sanjay Malhotra",
        "options": [
            "Tuhin Kanta Pandey",
            "Sanjay Malhotra",
            "Ajay Seth",
            "Michael Debabrata Patra",
        ],
        "correct_option_index": 1,
        "explanation": "Sanjay Malhotra (1990-batch Rajasthan cadre IAS officer and former Revenue Secretary) succeeded Shaktikanta Das as the 26th RBI Governor on 11 December 2024.",
        "is_current_affairs": True,
        "event_month": "2024-12",
        "tags": ["national-ca", "appointments", "rbi"],
    },
    {
        "topic_id": "p1-ca-national",
        "card_type": "mcq",
        "front": "Who took office as the 26th Chief Election Commissioner (CEC) of India on 19 February 2025?",
        "back": "Gyanesh Kumar",
        "options": [
            "Sukhbir Singh Sandhu",
            "Vivek Joshi",
            "Gyanesh Kumar",
            "Arun Goel",
        ],
        "correct_option_index": 2,
        "explanation": "Gyanesh Kumar succeeded Rajiv Kumar as the 26th Chief Election Commissioner of India on 19 February 2025, becoming the first CEC appointed under the 2023 CEC and Other Election Commissioners Act.",
        "is_current_affairs": True,
        "event_month": "2025-02",
        "tags": ["national-ca", "appointments", "eci"],
    },
    {
        "topic_id": "p1-ca-national",
        "card_type": "mcq",
        "front": "Who was sworn in as the 53rd Chief Justice of India (CJI) on 24 November 2025?",
        "back": "Justice Surya Kant",
        "options": [
            "Justice Sanjiv Khanna",
            "Justice B.R. Gavai",
            "Justice Vikram Nath",
            "Justice Surya Kant",
        ],
        "correct_option_index": 3,
        "explanation": "Justice Surya Kant was sworn in on 24 November 2025 as the 53rd Chief Justice of India, succeeding Justice B.R. Gavai (52nd CJI).",
        "is_current_affairs": True,
        "event_month": "2025-11",
        "tags": ["national-ca", "appointments", "judiciary"],
    },
    {
        "topic_id": "p1-ca-national",
        "card_type": "cloze",
        "front": "In October 2024, the Union Cabinet granted Classical Language status to five more languages — Marathi, Pali, Prakrit, Assamese, and Bengali — bringing India's total number of Classical Languages to {{c1::11::Total count}}.",
        "back": "11",
        "explanation": "The six earlier Classical Languages were Tamil (2004), Sanskrit (2005), Telugu (2008), Kannada (2008), Malayalam (2013), and Odia (2014). Adding five in October 2024 raised the total to 11.",
        "mnemonic_note": "Oct 2024 additions — M-P-P-A-B: Marathi, Pali, Prakrit, Assamese, Bengali.",
        "is_current_affairs": True,
        "event_month": "2024-10",
        "tags": ["national-ca", "culture", "languages"],
    },
    {
        "topic_id": "p1-ca-national",
        "card_type": "basic",
        "front": "Name the five recipients conferred the Bharat Ratna (India's highest civilian award) in 2024.",
        "back": "Karpoori Thakur, L.K. Advani, P.V. Narasimha Rao, Chaudhary Charan Singh, and Dr. M.S. Swaminathan.",
        "explanation": "Four of the five 2024 honours were awarded posthumously (all except L.K. Advani), recognising contributions to social justice, parliamentary leadership, economic liberalisation, farmers' welfare, and the Green Revolution.",
        "is_current_affairs": True,
        "event_month": "2024-03",
        "tags": ["national-ca", "awards", "bharat-ratna"],
    },
    {
        "topic_id": "p1-ca-national",
        "card_type": "cloze",
        "front": "India's three new criminal laws took effect on {{c1::1 July 2024::Date}}: Bharatiya Nyaya Sanhita (BNS) replaced the IPC, {{c2::Bharatiya Nagarik Suraksha Sanhita (BNSS)::Replaces CrPC}} replaced the CrPC, and Bharatiya Sakshya Adhiniyam (BSA) replaced the Indian Evidence Act.",
        "back": "1 July 2024; Bharatiya Nagarik Suraksha Sanhita (BNSS)",
        "explanation": "Enacted in December 2023 and enforced from 1 July 2024, the three laws modernised criminal justice with electronic evidence provisions, Zero FIR, and defined timelines for investigation and trials.",
        "is_current_affairs": True,
        "event_month": "2024-07",
        "tags": ["national-ca", "polity", "legislation"],
    },
    {
        "topic_id": "p1-ca-national",
        "card_type": "mcq",
        "front": "Who is the Chairman of the 16th Finance Commission of India, constituted for the five-year award period 2026–2031?",
        "back": "Dr. Arvind Panagariya",
        "options": [
            "Dr. Arvind Panagariya",
            "N.K. Singh",
            "Dr. Y.V. Reddy",
            "Bibek Debroy",
        ],
        "correct_option_index": 0,
        "explanation": "Former NITI Aayog Vice-Chairman Dr. Arvind Panagariya heads the 16th Finance Commission (under Article 280), tasked with recommending Centre-State tax devolution for 2026–27 to 2030–31.",
        "is_current_affairs": True,
        "event_month": "2024-01",
        "tags": ["national-ca", "economy", "finance-commission"],
    },
    {
        "topic_id": "p1-ca-national",
        "card_type": "mcq",
        "front": "The Waqf (Amendment) Act, 2025, which received Presidential assent on 5 April 2025, renamed the 1995 Waqf Act under which acronym?",
        "back": "UMEEED Act",
        "options": [
            "UMANG Act",
            "UMEEED Act",
            "UDAAN Act",
            "UNNATI Act",
        ],
        "correct_option_index": 1,
        "explanation": "Following Presidential assent on 5 April 2025, the Act was renamed the Unified Waqf Management, Empowerment, Efficiency and Development (UMEEED) Act, 1995, revising Waqf governance and registration.",
        "is_current_affairs": True,
        "event_month": "2025-04",
        "tags": ["national-ca", "legislation", "parliament"],
    },
    {
        "topic_id": "p1-ca-national",
        "card_type": "basic",
        "front": "Which Indian sites were inscribed as India's 43rd (2024) and 44th (2025) UNESCO World Heritage Sites?",
        "back": "43rd (July 2024): Moidams — the Mound-Burial System of the Ahom Dynasty (Charaideo, Assam). 44th (July 2025): Maratha Military Landscapes of India (12 historic forts including Raigad, Shivneri, Sindhudurg, and Gingee).",
        "explanation": "Inscribed at the 46th (New Delhi, 2024) and 47th (2025) World Heritage Committee sessions respectively, both entries strengthened India's cultural heritage portfolio under UNESCO.",
        "is_current_affairs": True,
        "event_month": "2025-07",
        "tags": ["national-ca", "unesco", "heritage"],
    },
    {
        "topic_id": "p1-ca-national",
        "card_type": "cloze",
        "front": "In January 2025, propulsion scientist Dr. {{c1::V. Narayanan::Scientist}} succeeded Dr. S. Somanath as Chairman of ISRO and Secretary of the Department of Space.",
        "back": "V. Narayanan",
        "explanation": "Dr. V. Narayanan, formerly Director of the Liquid Propulsion Systems Centre (LPSC) who led India's cryogenic engine development, assumed charge as ISRO Chairman in mid-January 2025.",
        "is_current_affairs": True,
        "event_month": "2025-01",
        "tags": ["national-ca", "appointments", "isro"],
    },
    # =========================================================================
    # 2. p1-ca-intl (8 Current Affairs cards)
    # =========================================================================
    {
        "topic_id": "p1-ca-intl",
        "card_type": "mcq",
        "front": "Which city hosted the 29th UN Climate Change Conference (COP29) in November 2024, where nations adopted the New Collective Quantified Goal (NCQG) of $300 billion annually by 2035?",
        "back": "Baku, Azerbaijan",
        "options": [
            "Dubai, UAE",
            "Sharm El-Sheikh, Egypt",
            "Baku, Azerbaijan",
            "Belém, Brazil",
        ],
        "correct_option_index": 2,
        "explanation": "COP29 in Baku (November 2024) adopted the NCQG committing developed countries to lead mobilising at least $300 billion per year by 2035 for developing nations, alongside a broader $1.3 trillion roadmap.",
        "is_current_affairs": True,
        "event_month": "2024-11",
        "tags": ["intl-ca", "climate", "cop29"],
    },
    {
        "topic_id": "p1-ca-intl",
        "card_type": "mcq",
        "front": "Which Amazonian city in Brazil hosted the UN Climate Change Conference COP30 in November 2025?",
        "back": "Belém",
        "options": [
            "Rio de Janeiro",
            "Brasília",
            "São Paulo",
            "Belém",
        ],
        "correct_option_index": 3,
        "explanation": "COP30 was hosted in Belém, Brazil in November 2025, marking the 10th anniversary of the Paris Agreement and focusing on updated NDCs 3.0 and the Baku to Belém climate finance roadmap.",
        "is_current_affairs": True,
        "event_month": "2025-11",
        "tags": ["intl-ca", "climate", "cop30"],
    },
    {
        "topic_id": "p1-ca-intl",
        "card_type": "cloze",
        "front": "Following the 2024 accession of Egypt, Ethiopia, Iran, and the UAE, {{c1::Indonesia::Country}} officially joined BRICS as a full member in January 2025.",
        "back": "Indonesia",
        "explanation": "Southeast Asia's largest economy, Indonesia became a full BRICS member in January 2025 under Brazil's presidency, expanding the grouping's voice across the Global South.",
        "is_current_affairs": True,
        "event_month": "2025-01",
        "tags": ["intl-ca", "brics", "organisations"],
    },
    {
        "topic_id": "p1-ca-intl",
        "card_type": "basic",
        "front": "Where was the 19th G20 Leaders' Summit held in November 2024, and what was its official theme?",
        "back": "Rio de Janeiro, Brazil (18–19 November 2024); theme: 'Building a Just World and a Sustainable Planet'.",
        "explanation": "Brazil's G20 presidency launched the Global Alliance Against Hunger and Poverty and continued the Global South Troika formed by India (2023), Brazil (2024), and South Africa (2025).",
        "is_current_affairs": True,
        "event_month": "2024-11",
        "tags": ["intl-ca", "g20", "summits"],
    },
    {
        "topic_id": "p1-ca-intl",
        "card_type": "mcq",
        "front": "Which country hosted the 2025 G20 Leaders' Summit in Johannesburg (November 2025) under the theme 'Solidarity, Equality, Sustainability'?",
        "back": "South Africa",
        "options": [
            "South Africa",
            "Brazil",
            "Saudi Arabia",
            "United States",
        ],
        "correct_option_index": 0,
        "explanation": "South Africa hosted the G20 Leaders' Summit in Johannesburg on 22–23 November 2025 — the first G20 Summit ever held on the African continent, prioritising debt sustainability and inclusive growth.",
        "is_current_affairs": True,
        "event_month": "2025-11",
        "tags": ["intl-ca", "g20", "summits"],
    },
    {
        "topic_id": "p1-ca-intl",
        "card_type": "mcq",
        "front": "Which organisation was awarded the 2024 Nobel Peace Prize for its grassroots witness campaign against nuclear weapons?",
        "back": "Nihon Hidankyo",
        "options": [
            "International Campaign to Abolish Nuclear Weapons (ICAN)",
            "Nihon Hidankyo",
            "Reporters Without Borders",
            "World Food Programme",
        ],
        "correct_option_index": 1,
        "explanation": "Nihon Hidankyo, the Japan Confederation of A- and H-Bomb Sufferers Organizations (Hibakusha), received the 2024 Nobel Peace Prize for demonstrating through survivor testimony that nuclear weapons must never be used again.",
        "is_current_affairs": True,
        "event_month": "2024-10",
        "tags": ["intl-ca", "nobel-prize", "awards"],
    },
    {
        "topic_id": "p1-ca-intl",
        "card_type": "mcq",
        "front": "Who was awarded the 2025 Nobel Peace Prize for advocating democratic rights and a peaceful transition in Venezuela?",
        "back": "María Corina Machado",
        "options": [
            "Narges Mohammadi",
            "Maria Ressa",
            "María Corina Machado",
            "Ales Bialiatski",
        ],
        "correct_option_index": 2,
        "explanation": "Venezuelan opposition leader María Corina Machado won the 2025 Nobel Peace Prize in October 2025 for her tireless struggle for democratic rights and peaceful transition in Venezuela.",
        "is_current_affairs": True,
        "event_month": "2025-10",
        "tags": ["intl-ca", "nobel-prize", "awards"],
    },
    {
        "topic_id": "p1-ca-intl",
        "card_type": "basic",
        "front": "Who won the Nobel Prize in Literature in 2024 and in 2025 respectively?",
        "back": "2024: Han Kang (South Korea, author of 'The Vegetarian'); 2025: László Krasznahorkai (Hungary, author of 'Satantango').",
        "explanation": "Han Kang became the first South Korean author to win the Literature Nobel (October 2024), followed by acclaimed Hungarian novelist László Krasznahorkai in October 2025.",
        "is_current_affairs": True,
        "event_month": "2025-10",
        "tags": ["intl-ca", "nobel-prize", "literature"],
    },
    # =========================================================================
    # 3. p1-ca-odisha (10 Current Affairs cards)
    # =========================================================================
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "mcq",
        "front": "Who was sworn in as the 28th Governor of Odisha on 18 October 2026, succeeding Hari Babu Kambhampati?",
        "back": "Braj Mohan Ram",
        "options": [
            "Raghubar Das",
            "Hari Babu Kambhampati",
            "Braj Mohan Ram",
            "Ganeshi Lal",
        ],
        "correct_option_index": 2,
        "explanation": "Braj Mohan Ram took oath as the 28th Governor of Odisha on 18 October 2026, succeeding Hari Babu Kambhampati at Raj Bhavan, Bhubaneswar.",
        "is_current_affairs": True,
        "event_month": "2026-10",
        "tags": ["odisha-ca", "appointments", "governor"],
    },
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "mcq",
        "front": "Who was elected as the Speaker of the 17th Odisha Legislative Assembly on 20 June 2024?",
        "back": "Surama Padhy",
        "options": [
            "Pramila Mallik",
            "Pravati Parida",
            "Usha Devi",
            "Surama Padhy",
        ],
        "correct_option_index": 3,
        "explanation": "BJP MLA from Ranpur, Surama Padhy was elected unopposed as the Speaker of the 17th Odisha Legislative Assembly on 20 June 2024.",
        "is_current_affairs": True,
        "event_month": "2024-06",
        "tags": ["odisha-ca", "polity", "assembly"],
    },
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "cloze",
        "front": "In the Odisha Council of Ministers sworn in on 12 June 2024 under Chief Minister Mohan Charan Majhi, {{c1::Kanak Vardhan Singh Deo::Deputy CM 1}} and {{c2::Pravati Parida::Deputy CM 2}} assumed office as Deputy Chief Ministers.",
        "back": "Kanak Vardhan Singh Deo; Pravati Parida",
        "explanation": "Kanak Vardhan Singh Deo (Patnagarh) and Pravati Parida (Nimapada — Odisha's first woman Deputy Chief Minister) were sworn in alongside 15th CM Mohan Charan Majhi.",
        "is_current_affairs": True,
        "event_month": "2024-06",
        "tags": ["odisha-ca", "polity", "cabinet"],
    },
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "mcq",
        "front": "Which city hosted the 18th Pravasi Bharatiya Divas (PBD) Convention from 8–10 January 2025 on the theme 'Diaspora's Contribution to a Viksit Bharat'?",
        "back": "Bhubaneswar",
        "options": [
            "Bhubaneswar",
            "Indore",
            "Varanasi",
            "Gandhinagar",
        ],
        "correct_option_index": 0,
        "explanation": "The Ministry of External Affairs and the Government of Odisha jointly hosted the 18th Pravasi Bharatiya Divas Convention at Janata Maidan, Bhubaneswar from 8–10 January 2025.",
        "is_current_affairs": True,
        "event_month": "2025-01",
        "tags": ["odisha-ca", "summits", "pbd"],
    },
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "basic",
        "front": "Who was the Chief Guest at the 18th Pravasi Bharatiya Divas Convention hosted in Bhubaneswar in January 2025?",
        "back": "H.E. Christine Carla Kangaloo, President of the Republic of Trinidad and Tobago (addressed the convention virtually).",
        "explanation": "President Christine Carla Kangaloo, of Indian diaspora heritage, served as Chief Guest of the 18th PBD Convention in Bhubaneswar; Pravasi Bharatiya Samman Awards were conferred by President Droupadi Murmu.",
        "is_current_affairs": True,
        "event_month": "2025-01",
        "tags": ["odisha-ca", "pbd", "international"],
    },
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "mcq",
        "front": "On 24 April 2025, which tiger reserve core area in Odisha was officially notified as India's 107th National Park and Odisha's second National Park?",
        "back": "Similipal National Park",
        "options": [
            "Satkosia Gorge",
            "Similipal National Park",
            "Debrigarh Wildlife Sanctuary",
            "Sunabeda Wildlife Sanctuary",
        ],
        "correct_option_index": 1,
        "explanation": "Odisha formally notified 845.70 sq km of Similipal Tiger Reserve (Mayurbhanj) as a National Park on 24 April 2025 — India's 107th and Odisha's largest National Park, famed for wild pseudo-melanistic (black) tigers.",
        "is_current_affairs": True,
        "event_month": "2025-04",
        "tags": ["odisha-ca", "environment", "similipal"],
    },
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "cloze",
        "front": "Odisha's flagship global investment summit, 'Utkarsh Odisha – Make in Odisha Conclave 2025', was hosted in {{c1::Bhubaneswar::City}} on {{c2::28–29 January 2025::Dates}}.",
        "back": "Bhubaneswar; 28–29 January 2025",
        "explanation": "Inaugurated by Prime Minister Narendra Modi at Janata Maidan, Bhubaneswar, Utkarsh Odisha 2025 showcased Odisha's industrial, green-energy, port-led, and IT investment roadmap.",
        "is_current_affairs": True,
        "event_month": "2025-01",
        "tags": ["odisha-ca", "economy", "investment"],
    },
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "mcq",
        "front": "Which traditional red weaver ant chutney prepared by tribal communities in Odisha's Mayurbhanj district received a Geographical Indication (GI) tag in January 2024?",
        "back": "Similipal Kai Chutney",
        "options": [
            "Koraput Tamarind Chutney",
            "Kandhamal Haldi Paste",
            "Similipal Kai Chutney",
            "Mayurbhanj Sal Seed Paste",
        ],
        "correct_option_index": 2,
        "explanation": "Made from red weaver ants (Oecophylla smaragdina) harvested from Similipal forests by Santhal, Kolha, and Bhumija communities, Similipal Kai Chutney received its GI tag in January 2024.",
        "is_current_affairs": True,
        "event_month": "2024-01",
        "tags": ["odisha-ca", "gi-tag", "tribes"],
    },
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "basic",
        "front": "Name three notable Odisha tribal craft or agricultural products (other than Similipal Kai Chutney) that were awarded GI tags in January 2024.",
        "back": "Kapdaganda Shawl (Dongria Kondh tribe, Rayagada/Kalahandi), Lanjia Saora Painting / Idital (Rayagada), and Koraput Kala Jeera Rice ('Prince of Rice', Koraput).",
        "explanation": "All three reflect Odisha's rich tribal heritage: Kapdaganda is embroidered on coarse off-white cloth by Dongria Kondh women, Idital are ritual wall murals of Lanjia Saoras, and Kala Jeera is an aromatic black rice.",
        "is_current_affairs": True,
        "event_month": "2024-01",
        "tags": ["odisha-ca", "gi-tag", "culture"],
    },
    {
        "topic_id": "p1-ca-odisha",
        "card_type": "basic",
        "front": "Who were the four personalities from Odisha honoured with the Padma Shri Award in 2025?",
        "back": "Dr. Ashok Kumar Mahapatra (Medicine), Adwaita Charan Gadanayak (Art — Sculpture), Durga Charan Ranbir (Art — Odissi Dance), and Pratibha Satpathy (Literature & Education).",
        "explanation": "Announced on Republic Day eve 2025, the four awardees represent Odisha's excellence in neurosurgery, monumental sculpture (including the India Gate Netaji statue), classical Odissi, and modern Odia poetry.",
        "is_current_affairs": True,
        "event_month": "2025-01",
        "tags": ["odisha-ca", "awards", "padma-shri"],
    },
    # =========================================================================
    # 4. p1-ca-sports (9 Current Affairs cards)
    # =========================================================================
    {
        "topic_id": "p1-ca-sports",
        "card_type": "mcq",
        "front": "How many medals did India win at the Paris 2024 Summer Olympics, and who became the first athlete from independent India to win two medals in a single Olympic Games?",
        "back": "6 medals (1 silver, 5 bronze); Manu Bhaker",
        "options": [
            "7 medals (1 gold, 2 silver, 4 bronze); Neeraj Chopra",
            "6 medals (1 silver, 5 bronze); Manu Bhaker",
            "6 medals (2 silver, 4 bronze); Swapnil Kusale",
            "5 medals (1 silver, 4 bronze); Harmanpreet Singh",
        ],
        "correct_option_index": 1,
        "explanation": "India won 6 medals at Paris 2024 (1 silver + 5 bronze). Shooter Manu Bhaker won bronze in women's 10m air pistol and bronze in 10m air pistol mixed team alongside Sarabjot Singh.",
        "is_current_affairs": True,
        "event_month": "2024-08",
        "tags": ["sports-ca", "olympics", "paris-2024"],
    },
    {
        "topic_id": "p1-ca-sports",
        "card_type": "basic",
        "front": "List all six Indian medallists at the Paris 2024 Summer Olympics along with their sports and medal colours.",
        "back": "1) Neeraj Chopra — Silver (Men's Javelin); 2) Manu Bhaker — Bronze (Women's 10m Air Pistol); 3) Manu Bhaker & Sarabjot Singh — Bronze (10m Air Pistol Mixed Team); 4) Swapnil Kusale — Bronze (Men's 50m Rifle 3 Positions); 5) Aman Sehrawat — Bronze (Men's 57kg Freestyle Wrestling); 6) Indian Men's Hockey Team — Bronze.",
        "explanation": "India's Men's Hockey team secured back-to-back Olympic bronze medals (Tokyo 2020 & Paris 2024), while 21-year-old Aman Sehrawat became India's youngest individual Olympic medallist.",
        "is_current_affairs": True,
        "event_month": "2024-08",
        "tags": ["sports-ca", "olympics", "paris-2024"],
    },
    {
        "topic_id": "p1-ca-sports",
        "card_type": "cloze",
        "front": "At the Paris 2024 Paralympic Games, India recorded its highest-ever tally of {{c1::29::Total medals}} medals, winning {{c2::7::Gold count}} gold, 9 silver, and 13 bronze medals.",
        "back": "29; 7",
        "explanation": "Finishing 18th on the overall medal table, India surpassed its Tokyo 2020 haul of 19 medals with standout gold medals from Avani Lekhara, Sumit Antil, Harvinder Singh, Dharambir, Praveen Kumar, Navdeep Singh, and Nitesh Kumar.",
        "is_current_affairs": True,
        "event_month": "2024-09",
        "tags": ["sports-ca", "paralympics", "paris-2024"],
    },
    {
        "topic_id": "p1-ca-sports",
        "card_type": "mcq",
        "front": "Who defeated Ding Liren in Singapore on 12 December 2024 to become the youngest undisputed World Chess Champion in history?",
        "back": "D. Gukesh",
        "options": [
            "R. Praggnanandhaa",
            "Arjun Erigaisi",
            "D. Gukesh",
            "Vidit Gujrathi",
        ],
        "correct_option_index": 2,
        "explanation": "At 18 years and 6 months, Indian Grandmaster Dommaraju Gukesh broke Garry Kasparov's record to become the youngest World Chess Champion and the second Indian champion after Viswanathan Anand.",
        "is_current_affairs": True,
        "event_month": "2024-12",
        "tags": ["sports-ca", "chess", "world-championship"],
    },
    {
        "topic_id": "p1-ca-sports",
        "card_type": "mcq",
        "front": "Which team did India defeat in the final at Barbados on 29 June 2024 to lift the ICC Men's T20 World Cup 2024?",
        "back": "South Africa",
        "options": [
            "Australia",
            "England",
            "New Zealand",
            "South Africa",
        ],
        "correct_option_index": 3,
        "explanation": "Captained by Rohit Sharma, India went unbeaten in the tournament and edged past South Africa by 7 runs at Kensington Oval, Bridgetown to claim their second T20 World Cup title (first since 2007).",
        "is_current_affairs": True,
        "event_month": "2024-06",
        "tags": ["sports-ca", "cricket", "t20-world-cup"],
    },
    {
        "topic_id": "p1-ca-sports",
        "card_type": "mcq",
        "front": "Which country won the ICC Men's Champions Trophy 2025 final played in Dubai in March 2025?",
        "back": "India",
        "options": [
            "India",
            "New Zealand",
            "Australia",
            "Pakistan",
        ],
        "correct_option_index": 0,
        "explanation": "India defeated New Zealand by 4 wickets in the Dubai final in March 2025 to win an unprecedented third ICC Champions Trophy title, remaining undefeated throughout the tournament.",
        "is_current_affairs": True,
        "event_month": "2025-03",
        "tags": ["sports-ca", "cricket", "champions-trophy"],
    },
    {
        "topic_id": "p1-ca-sports",
        "card_type": "basic",
        "front": "Name the four sportspersons conferred the Major Dhyan Chand Khel Ratna Award 2024 (presented at Rashtrapati Bhavan on 17 January 2025).",
        "back": "D. Gukesh (Chess), Manu Bhaker (Shooting), Harmanpreet Singh (Hockey), and Praveen Kumar (Para-Athletics).",
        "explanation": "India's highest sporting honour recognised Gukesh's World Chess title, Manu Bhaker's twin Paris Olympic bronzes, Captain Harmanpreet Singh's Olympic hockey bronze, and Praveen Kumar's Paris Paralympic high-jump gold.",
        "is_current_affairs": True,
        "event_month": "2025-01",
        "tags": ["sports-ca", "awards", "khel-ratna"],
    },
    {
        "topic_id": "p1-ca-sports",
        "card_type": "mcq",
        "front": "Which renowned Hindi poet and novelist from Chhattisgarh was announced in March 2025 as the recipient of the 59th Jnanpith Award?",
        "back": "Vinod Kumar Shukla",
        "options": [
            "Gulzar",
            "Vinod Kumar Shukla",
            "Jagadguru Rambhadracharya",
            "Damodar Mauzo",
        ],
        "correct_option_index": 1,
        "explanation": "Vinod Kumar Shukla became the first writer from Chhattisgarh to win the Jnanpith Award (59th edition, for 2024). The 58th Jnanpith Award (2023) went jointly to Gulzar (Urdu) and Jagadguru Rambhadracharya (Sanskrit).",
        "is_current_affairs": True,
        "event_month": "2025-03",
        "tags": ["sports-ca", "awards", "jnanpith"],
    },
    {
        "topic_id": "p1-ca-sports",
        "card_type": "cloze",
        "front": "Malayalam cinema legend {{c1::Mohanlal::Actor}} received the Dadasaheb Phalke Award (for 2023) at the 71st National Film Awards in September 2025, following {{c2::Mithun Chakraborty::Previous winner}} (honoured in October 2024 for 2022).",
        "back": "Mohanlal; Mithun Chakraborty",
        "explanation": "The Dadasaheb Phalke Award is India's highest honour in cinema, presented annually at the National Film Awards for lifetime contribution to Indian film.",
        "is_current_affairs": True,
        "event_month": "2025-09",
        "tags": ["sports-ca", "awards", "cinema"],
    },
    # =========================================================================
    # 5. p1-ca-schemes (8 Current Affairs cards)
    # =========================================================================
    {
        "topic_id": "p1-ca-schemes",
        "card_type": "mcq",
        "front": "Under the PM Surya Ghar: Muft Bijli Yojana launched in February 2024, up to how many units of free electricity per month are targeted for 1 crore households via rooftop solar?",
        "back": "300 units",
        "options": [
            "100 units",
            "200 units",
            "300 units",
            "500 units",
        ],
        "correct_option_index": 2,
        "explanation": "Approved in February 2024, PM Surya Ghar: Muft Bijli Yojana offers central financial subsidy and collateral-free loans for residential rooftop solar panels to deliver up to 300 free units monthly to 1 crore homes.",
        "is_current_affairs": True,
        "event_month": "2024-02",
        "tags": ["schemes-ca", "energy", "solar"],
    },
    {
        "topic_id": "p1-ca-schemes",
        "card_type": "cloze",
        "front": "On 29 October 2024, Ayushman Bharat PM-JAY was expanded through Ayushman Vay Vandana cards to extend universal ₹5 lakh annual health cover to all senior citizens aged {{c1::70 years and above::Age limit}}, irrespective of income.",
        "back": "70 years and above",
        "explanation": "Seniors aged 70+ belonging to families already enrolled in AB PM-JAY receive an exclusive additional top-up cover of up to ₹5 lakh per year under this expansion.",
        "is_current_affairs": True,
        "event_month": "2024-10",
        "tags": ["schemes-ca", "health", "ayushman-bharat"],
    },
    {
        "topic_id": "p1-ca-schemes",
        "card_type": "mcq",
        "front": "Approved by the Union Cabinet on 24 August 2024 and effective from 1 April 2025, which pension framework guarantees an assured pension, assured family pension, and assured minimum pension for central government employees?",
        "back": "Unified Pension Scheme (UPS)",
        "options": [
            "Atal Pension Yojana (APY)",
            "Pradhan Mantri Shram Yogi Maan-dhan",
            "Old Pension Restoration Scheme",
            "Unified Pension Scheme (UPS)",
        ],
        "correct_option_index": 3,
        "explanation": "UPS blends defined-benefit security with contributory funding under NPS, offering central employees an assured pension linked to years of service plus inflation indexation from 1 April 2025.",
        "is_current_affairs": True,
        "event_month": "2024-08",
        "tags": ["schemes-ca", "governance", "pension"],
    },
    {
        "topic_id": "p1-ca-schemes",
        "card_type": "basic",
        "front": "What is the purpose of the 'One Nation One Subscription' (ONOS) scheme approved by the Union Cabinet on 25 November 2024?",
        "back": "To provide unified, nationwide digital access to scholarly international research journals and academic databases for all government-run higher education institutions and central R&D laboratories.",
        "explanation": "Rolled out from 1 January 2025 for the 2025–2027 phase, ONOS replaces fragmented institutional subscriptions with a single centrally negotiated national subscription.",
        "is_current_affairs": True,
        "event_month": "2024-11",
        "tags": ["schemes-ca", "education", "research"],
    },
    {
        "topic_id": "p1-ca-schemes",
        "card_type": "mcq",
        "front": "According to the India State of Forest Report (ISFR) 2023 released in December 2024, what percentage of India's total geographical area is under combined Forest and Tree Cover?",
        "back": "25.17%",
        "options": [
            "25.17%",
            "21.76%",
            "24.62%",
            "33.00%",
        ],
        "correct_option_index": 0,
        "explanation": "ISFR 2023 (18th biennial report by Forest Survey of India) reported total forest and tree cover at 8,27,357 sq km (25.17% — comprising 21.76% forest cover and 3.41% tree cover), with Odisha among the top three states in cover increase.",
        "is_current_affairs": True,
        "event_month": "2024-12",
        "tags": ["schemes-ca", "reports", "environment"],
    },
    {
        "topic_id": "p1-ca-schemes",
        "card_type": "cloze",
        "front": "Approved in March 2024 with a five-year financial outlay of ₹10,371.92 crore, the {{c1::IndiaAI Mission::Mission}} aims to democratise GPU compute access, develop indigenous foundational models, and accelerate AI skilling.",
        "back": "IndiaAI Mission",
        "explanation": "Implemented by the IndiaAI Independent Business Division under MeitY, the mission strengthens sovereign artificial intelligence capabilities, datasets (AIKosh), and startup financing.",
        "is_current_affairs": True,
        "event_month": "2024-03",
        "tags": ["schemes-ca", "technology", "ai"],
    },
    {
        "topic_id": "p1-ca-schemes",
        "card_type": "mcq",
        "front": "Under the PM Vidyalaxmi Scheme approved in November 2024 for students admitted to Quality Higher Education Institutions (QHEIs), what interest subvention is offered on loans up to ₹10 lakh for families with annual income up to ₹8 lakh?",
        "back": "3% interest subvention",
        "options": [
            "1% interest subvention",
            "3% interest subvention",
            "5% interest subvention",
            "7.5% interest subvention",
        ],
        "correct_option_index": 1,
        "explanation": "PM Vidyalaxmi provides collateral-free, guarantor-free education loans with 75% credit guarantee up to ₹7.5 lakh and 3% interest subvention on loans up to ₹10 lakh for eligible meritorious students.",
        "is_current_affairs": True,
        "event_month": "2024-11",
        "tags": ["schemes-ca", "education", "students"],
    },
    {
        "topic_id": "p1-ca-schemes",
        "card_type": "basic",
        "front": "Expand the 'BioE3 Policy' approved by the Union Cabinet in August 2024 and state its strategic focus.",
        "back": "Biotechnology for Economy, Environment and Employment (BioE3) Policy — formulated by the Department of Biotechnology to foster high-performance biomanufacturing, Bio-AI hubs, biofoundries, smart proteins, and circular green growth.",
        "explanation": "BioE3 positions India as a global biomanufacturing hub across six thematic areas including bio-based chemicals, climate-resilient agriculture, carbon capture, and precision biotherapeutics.",
        "is_current_affairs": True,
        "event_month": "2024-08",
        "tags": ["schemes-ca", "biotechnology", "science"],
    },
    # =========================================================================
    # 6. p1-odisha-ancient (5 static cards)
    # =========================================================================
    {
        "topic_id": "p1-odisha-ancient",
        "card_type": "mcq",
        "front": "Which illustrious Kalinga emperor of the Mahameghavahana (Chedi) dynasty commissioned the 17-line Prakrit Hathigumpha inscription at Udayagiri hills near Bhubaneswar?",
        "back": "Emperor Kharavela",
        "options": [
            "Anantavarman Chodaganga Deva",
            "Kapilendra Deva",
            "Emperor Kharavela",
            "Yayati II",
        ],
        "correct_option_index": 2,
        "explanation": "Dating to the 1st century BCE in Brahmi script, the Hathigumpha inscription chronicles 13 regnal years of Emperor Kharavela, his patronage of Jainism, public irrigation canals, and military campaigns across India.",
        "is_current_affairs": False,
        "tags": ["odisha-history", "ancient", "kharavela"],
    },
    {
        "topic_id": "p1-odisha-ancient",
        "card_type": "basic",
        "front": "What distinctive political feature made the Bhauma-Kara dynasty (8th–10th century CE, capital Guhadevapataka/Jajpur) unique in early medieval Odisha?",
        "back": "Multiple sovereign queens ruled independently in their own right — starting with Tribhuvana Mahadevi I (first woman ruler of Odisha) and including Dandi Mahadevi, Gauri Mahadevi, and Vakula Mahadevi.",
        "explanation": "Bhauma-Kara rulers initially patronised Mahayana Buddhism (expanding Ratnagiri, Lalitgiri, and Udayagiri monasteries) before later embracing Shaivism and Vaishnavism.",
        "is_current_affairs": False,
        "tags": ["odisha-history", "medieval", "bhauma-kara"],
    },
    {
        "topic_id": "p1-odisha-ancient",
        "card_type": "cloze",
        "front": "Construction of Bhubaneswar's iconic Lingaraj Temple was initiated in the 11th century by King {{c1::Yayati II::Somavamsi ruler}} of the {{c2::Somavamsi::Dynasty}} dynasty and completed by his successor Uddyotakesari.",
        "back": "Yayati II; Somavamsi",
        "explanation": "The Somavamsis unified Kosala and Utkala and ushered in the golden age of Kalinga temple architecture at Bhubaneswar (Mukteswar, Rajarani, Brahmeswar, and Lingaraj temples).",
        "is_current_affairs": False,
        "tags": ["odisha-history", "somavamsi", "temples"],
    },
    {
        "topic_id": "p1-odisha-ancient",
        "card_type": "mcq",
        "front": "Which Eastern Ganga monarch initiated the construction of the present Shri Jagannath Temple at Puri in the 12th century CE?",
        "back": "Anantavarman Chodaganga Deva",
        "options": [
            "Narasimhadeva I",
            "Anantavarman Chodaganga Deva",
            "Purushottama Deva",
            "Mukunda Deva",
        ],
        "correct_option_index": 1,
        "explanation": "Anantavarman Chodaganga Deva (r. c. 1077–1147 CE) established imperial Eastern Ganga rule over Utkala and initiated the towering Jagannath Temple at Puri, later completed by Anangabhima Deva III.",
        "is_current_affairs": False,
        "tags": ["odisha-history", "eastern-ganga", "puri"],
    },
    {
        "topic_id": "p1-odisha-ancient",
        "card_type": "basic",
        "front": "Compare the historical roles of Kapilendra Deva (1435 CE) and Mukunda Deva (1568 CE) in medieval Odisha.",
        "back": "Kapilendra Deva founded the Suryavamsi Gajapati dynasty (1434/35 CE) and expanded Odisha's empire from the Ganga to the Kaveri; Mukunda Deva (Chalukya) was the last independent Hindu ruler of Odisha, defeated in 1568 when Afghan forces of Bengal Sultan Sulaiman Karrani conquered the kingdom.",
        "explanation": "Following 1568, Odisha passed successively under Afghan rule, Mughal rule (1592 under Akbar's general Man Singh), Maratha Bhonsles (1751), and the British East India Company (1803).",
        "is_current_affairs": False,
        "tags": ["odisha-history", "gajapati", "medieval"],
    },
    # =========================================================================
    # 7. p1-odisha-culture (5 static cards)
    # =========================================================================
    {
        "topic_id": "p1-odisha-culture",
        "card_type": "basic",
        "front": "Distinguish the three primary temple orders of Kalinga architecture — Rekha Deula, Pidha Deula, and Khakhara Deula — with an Odisha example of each.",
        "back": "Rekha Deula: tall curvilinear spire housing the sanctum (e.g., Lingaraj, Jagannath); Pidha Deula: stepped pyramidal roof forming the Jagamohana/assembly hall (e.g., Konark Jagamohana); Khakhara Deula: rectangular barrel-vaulted Shakti shrine (e.g., Vaital Deula, Bhubaneswar).",
        "explanation": "Kalinga architecture is a distinct regional sub-style of the North Indian Nagara temple tradition, characterised by rich exterior carving and plain interiors.",
        "is_current_affairs": False,
        "tags": ["odisha-culture", "architecture", "temples"],
    },
    {
        "topic_id": "p1-odisha-culture",
        "card_type": "mcq",
        "front": "Which 10th-century Somavamsi temple in Bhubaneswar is celebrated as the 'Gem of Odisha Architecture' for its exquisitely carved arched gateway (Torana)?",
        "back": "Mukteswar Temple",
        "options": [
            "Rajarani Temple",
            "Vaital Deula",
            "Mukteswar Temple",
            "Parsurameswar Temple",
        ],
        "correct_option_index": 2,
        "explanation": "Mukteswar Temple marks the stylistic transition between early and mature Kalinga architecture; nearby 11th-century Rajarani Temple is nicknamed the 'Love Temple' for its graceful sculptures and lacks a presiding deity.",
        "is_current_affairs": False,
        "tags": ["odisha-culture", "architecture", "bhubaneswar"],
    },
    {
        "topic_id": "p1-odisha-culture",
        "card_type": "cloze",
        "front": "Classical Odissi dance is distinguished by the sculptural three-bend {{c1::Tribhanga::Posture}} stance and was revived in the 20th century by legendary Guru {{c2::Kelucharan Mohapatra::Guru}} (first Odia to receive the Padma Vibhushan).",
        "back": "Tribhanga; Kelucharan Mohapatra",
        "explanation": "Rooted in ancient Mahari (temple dancer) and Gotipua traditions and attested in the Natyashastra as Odra-Magadhi, Odissi was codified alongside gurus Pankaj Charan Das and Deba Prasad Das.",
        "is_current_affairs": False,
        "tags": ["odisha-culture", "odissi", "dance"],
    },
    {
        "topic_id": "p1-odisha-culture",
        "card_type": "mcq",
        "front": "Which heritage crafts village in Odisha's Puri district is globally famous as the living hub of Pattachitra scroll painting and Gotipua dance?",
        "back": "Raghurajpur",
        "options": [
            "Pipli",
            "Barpali",
            "Nuapatna",
            "Raghurajpur",
        ],
        "correct_option_index": 3,
        "explanation": "Every household in Raghurajpur practises traditional crafts such as Pattachitra (cloth-based paintings using natural pigments), Tala Pattachitra (palm-leaf engraving), and papier-mâché masks; Pipli is famed for appliqué work.",
        "is_current_affairs": False,
        "tags": ["odisha-culture", "pattachitra", "crafts"],
    },
    {
        "topic_id": "p1-odisha-culture",
        "card_type": "basic",
        "front": "Briefly identify four iconic festivals of Odisha: Nuakhai, Raja Parba, Bali Jatra, and Dhanu Jatra.",
        "back": "Nuakhai: western Odisha harvest festival offering new rice on Bhadraba Shukla Panchami; Raja Parba: 3-day mid-June festival celebrating monsoon and womanhood; Bali Jatra: Cuttack maritime fair from Kartika Purnima commemorating Sadhabas' voyages to Bali/Java; Dhanu Jatra: Bargarh's world's largest open-air theatre depicting Krishna & Kansa.",
        "explanation": "Together these four festivals span Odisha's agrarian western plains, coastal maritime memory, Shakti/earth reverence, and folk performing theatre — making them recurring OPSC ASO favourites.",
        "is_current_affairs": False,
        "tags": ["odisha-culture", "festivals"],
    },
    # =========================================================================
    # 8. p1-odisha-lit (5 static cards)
    # =========================================================================
    {
        "topic_id": "p1-odisha-lit",
        "card_type": "mcq",
        "front": "Who is revered as the 'Adi Kavi' (First Poet) of Odia literature for composing the 15th-century Odia Mahabharata?",
        "back": "Sarala Das",
        "options": [
            "Sarala Das",
            "Balarama Das",
            "Jagannatha Das",
            "Upendra Bhanja",
        ],
        "correct_option_index": 0,
        "explanation": "A contemporary of Gajapati Kapilendra Deva, Sarala Das composed the Odia Mahabharata, Bilanka Ramayana, and Chandi Purana in vernacular Odia, laying the foundation of Odia literary identity.",
        "is_current_affairs": False,
        "tags": ["odisha-lit", "medieval", "sarala-das"],
    },
    {
        "topic_id": "p1-odisha-lit",
        "card_type": "basic",
        "front": "Name the five 15th–16th century Bhakti poet-saints of Odisha collectively known as the 'Panchasakha' and two landmark scriptures composed by them.",
        "back": "Balarama Das (Jagamohana / Dandi Ramayana), Jagannatha Das (Odia Bhagabata), Achyutananda Das, Jasobanta Das, and Ananta Das.",
        "explanation": "Contemporaries of Sri Chaitanya Mahaprabhu during Gajapati Prataparudra Deva's reign, the Panchasakha democratised sacred texts in Odia; Jagannatha Das's Bhagabata is recited in village Bhagabata Tungis across Odisha.",
        "mnemonic_note": "B-J-A-J-A: Balarama, Jagannatha, Achyutananda, Jasobanta, Ananta.",
        "is_current_affairs": False,
        "tags": ["odisha-lit", "panchasakha", "bhakti"],
    },
    {
        "topic_id": "p1-odisha-lit",
        "card_type": "cloze",
        "front": "Honoured as 'Vyasakabi' and father of modern Odia fiction, {{c1::Fakir Mohan Senapati::Author}} authored the landmark social-realist novel {{c2::Chha Mana Atha Guntha::Novel}} and the first modern Odia short story 'Rebati'.",
        "back": "Fakir Mohan Senapati; Chha Mana Atha Guntha",
        "explanation": "Fakir Mohan Senapati (1843–1918) also spearheaded the Odia language preservation movement; 'Chha Mana Atha Guntha' (Six Acres and a Third) exposed colonial-era zamindari exploitation.",
        "is_current_affairs": False,
        "tags": ["odisha-lit", "modern", "fakir-mohan"],
    },
    {
        "topic_id": "p1-odisha-lit",
        "card_type": "basic",
        "front": "Match these celebrated Odia writers with their honorifics and famous works: Radhanath Ray, Gangadhar Meher, and Pratibha Ray.",
        "back": "Radhanath Ray ('Kabibara'): 'Chilika' & 'Mahayatra'; Gangadhar Meher ('Swabhaba Kabi'): 'Tapaswini' & 'Pranayaballari'; Pratibha Ray (2011 Jnanpith laureate): 'Yajnaseni' & 'Shilapadma'.",
        "explanation": "Along with Madhusudan Rao ('Bhaktakabi') and Fakir Mohan Senapati, Radhanath Ray formed the trinity of modern Odia literature; Pratibha Ray became the first Odia woman to receive the Jnanpith Award.",
        "is_current_affairs": False,
        "tags": ["odisha-lit", "personalities"],
    },
    {
        "topic_id": "p1-odisha-lit",
        "card_type": "mcq",
        "front": "Who was the first Odia author to receive the Jnanpith Award (in 1973 for the novel 'Mati Matala'), and in which year was Odia granted Classical Language status?",
        "back": "Gopinath Mohanty; 2014",
        "options": [
            "Sachidananda Routray; 2013",
            "Gopinath Mohanty; 2014",
            "Sitakant Mahapatra; 2014",
            "Gopinath Mohanty; 2008",
        ],
        "correct_option_index": 1,
        "explanation": "Four Odia writers have won the Jnanpith Award: Gopinath Mohanty (1973), Sachidananda Routray (1986), Sitakant Mahapatra (1993), and Pratibha Ray (2011). Odia became India's 6th Classical Language in 2014.",
        "is_current_affairs": False,
        "tags": ["odisha-lit", "jnanpith", "classical-odia"],
    },
    # =========================================================================
    # 9. p1-odisha-tribes (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-odisha-tribes",
        "card_type": "cloze",
        "front": "Odisha is home to {{c1::62::ST count}} Scheduled Tribes and {{c2::13::PVTG count}} Particularly Vulnerable Tribal Groups (PVTGs) — the largest number of PVTGs in any Indian state.",
        "back": "62; 13",
        "explanation": "Scheduled Tribes account for nearly 22.85% of Odisha's population (2011 Census), with Kondh, Santhal, Saora, and Gond among the most populous communities.",
        "is_current_affairs": False,
        "tags": ["odisha-tribes", "pvtg", "demography"],
    },
    {
        "topic_id": "p1-odisha-tribes",
        "card_type": "mcq",
        "front": "Which of the following tribal communities of Odisha is classified as a Particularly Vulnerable Tribal Group (PVTG) inhabiting the Niyamgiri hills?",
        "back": "Dongria Kondh",
        "options": [
            "Santhal",
            "Gond",
            "Dongria Kondh",
            "Munda",
        ],
        "correct_option_index": 2,
        "explanation": "Odisha's 13 PVTGs include Dongria Kondh (Rayagada/Kalahandi), Bonda (Malkangiri), Juang (Keonjhar), Lanjia Saora (Rayagada/Gajapati), Mankidia, Birhor, Didayi, Hill Kharia, Lodha, Paudi Bhuyan, Chuktia Bhunjia, Kutia Kondh, and Saora.",
        "is_current_affairs": False,
        "tags": ["odisha-tribes", "pvtg"],
    },
    {
        "topic_id": "p1-odisha-tribes",
        "card_type": "mcq",
        "front": "How does Odisha's Mayurbhanj Chhau (inscribed on UNESCO's Intangible Cultural Heritage list in 2010) distinctively differ from Seraikela and Purulia Chhau?",
        "back": "It is performed without masks",
        "options": [
            "It is performed exclusively by women",
            "It uses no percussion instruments",
            "It is performed only inside temple sanctums",
            "It is performed without masks",
        ],
        "correct_option_index": 3,
        "explanation": "While Seraikela (Jharkhand) and Purulia (West Bengal) Chhau dancers wear elaborate masks, Mayurbhanj Chhau relies on vigorous martial body movements and facial expression without masks.",
        "is_current_affairs": False,
        "tags": ["odisha-tribes", "folk-dance", "chhau"],
    },
    {
        "topic_id": "p1-odisha-tribes",
        "card_type": "basic",
        "front": "Identify the cultural significance of Sambalpuri Bandha (Ikat), Kotpad Handloom, and Dhemsa dance in Odisha.",
        "back": "Sambalpuri Ikat: GI-tagged tie-dyed handloom sarees of western Odisha; Kotpad Handloom: GI-tagged organic cotton woven by Mirgan weavers of Koraput using Aal (Indian madder) natural dye; Dhemsa: traditional group circle dance of Koraput's tribal communities.",
        "explanation": "Kotpad Handloom was Odisha's first GI-tagged product (2005), while Sambalpuri Ikat motifs (shankha, chakra, phula) are iconic symbols of Odisha's textile heritage.",
        "is_current_affairs": False,
        "tags": ["odisha-tribes", "gi-tag", "folk-culture"],
    },
    # =========================================================================
    # 10. p1-odisha-econ (5 static cards)
    # =========================================================================
    {
        "topic_id": "p1-odisha-econ",
        "card_type": "mcq",
        "front": "Sukinda Valley in Odisha's Jajpur district accounts for over 95% of India's proven reserves of which vital industrial mineral?",
        "back": "Chromite",
        "options": [
            "Chromite",
            "Copper",
            "Uranium",
            "Mica",
        ],
        "correct_option_index": 0,
        "explanation": "Odisha is India's leading mineral-producing state, dominating national production of iron ore (Keonjhar/Sundargarh), chromite (Sukinda Valley), bauxite (Koraput/Rayagada), and nickel.",
        "is_current_affairs": False,
        "tags": ["odisha-econ", "minerals", "chromite"],
    },
    {
        "topic_id": "p1-odisha-econ",
        "card_type": "cloze",
        "front": "National Aluminium Company Limited (NALCO), a Navratna CPSE founded in 1981, sources its bauxite ore primarily from the {{c1::Panchpatmali::Bauxite mine}} hills in {{c2::Koraput::District}} district of Odisha.",
        "back": "Panchpatmali; Koraput",
        "explanation": "NALCO operates its bauxite mine and alumina refinery at Damanjodi (Koraput) and its aluminium smelter and captive power plant at Angul, leveraging Odisha's rich bauxite and Talcher coal reserves.",
        "is_current_affairs": False,
        "tags": ["odisha-econ", "nalco", "bauxite"],
    },
    {
        "topic_id": "p1-odisha-econ",
        "card_type": "mcq",
        "front": "Commissioned in 1959 during the Second Five-Year Plan, the Rourkela Steel Plant (India's first integrated public-sector steel plant) was built in collaboration with which country?",
        "back": "West Germany",
        "options": [
            "Soviet Union",
            "West Germany",
            "United Kingdom",
            "Japan",
        ],
        "correct_option_index": 1,
        "explanation": "Rourkela Steel Plant (Sundargarh district, operated by SAIL) was set up with West German firms Krupp and Demag; Bhilai (USSR) and Durgapur (UK) were the other Second Plan steel plants.",
        "mnemonic_note": "Second Plan Steel Plants: Rourkela-Germany, Bhilai-USSR, Durgapur-UK.",
        "is_current_affairs": False,
        "tags": ["odisha-econ", "steel", "rourkela"],
    },
    {
        "topic_id": "p1-odisha-econ",
        "card_type": "basic",
        "front": "State the location, year of Major Port status, and economic importance of Paradip Port in Odisha.",
        "back": "Located in Jagatsinghpur district at the Mahanadi–Bay of Bengal confluence; declared India's 8th Major Port on 18 April 1966; Odisha's only Major Port and one of India's highest cargo-handling deep-water ports.",
        "explanation": "Conceptualised by former CM Biju Patnaik, Paradip serves the mineral-rich hinterland of Odisha, Jharkhand, and Chhattisgarh, handling iron ore, thermal coal, fertilisers, and crude petroleum.",
        "is_current_affairs": False,
        "tags": ["odisha-econ", "ports", "paradip"],
    },
    {
        "topic_id": "p1-odisha-econ",
        "card_type": "basic",
        "front": "Highlight the economic roles of Kalinganagar (Jajpur) and Odisha's marine fisheries & millet sectors.",
        "back": "Kalinganagar is Odisha's premier integrated steel and stainless-steel industrial hub (Tata Steel, Jindal Stainless, NINL); Odisha's 480 km coastline and Chilika lagoon drive major marine/brackish shrimp and fish exports, while the Odisha Millet Mission boosted tribal farm incomes.",
        "explanation": "Diversifying beyond raw mineral extraction into downstream steel value addition, coastal aquaculture, and climate-resilient millet agriculture is central to Odisha's industrial strategy.",
        "is_current_affairs": False,
        "tags": ["odisha-econ", "industry", "fisheries"],
    },
    # =========================================================================
    # 11. p1-odisha-schemes (5 cards — 4 Current Affairs + 1 Static)
    # =========================================================================
    {
        "topic_id": "p1-odisha-schemes",
        "card_type": "mcq",
        "front": "Under Odisha's Samrudha Krushak Yojana rolled out in December 2024 at Sohela (Bargarh), what total procurement price per quintal of paddy (MSP plus state input assistance via DBT) is assured to registered farmers?",
        "back": "₹3,100 per quintal",
        "options": [
            "₹2,300 per quintal",
            "₹2,800 per quintal",
            "₹3,100 per quintal",
            "₹3,500 per quintal",
        ],
        "correct_option_index": 2,
        "explanation": "Approved in October 2024 and formally launched on 8 December 2024 in Sohela (Bargarh), Samrudha Krushak Yojana tops up the central MSP via Direct Benefit Transfer so paddy farmers receive ₹3,100/quintal.",
        "is_current_affairs": True,
        "event_month": "2024-12",
        "tags": ["odisha-schemes", "agriculture", "current-affairs"],
    },
    {
        "topic_id": "p1-odisha-schemes",
        "card_type": "cloze",
        "front": "In April 2025, Odisha converged the state's {{c1::Gopabandhu Jan Arogya Yojana (GJAY)::State scheme}} with Ayushman Bharat PM-JAY, offering ₹5 lakh annual cashless treatment per family plus an additional {{c2::₹5 lakh::Extra cover for women}} exclusively for female family members.",
        "back": "Gopabandhu Jan Arogya Yojana (GJAY); ₹5 lakh",
        "explanation": "Officially launched at Cuttack on 11 April 2025, the converged GJAY–AB PM-JAY scheme expanded cashless hospital access for Odisha families across empanelled hospitals nationwide.",
        "is_current_affairs": True,
        "event_month": "2025-04",
        "tags": ["odisha-schemes", "health", "current-affairs"],
    },
    {
        "topic_id": "p1-odisha-schemes",
        "card_type": "mcq",
        "front": "Launched on 30 March 2025 at Bhawanipatna (Kalahandi), what financial assistance is provided per beneficiary under Odisha's Antyodaya Gruha Yojana for building a pucca rural house?",
        "back": "₹1,20,000",
        "options": [
            "₹75,000",
            "₹1,00,000",
            "₹1,50,000",
            "₹1,20,000",
        ],
        "correct_option_index": 3,
        "explanation": "Antyodaya Gruha Yojana is a state-funded rural housing scheme providing ₹1.20 lakh (plus early-completion incentives) to vulnerable kutcha-house and excluded rural families, including priority for martyrs' families and Padma awardees.",
        "is_current_affairs": True,
        "event_month": "2025-03",
        "tags": ["odisha-schemes", "housing", "current-affairs"],
    },
    {
        "topic_id": "p1-odisha-schemes",
        "card_type": "cloze",
        "front": "Under Odisha's Subhadra Yojana (launched September 2024), the annual ₹10,000 DBT assistance to eligible women aged 21–60 is disbursed in two equal ₹5,000 instalments on {{c1::Raksha Bandhan::Festival}} and {{c2::International Women's Day (8 March)::Global Day}}.",
        "back": "Raksha Bandhan; International Women's Day (8 March)",
        "explanation": "Subhadra Yojana also issues Subhadra Debit Cards and incentivises digital transactions across gram panchayats and urban local bodies to promote women's financial inclusion.",
        "is_current_affairs": True,
        "event_month": "2024-09",
        "tags": ["odisha-schemes", "women-empowerment", "current-affairs"],
    },
    {
        "topic_id": "p1-odisha-schemes",
        "card_type": "basic",
        "front": "Explain the core design and significance of the Odisha Millet Mission (now expanded as Shree Anna Abhiyan).",
        "back": "Launched in 2017 as the Special Programme for Promotion of Millets in Tribal Areas, it revives ragi and indigenous millets through farmer incentives, MSP procurement, Women SHG-run millet cafes/processing units, and inclusion of millets in PDS and ICDS.",
        "explanation": "Recognised nationally by NITI Aayog and globally by FAO as a model for climate-resilient, nutrition-sensitive tribal agriculture, Shree Anna Abhiyan spans Odisha's millet-growing blocks.",
        "is_current_affairs": False,
        "tags": ["odisha-schemes", "millets", "agriculture"],
    },
    # =========================================================================
    # 12. p1-econ-basics (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-econ-basics",
        "card_type": "basic",
        "front": "State the exact relationship between GDP, GNP, and NNP at Factor Cost (National Income).",
        "back": "GNP = GDP + Net Factor Income from Abroad (NFIA); NNP = GNP − Depreciation; National Income (NNP at Factor Cost) = NNP at Market Price − Indirect Taxes + Subsidies.",
        "explanation": "GDP measures output produced within domestic territory regardless of nationality, whereas GNP measures output produced by a country's nationals anywhere in the world.",
        "mnemonic_note": "Gross − Depreciation = Net; Domestic + NFIA = National; Market Price − Net Indirect Taxes = Factor Cost.",
        "is_current_affairs": False,
        "tags": ["economy", "national-income", "gdp"],
    },
    {
        "topic_id": "p1-econ-basics",
        "card_type": "mcq",
        "front": "Which graphical curve and corresponding numerical index are used to measure income or wealth inequality in an economy?",
        "back": "Lorenz Curve and Gini Coefficient",
        "options": [
            "Lorenz Curve and Gini Coefficient",
            "Laffer Curve and Consumer Price Index",
            "Phillips Curve and Human Development Index",
            "Kuznets Curve and Wholesale Price Index",
        ],
        "correct_option_index": 0,
        "explanation": "The Lorenz Curve plots cumulative income share against cumulative population share; the Gini Coefficient (0 = perfect equality, 1 = perfect inequality) equals the ratio of the area between the equality line and the Lorenz Curve to the total triangle area.",
        "is_current_affairs": False,
        "tags": ["economy", "inequality", "curves"],
    },
    {
        "topic_id": "p1-econ-basics",
        "card_type": "cloze",
        "front": "In macroeconomics, the {{c1::Phillips Curve::Curve}} shows an inverse short-run relationship between the rate of {{c2::unemployment::Macro variable}} and the rate of inflation.",
        "back": "Phillips Curve; unemployment",
        "explanation": "Simultaneous high inflation and high unemployment with stagnant growth breaks the simple Phillips trade-off and is termed Stagflation.",
        "is_current_affairs": False,
        "tags": ["economy", "inflation", "curves"],
    },
    {
        "topic_id": "p1-econ-basics",
        "card_type": "basic",
        "front": "Compare CPI (Consumer Price Index) and WPI (Wholesale Price Index) in India, and identify the three economic sectors.",
        "back": "CPI (published by NSO/MoSPI) tracks retail prices of both goods and services and is RBI's inflation-targeting anchor; WPI (Office of Economic Adviser, DPIIT) tracks bulk prices of goods ONLY (excludes services). Economic sectors: Primary (agriculture/mining), Secondary (manufacturing/construction), Tertiary (services — largest share of India's GDP).",
        "explanation": "Because services form over half of India's economy and household spending, CPI Combined better reflects actual cost-of-living inflation than WPI.",
        "is_current_affairs": False,
        "tags": ["economy", "inflation", "sectors"],
    },
    # =========================================================================
    # 13. p1-econ-banking (5 static cards)
    # =========================================================================
    {
        "topic_id": "p1-econ-banking",
        "card_type": "cloze",
        "front": "The Reserve Bank of India (RBI) was established on {{c1::1 April 1935::Establishment date}} following the Hilton Young Commission report and was nationalised on {{c2::1 January 1949::Nationalisation date}}.",
        "back": "1 April 1935; 1 January 1949",
        "explanation": "Initially headquartered in Calcutta (shifted permanently to Bombay/Mumbai in 1937), RBI operates under the RBI Act, 1934; Sir Osborne Smith was its first Governor and C.D. Deshmukh its first Indian Governor.",
        "is_current_affairs": False,
        "tags": ["economy", "rbi", "banking"],
    },
    {
        "topic_id": "p1-econ-banking",
        "card_type": "basic",
        "front": "Distinguish Cash Reserve Ratio (CRR) from Statutory Liquidity Ratio (SLR) in RBI monetary control.",
        "back": "CRR is the mandatory share of a bank's Net Demand and Time Liabilities (NDTL) kept purely as CASH with the RBI (earns zero interest); SLR is the mandatory share of NDTL maintained by banks with themselves in liquid assets — cash, gold, or approved government securities.",
        "explanation": "Raising CRR or SLR absorbs lendable bank liquidity (contractionary policy to fight inflation), whereas lowering them expands credit supply.",
        "is_current_affairs": False,
        "tags": ["economy", "monetary-policy", "rbi"],
    },
    {
        "topic_id": "p1-econ-banking",
        "card_type": "mcq",
        "front": "Under India's statutory flexible inflation targeting framework (RBI Act), what is the mandated CPI inflation target for the 6-member Monetary Policy Committee (MPC)?",
        "back": "4% with a tolerance band of ±2% (2% to 6%)",
        "options": [
            "2% with a tolerance band of ±1%",
            "4% with a tolerance band of ±2% (2% to 6%)",
            "5% with a tolerance band of ±2%",
            "6% with a tolerance band of ±3%",
        ],
        "correct_option_index": 1,
        "explanation": "The MPC comprises 3 RBI officials (led by the Governor) and 3 external Government-appointed members; failure to keep CPI within 2%–6% for three consecutive quarters requires a formal explanation to the Government.",
        "is_current_affairs": False,
        "tags": ["economy", "mpc", "inflation"],
    },
    {
        "topic_id": "p1-econ-banking",
        "card_type": "mcq",
        "front": "What overall percentage of Adjusted Net Bank Credit (ANBC) must domestic scheduled commercial banks allocate under RBI's Priority Sector Lending (PSL) norms?",
        "back": "40%",
        "options": [
            "25%",
            "33%",
            "40%",
            "50%",
        ],
        "correct_option_index": 2,
        "explanation": "Priority Sector Lending (40% overall, including an 18% sub-target for agriculture) directs institutional credit to vital sectors such as agriculture, MSMEs, education, affordable housing, and renewable energy.",
        "is_current_affairs": False,
        "tags": ["economy", "banking", "psl"],
    },
    {
        "topic_id": "p1-econ-banking",
        "card_type": "basic",
        "front": "Explain Reverse Repo Rate, Bank Rate, Marginal Standing Facility (MSF), and the role of NPCI in India's payment ecosystem.",
        "back": "Reverse Repo: rate RBI pays banks to park surplus funds; Bank Rate: penal/long-term rediscount rate without collateral; MSF: overnight emergency borrowing window above Repo using SLR securities; NPCI (founded 2008 by RBI & IBA) operates UPI, RuPay, IMPS, AePS, and FASTag.",
        "explanation": "Under RBI's Liquidity Adjustment Facility (LAF) corridor, the Standing Deposit Facility (SDF) acts as the floor and MSF/Bank Rate acts as the ceiling around the Policy Repo Rate.",
        "is_current_affairs": False,
        "tags": ["economy", "banking", "upi"],
    },
    # =========================================================================
    # 14. p1-econ-fiscal (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-econ-fiscal",
        "card_type": "basic",
        "front": "Distinguish Revenue Expenditure from Capital Expenditure in the Union Budget with two examples of each.",
        "back": "Revenue Expenditure neither creates physical/financial assets nor reduces liabilities (e.g., salaries, pensions, subsidies, interest payments); Capital Expenditure creates long-term assets or reduces liabilities (e.g., highways, railways, defence capital purchases, loan repayment).",
        "explanation": "Higher Capital Expenditure carries a larger economic multiplier effect by crowding in private investment and expanding long-run productive capacity.",
        "is_current_affairs": False,
        "tags": ["economy", "budget", "fiscal-policy"],
    },
    {
        "topic_id": "p1-econ-fiscal",
        "card_type": "cloze",
        "front": "In government budget accounting, {{c1::Primary Deficit::Deficit}} is calculated as Fiscal Deficit minus {{c2::Interest Payments::Subtracted item}}, reflecting current-year borrowing exclusive of past debt servicing.",
        "back": "Primary Deficit; Interest Payments",
        "explanation": "Fiscal Deficit equals Total Expenditure minus Total Receipts excluding borrowings (i.e., the government's total net borrowing requirement for the fiscal year).",
        "is_current_affairs": False,
        "tags": ["economy", "budget", "deficits"],
    },
    {
        "topic_id": "p1-econ-fiscal",
        "card_type": "mcq",
        "front": "Which parliamentary legislation enacted in 2003 institutionalised fiscal discipline, deficit targets, and budgetary transparency for the Central Government?",
        "back": "FRBM Act, 2003",
        "options": [
            "FEMA Act, 1999",
            "SARFAESI Act, 2002",
            "Competition Act, 2002",
            "FRBM Act, 2003",
        ],
        "correct_option_index": 3,
        "explanation": "The Fiscal Responsibility and Budget Management (FRBM) Act, 2003 requires Medium-Term Fiscal Policy statements alongside the Union Budget and sets glide paths for fiscal deficit and public debt.",
        "is_current_affairs": False,
        "tags": ["economy", "fiscal-policy", "frbm"],
    },
    {
        "topic_id": "p1-econ-fiscal",
        "card_type": "basic",
        "front": "Compare Direct vs Indirect Taxes in India and state how vertical tax devolution is recommended.",
        "back": "Direct taxes (Income Tax, Corporate Tax) fall directly on the earner and cannot be shifted; Indirect taxes (GST, Customs Duty) are levied on goods/services and shifted to end consumers. Under Article 280, the Finance Commission recommends vertical devolution of central taxes to states (15th FC fixed states' share at 41%).",
        "explanation": "Direct taxes are generally progressive (higher rates for higher incomes), whereas indirect taxes are broadly regressive unless structured with zero/lower GST slabs for essentials.",
        "is_current_affairs": False,
        "tags": ["economy", "taxation", "finance-commission"],
    },
    # =========================================================================
    # 15. p1-econ-planning (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-econ-planning",
        "card_type": "mcq",
        "front": "Which economic models guided India's First Five-Year Plan (1951–56) and Second Five-Year Plan (1956–61) respectively?",
        "back": "Harrod–Domar model and P.C. Mahalanobis model",
        "options": [
            "Harrod–Domar model and P.C. Mahalanobis model",
            "P.C. Mahalanobis model and Gadgil Formula",
            "Keynesian model and Solow model",
            "Rao–Manmohan model and Harrod–Domar model",
        ],
        "correct_option_index": 0,
        "explanation": "The First Plan (1951–56, Harrod–Domar) prioritised agriculture, irrigation (Bhakra-Nangal, Hirakud), and price stability; the Second Plan (1956–61, Mahalanobis) focused on rapid heavy industrialisation and public-sector steel plants.",
        "is_current_affairs": False,
        "tags": ["economy", "planning", "five-year-plans"],
    },
    {
        "topic_id": "p1-econ-planning",
        "card_type": "cloze",
        "front": "Enacted in {{c1::2005::Year}}, the Mahatma Gandhi National Rural Employment Guarantee Act (MGNREGA) legally guarantees at least {{c2::100 days::Guaranteed days}} of unskilled wage employment per financial year to every willing rural household.",
        "back": "2005; 100 days",
        "explanation": "Implemented predominantly through Gram Panchayats with at least one-third participation mandated for women, MGNREGA is one of the world's largest rights-based social safety nets.",
        "is_current_affairs": False,
        "tags": ["economy", "employment", "mgnrega"],
    },
    {
        "topic_id": "p1-econ-planning",
        "card_type": "basic",
        "front": "Summarise the core benefits of three flagship central welfare schemes: PM-KISAN, PM Jan Dhan Yojana (PMJDY), and Ayushman Bharat PM-JAY.",
        "back": "PM-KISAN (2019): ₹6,000/year direct income support in three ₹2,000 DBT instalments to eligible farmer families; PMJDY (Aug 2014): universal zero-balance bank accounts and RuPay cards for financial inclusion; PM-JAY (Sep 2018): ₹5 lakh/family/year cashless hospitalisation cover.",
        "explanation": "Together with Aadhaar and mobile connectivity (the JAM Trinity), these schemes transformed welfare delivery by reducing leakages via Direct Benefit Transfers.",
        "is_current_affairs": False,
        "tags": ["economy", "schemes", "welfare"],
    },
    {
        "topic_id": "p1-econ-planning",
        "card_type": "mcq",
        "front": "Which three broad dimensions are evaluated by the Global and National Multidimensional Poverty Index (MPI), complementing consumption-based committees like Tendulkar (2009) and Rangarajan (2014)?",
        "back": "Health, Education, and Standard of Living",
        "options": [
            "GDP, Inflation, and Exports",
            "Health, Education, and Standard of Living",
            "Agriculture, Industry, and Services",
            "Income, Savings, and Taxation",
        ],
        "correct_option_index": 1,
        "explanation": "Developed globally by UNDP & OPHI (and adapted for India by NITI Aayog with 12 indicators across Health, Education, and Standard of Living), MPI captures non-monetary deprivations beyond pure expenditure lines.",
        "is_current_affairs": False,
        "tags": ["economy", "poverty", "mpi"],
    },
    # =========================================================================
    # 16. p1-def-ranks (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-def-ranks",
        "card_type": "mcq",
        "front": "Under Article 53(2) of the Constitution of India, who is the Supreme Commander of the Defence Forces of the Union?",
        "back": "The President of India",
        "options": [
            "The Prime Minister of India",
            "The Union Defence Minister",
            "The President of India",
            "The Chief of Defence Staff",
        ],
        "correct_option_index": 2,
        "explanation": "Article 53(2) vests supreme command of the Armed Forces in the President of India, exercised in accordance with law and on the aid and advice of the Union Council of Ministers.",
        "is_current_affairs": False,
        "tags": ["defence", "constitution", "ranks"],
    },
    {
        "topic_id": "p1-def-ranks",
        "card_type": "basic",
        "front": "State the equivalent officer ranks across the Indian Army, Indian Navy, and Indian Air Force for Four-Star, Three-Star, and Colonel levels.",
        "back": "Four-star: General (Army) = Admiral (Navy) = Air Chief Marshal (IAF); Three-star: Lieutenant General = Vice Admiral = Air Marshal; Colonel (Army) = Captain (Navy) = Group Captain (IAF).",
        "explanation": "Watch out for the common exam trap: a Naval 'Captain' is equivalent to an Army 'Colonel' and IAF 'Group Captain' — NOT to an Army Captain (which equals a Naval Lieutenant).",
        "is_current_affairs": False,
        "tags": ["defence", "ranks", "armed-forces"],
    },
    {
        "topic_id": "p1-def-ranks",
        "card_type": "cloze",
        "front": "The Indian Army is organised into {{c1::7::Number of commands}} commands (six operational commands plus ARTRAC at Shimla), while the {{c2::Andaman and Nicobar Command::First tri-service command}} (headquartered at Sri Vijaya Puram / Port Blair) is India's first tri-service theatre command.",
        "back": "7; Andaman and Nicobar Command",
        "explanation": "The six operational Army commands are Northern (Udhampur), Western (Chandimandir), South-Western (Jaipur), Southern (Pune), Central (Lucknow), and Eastern (Kolkata); Strategic Forces Command is the other tri-service command.",
        "is_current_affairs": False,
        "tags": ["defence", "commands", "army"],
    },
    {
        "topic_id": "p1-def-ranks",
        "card_type": "basic",
        "front": "What is the institutional role of the Department of Military Affairs (DMA) within India's Ministry of Defence?",
        "back": "Created in December 2019 and headed ex-officio by the Chief of Defence Staff (CDS) as Secretary, DMA promotes tri-service jointness in training, logistics, and procurement, and facilitates restructuring into Integrated Theatre Commands.",
        "explanation": "Before DMA's creation, the Armed Forces were attached offices under the Department of Defence; DMA integrated military expertise directly into Ministry of Defence policymaking.",
        "is_current_affairs": False,
        "tags": ["defence", "cds", "dma"],
    },
    # =========================================================================
    # 17. p1-def-tech (5 static cards)
    # =========================================================================
    {
        "topic_id": "p1-def-tech",
        "card_type": "basic",
        "front": "Name the five indigenous missile systems developed under India's Integrated Guided Missile Development Programme (IGMDP, launched 1983 under Dr. A.P.J. Abdul Kalam).",
        "back": "Prithvi (tactical surface-to-surface ballistic), Agni (intermediate/intercontinental ballistic), Trishul (short-range SAM), Nag (fire-and-forget anti-tank guided missile), and Akash (medium-range surface-to-air missile).",
        "explanation": "Conceived by DRDO in 1983 and formally completed in 2008, IGMDP laid the bedrock for India's strategic deterrence and air-defence capabilities.",
        "mnemonic_note": "P-A-T-N-A: Prithvi, Agni, Trishul, Nag, Akash.",
        "is_current_affairs": False,
        "tags": ["defence", "missiles", "igmdp"],
    },
    {
        "topic_id": "p1-def-tech",
        "card_type": "mcq",
        "front": "Which island off the coast of Odisha's Bhadrak district (formerly Wheeler Island) serves as India's primary strategic ballistic missile test facility alongside ITR Chandipur (Balasore)?",
        "back": "Dr. A.P.J. Abdul Kalam Island",
        "options": [
            "Sriharikota Island",
            "Nalabana Island",
            "Sagar Island",
            "Dr. A.P.J. Abdul Kalam Island",
        ],
        "correct_option_index": 3,
        "explanation": "Renamed in September 2015 in honour of the 'Missile Man of India', Dr. A.P.J. Abdul Kalam Island hosts Agni, Prithvi, and Pralay test launches, while Integrated Test Range (ITR) Chandipur in Balasore tests Akash, BrahMos, and Pinaka.",
        "is_current_affairs": False,
        "tags": ["defence", "missiles", "odisha"],
    },
    {
        "topic_id": "p1-def-tech",
        "card_type": "cloze",
        "front": "Jointly developed by India's DRDO and Russia's NPO Mashinostroyenia, the supersonic cruise missile {{c1::BrahMos::Missile}} takes its name from the {{c2::Brahmaputra and Moskva::Two rivers}} rivers.",
        "back": "BrahMos; Brahmaputra and Moskva",
        "explanation": "Capable of speeds around Mach 2.8–3.0, BrahMos can be launched from land, warships, submarines, and Sukhoi Su-30MKI fighter aircraft, and has also been exported to the Philippines.",
        "is_current_affairs": False,
        "tags": ["defence", "missiles", "brahmos"],
    },
    {
        "topic_id": "p1-def-tech",
        "card_type": "mcq",
        "front": "Built by Cochin Shipyard Limited and commissioned in September 2022, which warship is India's first indigenously designed and built aircraft carrier?",
        "back": "INS Vikrant (IAC-1)",
        "options": [
            "INS Vikrant (IAC-1)",
            "INS Vikramaditya",
            "INS Arihant",
            "INS Visakhapatnam",
        ],
        "correct_option_index": 0,
        "explanation": "INS Vikrant (IAC-1) made India one of a select group of nations capable of designing and building aircraft carriers; alongside LCA Tejas (indigenous fighter by HAL/ADA), it showcases defence Aatmanirbharta.",
        "is_current_affairs": False,
        "tags": ["defence", "navy", "indigenous"],
    },
    {
        "topic_id": "p1-def-tech",
        "card_type": "basic",
        "front": "Match these flagship Indian military exercises with their partner nations: Yudh Abhyas, Malabar, Shakti/Varuna/Garuda, and Surya Kiran.",
        "back": "Yudh Abhyas: India–USA (Army); Malabar: Quad Naval Exercise (India, USA, Japan, Australia); Shakti (Army), Varuna (Navy) & Garuda (Air Force): India–France; Surya Kiran: India–Nepal (Army).",
        "explanation": "Bilateral and multilateral exercises enhance interoperability and maritime security; remember France's trio cleanly — Shakti (land), Varuna (water/sea), Garuda (sky/air).",
        "mnemonic_note": "France Trio: Shakti = Army, Varuna = Water (Navy), Garuda = Bird (Air Force).",
        "is_current_affairs": False,
        "tags": ["defence", "exercises", "international"],
    },
    # =========================================================================
    # 18. p1-def-paramil (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-def-paramil",
        "card_type": "basic",
        "front": "List the five Central Armed Police Forces (CAPFs) under the Ministry of Home Affairs (MHA) and their primary operational mandates.",
        "back": "CRPF (internal security & counter-insurgency), BSF (India–Pakistan & India–Bangladesh borders), CISF (airports, metros, nuclear/industrial infrastructure), ITBP (India–China LAC border), and SSB (India–Nepal & India–Bhutan borders).",
        "explanation": "Unlike the Armed Forces under the Ministry of Defence, CAPFs operate under MHA; CRPF is India's largest CAPF and includes the specialised Rapid Action Force (RAF) and CoBRA units.",
        "is_current_affairs": False,
        "tags": ["defence", "capf", "internal-security"],
    },
    {
        "topic_id": "p1-def-paramil",
        "card_type": "mcq",
        "front": "Which oldest paramilitary force in India (raised in 1835 as Cachar Levy, known as 'Sentinels of the North East') functions under dual control — administrative control of MHA and operational control of the Indian Army?",
        "back": "Assam Rifles",
        "options": [
            "Border Security Force (BSF)",
            "Assam Rifles",
            "Sashastra Seema Bal (SSB)",
            "Indo-Tibetan Border Police (ITBP)",
        ],
        "correct_option_index": 1,
        "explanation": "Headquartered in Shillong, Assam Rifles guards the India–Myanmar border and conducts counter-insurgency in the North East, with Indian Army officers leading its operational command.",
        "is_current_affairs": False,
        "tags": ["defence", "paramilitary", "assam-rifles"],
    },
    {
        "topic_id": "p1-def-paramil",
        "card_type": "cloze",
        "front": "Raised in 1984 as India's federal counter-terrorism and anti-hijacking contingency force under MHA, the {{c1::National Security Guard (NSG)::Force}} commandos are famously known as '{{c2::Black Cats::Nickname}}'.",
        "back": "National Security Guard (NSG); Black Cats",
        "explanation": "Modeled on Germany's GSG-9 and Britain's SAS, the NSG comprises the Special Action Group (drawn from the Indian Army) and Special Ranger Group (drawn from CAPFs).",
        "is_current_affairs": False,
        "tags": ["defence", "nsg", "internal-security"],
    },
    {
        "topic_id": "p1-def-paramil",
        "card_type": "basic",
        "front": "Contrast the mandates and parent ministries of the Indian Coast Guard (ICG) and the National Investigation Agency (NIA).",
        "back": "Indian Coast Guard (established 1978, Ministry of Defence): maritime law enforcement, search & rescue, marine pollution control, and Exclusive Economic Zone protection; NIA (created under NIA Act 2008, Ministry of Home Affairs): India's federal counter-terrorism investigation agency.",
        "explanation": "NIA was established in the aftermath of the 2008 Mumbai terror attacks with concurrent jurisdiction to investigate scheduled terror offences across India without prior state consent.",
        "is_current_affairs": False,
        "tags": ["defence", "coast-guard", "nia"],
    },
    # =========================================================================
    # 19. p1-sci-physics (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-sci-physics",
        "card_type": "mcq",
        "front": "High-speed optical fibre communication, desert mirages, and the brilliance of cut diamonds all operate on which physical principle?",
        "back": "Total Internal Reflection (TIR)",
        "options": [
            "Diffraction of light",
            "Refraction alone",
            "Total Internal Reflection (TIR)",
            "Polarisation of light",
        ],
        "correct_option_index": 2,
        "explanation": "Total Internal Reflection occurs when light travels from an optically denser medium to a rarer medium at an angle of incidence greater than the critical angle, trapping rays cleanly inside optical fibres.",
        "is_current_affairs": False,
        "tags": ["science", "physics", "optics"],
    },
    {
        "topic_id": "p1-sci-physics",
        "card_type": "basic",
        "front": "Match daily-life uses of Concave vs Convex Mirrors and Concave vs Convex Lenses.",
        "back": "Concave mirror: dentist/shaving mirrors, vehicle headlights, solar cookers; Convex mirror: vehicle rear-view mirrors (always erect, diminished, wide field of view); Concave lens: corrects myopia (nearsightedness); Convex lens: corrects hypermetropia (farsightedness) and acts as a magnifying glass.",
        "explanation": "Remember: mirrors work by reflection while lenses work by refraction; power of a lens P = 1/f (in metres) is measured in dioptres (D), negative for concave and positive for convex.",
        "is_current_affairs": False,
        "tags": ["science", "physics", "optics"],
    },
    {
        "topic_id": "p1-sci-physics",
        "card_type": "cloze",
        "front": "Under {{c1::Ohm's Law::Electrical law}} (V = IR), electrical resistance is measured in SI units of {{c2::ohm (Ω)::Unit}}, while sound intensity level is expressed in decibels (dB) and frequency in hertz (Hz).",
        "back": "Ohm's Law; ohm (Ω)",
        "explanation": "Key SI units frequently tested in OPSC: Force = Newton (N), Energy/Work = Joule (J), Power = Watt (W), Pressure = Pascal (Pa), Electric Current = Ampere (A), Potential Difference = Volt (V).",
        "is_current_affairs": False,
        "tags": ["science", "physics", "si-units"],
    },
    {
        "topic_id": "p1-sci-physics",
        "card_type": "mcq",
        "front": "Which optical phenomenon explains why the clear daytime sky appears blue and the rising or setting sun appears reddish?",
        "back": "Rayleigh scattering of light",
        "options": [
            "Doppler effect",
            "Total internal reflection",
            "Dispersion of light",
            "Rayleigh scattering of light",
        ],
        "correct_option_index": 3,
        "explanation": "Air molecules scatter shorter wavelengths (blue/violet) far more strongly (inversely proportional to λ⁴) across the daytime sky; at sunrise/sunset, sunlight traverses a thicker atmosphere so blue scatters out, leaving red.",
        "is_current_affairs": False,
        "tags": ["science", "physics", "light"],
    },
    # =========================================================================
    # 20. p1-sci-chem (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-sci-chem",
        "card_type": "basic",
        "front": "State the chemical names and formulas of Baking Soda, Washing Soda, Bleaching Powder, and Plaster of Paris.",
        "back": "Baking Soda: Sodium bicarbonate (NaHCO₃); Washing Soda: Sodium carbonate decahydrate (Na₂CO₃·10H₂O); Bleaching Powder: Calcium oxychloride (CaOCl₂); Plaster of Paris: Calcium sulphate hemihydrate (CaSO₄·½H₂O).",
        "explanation": "Heating gypsum (CaSO₄·2H₂O) to 373 K yields Plaster of Paris; baking soda releases CO₂ when heated or mixed with mild edible acid, making dough spongy.",
        "is_current_affairs": False,
        "tags": ["science", "chemistry", "compounds"],
    },
    {
        "topic_id": "p1-sci-chem",
        "card_type": "mcq",
        "front": "Which option correctly gives the primary metallic composition of Brass, Bronze, and Solder?",
        "back": "Brass: Cu + Zn; Bronze: Cu + Sn; Solder: Pb + Sn",
        "options": [
            "Brass: Cu + Zn; Bronze: Cu + Sn; Solder: Pb + Sn",
            "Brass: Cu + Sn; Bronze: Cu + Zn; Solder: Fe + Cr",
            "Brass: Cu + Ni; Bronze: Cu + Al; Solder: Zn + Sn",
            "Brass: Fe + C; Bronze: Cu + Zn; Solder: Cu + Pb",
        ],
        "correct_option_index": 0,
        "explanation": "Brass is Copper + Zinc, Bronze is Copper + Tin, Solder is Lead + Tin (low melting point for electrical joints), and Stainless Steel is Iron + Chromium + Nickel (corrosion resistant).",
        "mnemonic_note": "BraZZ has Z (Zinc); BronZe takes Tin (Sn) instead!",
        "is_current_affairs": False,
        "tags": ["science", "chemistry", "alloys"],
    },
    {
        "topic_id": "p1-sci-chem",
        "card_type": "cloze",
        "front": "On the pH scale (0 to 14), acids have pH less than {{c1::7::Neutral pH}} and bases exceed it; industrially, the {{c2::Haber process::Industrial process}} synthesises ammonia (NH₃) from nitrogen and hydrogen over an iron catalyst.",
        "back": "7; Haber process",
        "explanation": "Human blood is slightly alkaline (pH ~7.35–7.45), whereas tooth enamel begins corroding when mouth pH drops below 5.5; the Haber–Bosch process underpins global nitrogen fertiliser production.",
        "is_current_affairs": False,
        "tags": ["science", "chemistry", "ph-scale"],
    },
    {
        "topic_id": "p1-sci-chem",
        "card_type": "basic",
        "front": "Distinguish Isotopes from Isobars with examples, and list the primary greenhouse gases.",
        "back": "Isotopes have the SAME atomic number (protons) but different mass numbers (e.g., ¹²C and ¹⁴C; Protium, Deuterium, Tritium). Isobars have the SAME mass number but different atomic numbers (e.g., ⁴⁰Ar and ⁴⁰Ca). Major greenhouse gases: Water vapour, CO₂, Methane (CH₄), Nitrous oxide (N₂O), and HFCs/CFCs.",
        "explanation": "Radioactive Carbon-14 (an isotope of carbon) is used in radiocarbon dating of archaeological fossils, while Cobalt-60 is used in cancer radiotherapy.",
        "is_current_affairs": False,
        "tags": ["science", "chemistry", "isotopes"],
    },
    # =========================================================================
    # 21. p1-sci-bio (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-sci-bio",
        "card_type": "mcq",
        "front": "Who discovered the ABO human blood group system, and which blood types serve as Universal Red-Cell Donor and Universal Red-Cell Recipient respectively?",
        "back": "Karl Landsteiner; O-negative (donor) and AB-positive (recipient)",
        "options": [
            "William Harvey; AB-positive and O-negative",
            "Karl Landsteiner; O-negative (donor) and AB-positive (recipient)",
            "Louis Pasteur; O-positive and AB-negative",
            "Robert Koch; O-negative and A-positive",
        ],
        "correct_option_index": 1,
        "explanation": "Karl Landsteiner discovered the ABO blood groups in 1900 (Nobel Prize 1930); O-negative RBCs lack A, B, and Rh antigens, minimising transfusion reactions, while AB-positive plasma lacks anti-A, anti-B, and anti-Rh antibodies.",
        "is_current_affairs": False,
        "tags": ["science", "biology", "blood-groups"],
    },
    {
        "topic_id": "p1-sci-bio",
        "card_type": "cloze",
        "front": "{{c1::Mitochondria::Cell organelle}} are known as the 'powerhouse of the cell' because they generate ATP during aerobic respiration, while {{c2::Insulin::Hormone}} secreted by the islets of Langerhans in the pancreas lowers blood glucose levels.",
        "back": "Mitochondria; Insulin",
        "explanation": "Insufficient insulin production or insulin resistance leads to Diabetes Mellitus; notably, mitochondria also possess their own circular DNA independent of the cell nucleus.",
        "is_current_affairs": False,
        "tags": ["science", "biology", "human-body"],
    },
    {
        "topic_id": "p1-sci-bio",
        "card_type": "basic",
        "front": "Match Malaria, Dengue, Tuberculosis (TB), and Cholera with their causative pathogens and modes of transmission.",
        "back": "Malaria: Plasmodium (protozoan) via female Anopheles mosquito; Dengue: Dengue virus via female Aedes aegypti mosquito; TB: Mycobacterium tuberculosis (bacterium) via airborne droplets (BCG vaccine); Cholera: Vibrio cholerae (bacterium) via contaminated water/food.",
        "explanation": "Distinguishing viral, bacterial, and protozoan pathogens alongside their exact mosquito vectors (Anopheles vs Aedes vs Culex for filariasis/Japanese encephalitis) is a high-frequency OPSC biology question.",
        "is_current_affairs": False,
        "tags": ["science", "biology", "diseases"],
    },
    {
        "topic_id": "p1-sci-bio",
        "card_type": "mcq",
        "front": "How many chromosomes are normally present in a human somatic (body) cell?",
        "back": "46 (23 pairs: 22 pairs of autosomes + 1 pair of sex chromosomes)",
        "options": [
            "23 single chromosomes",
            "44 (22 pairs)",
            "46 (23 pairs: 22 pairs of autosomes + 1 pair of sex chromosomes)",
            "48 (24 pairs)",
        ],
        "correct_option_index": 2,
        "explanation": "Human somatic cells are diploid (2n = 46), consisting of 22 pairs of autosomes plus XX in females or XY in males, whereas gametes (sperm/egg) are haploid with 23 chromosomes.",
        "is_current_affairs": False,
        "tags": ["science", "biology", "genetics"],
    },
    # =========================================================================
    # 22. p1-sci-space (5 cards — 2 Static + 3 Current Affairs)
    # =========================================================================
    {
        "topic_id": "p1-sci-space",
        "card_type": "cloze",
        "front": "The Indian Space Research Organisation (ISRO) was founded on {{c1::15 August 1969::Date}} under Dr. {{c2::Vikram Sarabhai::Founder}}, with its primary orbital launchport at Satish Dhawan Space Centre, Sriharikota (Andhra Pradesh).",
        "back": "15 August 1969; Vikram Sarabhai",
        "explanation": "Headquartered in Bengaluru, ISRO operates workhorse launch vehicles including PSLV (Polar Satellite Launch Vehicle) and heavy-lift LVM3 (used for Chandrayaan-3 and planned Gaganyaan human spaceflight).",
        "is_current_affairs": False,
        "tags": ["science", "space", "isro"],
    },
    {
        "topic_id": "p1-sci-space",
        "card_type": "mcq",
        "front": "Which date is observed every year as India's 'National Space Day' to mark Chandrayaan-3's soft landing near the Moon's south pole at 'Shiv Shakti Point'?",
        "back": "23 August",
        "options": [
            "15 August",
            "23 August",
            "14 July",
            "28 February",
        ],
        "correct_option_index": 1,
        "explanation": "On 23 August 2023, Chandrayaan-3's Vikram lander and Pragyan rover made India the fourth nation to soft-land on the Moon and the first to land near the lunar south polar region.",
        "is_current_affairs": False,
        "tags": ["science", "space", "chandrayaan-3"],
    },
    {
        "topic_id": "p1-sci-space",
        "card_type": "mcq",
        "front": "On 16 January 2025, which ISRO mission successfully docked two satellites (SDX01 Chaser and SDX02 Target) in orbit, making India the fourth nation globally to master space docking?",
        "back": "SpaDeX (Space Docking Experiment)",
        "options": [
            "Gaganyaan-1",
            "XPoSat",
            "NISAR",
            "SpaDeX (Space Docking Experiment)",
        ],
        "correct_option_index": 3,
        "explanation": "Launched aboard PSLV-C60, SpaDeX achieved autonomous orbital docking on 16 January 2025, placing India alongside the USA, Russia, and China — a critical milestone for Bharatiya Antariksh Station and Chandrayaan-4.",
        "is_current_affairs": True,
        "event_month": "2025-01",
        "tags": ["science", "space", "spadex", "current-affairs"],
    },
    {
        "topic_id": "p1-sci-space",
        "card_type": "cloze",
        "front": "On 6 January 2024, India's first dedicated solar observatory spacecraft, {{c1::Aditya-L1::Mission}}, entered a halo orbit around Sun–Earth {{c2::Lagrange Point 1 (L1)::Orbit point}}, about 1.5 million km from Earth.",
        "back": "Aditya-L1; Lagrange Point 1 (L1)",
        "explanation": "Orbiting L1 gives Aditya-L1 an uninterrupted view of the Sun without eclipses, enabling its 7 payloads (such as VELC and SUIT) to study the solar corona, photosphere, and space weather.",
        "is_current_affairs": True,
        "event_month": "2024-01",
        "tags": ["science", "space", "aditya-l1", "current-affairs"],
    },
    {
        "topic_id": "p1-sci-space",
        "card_type": "mcq",
        "front": "Which Indian Air Force officer became the first Indian astronaut to visit the International Space Station (ISS) as pilot of the Axiom-4 mission launched on 25 June 2025?",
        "back": "Group Captain Shubhanshu Shukla",
        "options": [
            "Group Captain Shubhanshu Shukla",
            "Group Captain Prasanth Balakrishnan Nair",
            "Wing Commander Rakesh Sharma",
            "Group Captain Ajit Krishnan",
        ],
        "correct_option_index": 0,
        "explanation": "Shubhanshu Shukla became the second Indian citizen in space (after Rakesh Sharma in 1984) and the first Indian aboard the ISS, gathering hands-on microgravity experience for India's Gaganyaan programme.",
        "is_current_affairs": True,
        "event_month": "2025-06",
        "tags": ["science", "space", "gaganyaan", "current-affairs"],
    },
    # =========================================================================
    # 23. p1-sci-inv (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-sci-inv",
        "card_type": "mcq",
        "front": "India celebrates National Science Day every year on 28 February to honour Sir C.V. Raman's 1928 discovery of which Nobel Prize-winning phenomenon?",
        "back": "The Raman Effect (inelastic scattering of light)",
        "options": [
            "Photoelectric Effect",
            "The Raman Effect (inelastic scattering of light)",
            "Thermionic Emission",
            "Superconductivity",
        ],
        "correct_option_index": 1,
        "explanation": "Sir C.V. Raman discovered the Raman Effect on 28 February 1928 and received the 1930 Nobel Prize in Physics — becoming the first Asian scientist to win a Nobel Prize in any branch of science.",
        "is_current_affairs": False,
        "tags": ["science", "inventions", "raman-effect"],
    },
    {
        "topic_id": "p1-sci-inv",
        "card_type": "basic",
        "front": "Match four landmark medical and physics breakthroughs with their discoverers: Penicillin, Smallpox Vaccination, X-rays, and Radioactivity.",
        "back": "Penicillin (1928): Alexander Fleming; Smallpox Vaccination (1796): Edward Jenner; X-rays (1895): Wilhelm Conrad Röntgen; Radioactivity (1896): Henri Becquerel (with Radium & Polonium discovered by Marie and Pierre Curie).",
        "explanation": "Fleming's accidental discovery of penicillin from Penicillium notatum launched the antibiotic era, while Jenner's cowpox inoculation founded modern immunology.",
        "is_current_affairs": False,
        "tags": ["science", "inventions", "discoveries"],
    },
    {
        "topic_id": "p1-sci-inv",
        "card_type": "cloze",
        "front": "The three fundamental subatomic particles were discovered by J.J. Thomson ({{c1::Electron::Particle 1}}, 1897), Ernest Rutherford / Eugen Goldstein ({{c2::Proton::Particle 2}}), and James Chadwick (Neutron, 1932).",
        "back": "Electron; Proton",
        "explanation": "Goldstein first observed anode (canal) rays in 1886, Rutherford identified the hydrogen nucleus/proton in 1919 and atomic nucleus in 1911, and Chadwick confirmed the neutral neutron in 1932.",
        "mnemonic_note": "PEN → T-R-C: Proton (Rutherford), Electron (Thomson), Neutron (Chadwick).",
        "is_current_affairs": False,
        "tags": ["science", "inventions", "atoms"],
    },
    {
        "topic_id": "p1-sci-inv",
        "card_type": "mcq",
        "front": "Who are respectively credited with inventing the practical telephone (1876) and long-distance wireless radio telegraphy?",
        "back": "Alexander Graham Bell and Guglielmo Marconi",
        "options": [
            "Thomas Edison and Nikola Tesla",
            "James Watt and Michael Faraday",
            "Alexander Graham Bell and Guglielmo Marconi",
            "John Logie Baird and Wright Brothers",
        ],
        "correct_option_index": 2,
        "explanation": "Bell patented the telephone in 1876 and Marconi pioneered practical long-distance radio transmission (1909 Physics Nobel); John Logie Baird demonstrated television and Faraday discovered electromagnetic induction.",
        "is_current_affairs": False,
        "tags": ["science", "inventions", "communications"],
    },
    # =========================================================================
    # 24. p1-env-eco (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-env-eco",
        "card_type": "mcq",
        "front": "According to Raymond Lindeman's 10% Law of ecological energy flow, what proportion of energy is typically transferred from one trophic level to the next?",
        "back": "Approximately 10%",
        "options": [
            "Approximately 1%",
            "Approximately 25%",
            "Approximately 50%",
            "Approximately 10%",
        ],
        "correct_option_index": 3,
        "explanation": "Nearly 90% of energy at each trophic level is lost as metabolic heat and life processes; this explains why terrestrial food chains rarely exceed 4–5 trophic levels and why energy pyramids are always upright.",
        "is_current_affairs": False,
        "tags": ["environment", "ecology", "food-chain"],
    },
    {
        "topic_id": "p1-env-eco",
        "card_type": "basic",
        "front": "Explain Ecotone, Edge Effect, and why the Pyramid of Energy is always upright unlike Pyramids of Numbers or Biomass.",
        "back": "Ecotone: transition zone between two adjacent biomes (e.g., mangroves, estuaries, grasslands); Edge Effect: higher species richness and population density in an ecotone than in neighbouring ecosystems; Pyramid of Energy is always upright because energy flows unidirectionally and decreases at every trophic step.",
        "explanation": "By contrast, a Pyramid of Numbers can be inverted (one tree supporting thousands of insects) and a Pyramid of Biomass can be inverted in aquatic ecosystems (rapidly reproducing phytoplankton supporting larger zooplankton/fish biomass).",
        "is_current_affairs": False,
        "tags": ["environment", "ecology", "pyramids"],
    },
    {
        "topic_id": "p1-env-eco",
        "card_type": "cloze",
        "front": "Symbiotic {{c1::Rhizobium::Bacteria}} bacteria in the root nodules of leguminous plants fix atmospheric nitrogen into soil nitrates, whereas excess nutrient runoff into lakes triggers algal blooms and oxygen depletion called {{c2::Eutrophication::Process}}.",
        "back": "Rhizobium; Eutrophication",
        "explanation": "Biological nitrogen fixation converts inert atmospheric N₂ into ammonia/nitrates usable by plants; cultural eutrophication from fertiliser/sewage runoff suffocates aquatic fish populations.",
        "is_current_affairs": False,
        "tags": ["environment", "ecology", "nitrogen-cycle"],
    },
    {
        "topic_id": "p1-env-eco",
        "card_type": "mcq",
        "front": "What does a high Biochemical Oxygen Demand (BOD) measurement in a river or pond indicate?",
        "back": "Heavy organic pollution causing depleted dissolved oxygen",
        "options": [
            "Heavy organic pollution causing depleted dissolved oxygen",
            "Pure drinking-grade water with rich oxygen",
            "Absence of all aquatic bacteria",
            "High salinity caused by seawater intrusion",
        ],
        "correct_option_index": 0,
        "explanation": "BOD measures the dissolved oxygen consumed by aerobic microorganisms to decompose organic waste in water; clean water has low BOD (< 5 mg/L), whereas sewage-polluted water has very high BOD.",
        "is_current_affairs": False,
        "tags": ["environment", "ecology", "water-pollution"],
    },
    # =========================================================================
    # 25. p1-env-bio (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-env-bio",
        "card_type": "basic",
        "front": "Name the four global Biodiversity Hotspots located wholly or partly in India, and the launch years of Project Tiger and Project Elephant.",
        "back": "Four Biodiversity Hotspots: The Himalaya, Indo-Burma, Western Ghats, and Sundaland (covering the Nicobar Islands). Project Tiger was launched in 1973 (at Jim Corbett National Park); Project Elephant was launched in 1992.",
        "explanation": "Biodiversity hotspots (coined by Norman Myers) must contain at least 1,500 endemic vascular plant species and have lost at least 70% of their original natural habitat.",
        "is_current_affairs": False,
        "tags": ["environment", "biodiversity", "hotspots"],
    },
    {
        "topic_id": "p1-env-bio",
        "card_type": "mcq",
        "front": "Which set correctly names all six Ramsar Wetlands of International Importance located in Odisha?",
        "back": "Chilika Lake, Bhitarkanika Mangroves, Satkosia Gorge, Hirakud Reservoir, Ansupa Lake, and Tampara Lake",
        "options": [
            "Chilika Lake, Bhitarkanika, Similipal, Hirakud, Kanjia, and Tampara",
            "Chilika Lake, Bhitarkanika Mangroves, Satkosia Gorge, Hirakud Reservoir, Ansupa Lake, and Tampara Lake",
            "Chilika Lake, Gahirmatha, Satkosia Gorge, Rengali, Ansupa Lake, and Pata Lake",
            "Chilika Lake, Bhitarkanika, Chandaka, Hirakud, Ansupa Lake, and Indravati",
        ],
        "correct_option_index": 1,
        "explanation": "Chilika (1981, India's first Ramsar site) and Bhitarkanika (2002) were joined in 2022 by Satkosia Gorge, Tampara Lake (Ganjam), Hirakud Reservoir, and Ansupa Lake (Cuttack), bringing Odisha's total to six.",
        "is_current_affairs": False,
        "tags": ["environment", "ramsar", "odisha"],
    },
    {
        "topic_id": "p1-env-bio",
        "card_type": "cloze",
        "front": "The {{c1::IUCN Red List::Global register}} evaluates the global extinction risk of species (from Least Concern to Critically Endangered), while {{c2::Keibul Lamjao National Park::Floating park}} on Manipur's Loktak Lake is the world's only floating national park.",
        "back": "IUCN Red List; Keibul Lamjao National Park",
        "explanation": "Keibul Lamjao rests on floating biomass mats called 'phumdis' and is the last natural habitat of the endangered Sangai (Manipur brow-antlered or dancing deer).",
        "is_current_affairs": False,
        "tags": ["environment", "biodiversity", "national-parks"],
    },
    {
        "topic_id": "p1-env-bio",
        "card_type": "basic",
        "front": "Match three renowned Indian National Parks with their state and flagship species: Kaziranga, Gir, and Dachigam.",
        "back": "Kaziranga (Assam, UNESCO World Heritage Site): Great Indian One-Horned Rhinoceros; Gir (Gujarat): Asiatic Lion (only wild habitat); Dachigam (Jammu & Kashmir): Hangul (Kashmir Stag).",
        "explanation": "Also remember Jim Corbett (Uttarakhand, 1936 — India's first National Park, formerly Hailey National Park) and Sundarbans (West Bengal — world's largest mangrove forest and Royal Bengal Tiger habitat).",
        "is_current_affairs": False,
        "tags": ["environment", "national-parks", "wildlife"],
    },
    # =========================================================================
    # 26. p1-env-climate (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-env-climate",
        "card_type": "mcq",
        "front": "Which landmark 1987 international environmental treaty successfully phased out ozone-depleting substances (ODSs) such as chlorofluorocarbons (CFCs)?",
        "back": "Montreal Protocol",
        "options": [
            "Kyoto Protocol",
            "Basel Convention",
            "Montreal Protocol",
            "Stockholm Convention",
        ],
        "correct_option_index": 2,
        "explanation": "Adopted on 16 September 1987 (celebrated as World Ozone Day) under the Vienna Convention, the Montreal Protocol is universally ratified; its 2016 Kigali Amendment phases down climate-warming HFCs.",
        "is_current_affairs": False,
        "tags": ["environment", "climate", "ozone"],
    },
    {
        "topic_id": "p1-env-climate",
        "card_type": "basic",
        "front": "Compare the Kyoto Protocol (1997) and the Paris Agreement (2015) adopted under the UNFCCC.",
        "back": "Kyoto Protocol (1997, enforced 2005): imposed legally binding GHG reduction targets ONLY on developed (Annex-I) countries under CBDR; Paris Agreement (2015, COP21): universal framework where ALL nations submit Nationally Determined Contributions (NDCs) to hold warming well below 2°C and pursue 1.5°C.",
        "explanation": "India's Panchamrit climate pledges include reaching 500 GW non-fossil electricity capacity by 2030 and achieving Net-Zero emissions by 2070.",
        "is_current_affairs": False,
        "tags": ["environment", "climate", "paris-agreement"],
    },
    {
        "topic_id": "p1-env-climate",
        "card_type": "cloze",
        "front": "Opened for signature at the 1992 Rio Earth Summit, the {{c1::Convention on Biological Diversity (CBD)::Treaty 1}} promotes biodiversity conservation and equitable benefit-sharing, while {{c2::CITES::Treaty 2}} regulates international trade in endangered wild fauna and flora.",
        "back": "Convention on Biological Diversity (CBD); CITES",
        "explanation": "The 1992 Rio Earth Summit produced three 'Rio Conventions' — UNFCCC (climate), CBD (biodiversity), and UNCCD (desertification); CITES (Washington Convention, 1973) protects threatened wildlife from illegal trade.",
        "is_current_affairs": False,
        "tags": ["environment", "conventions", "cbd"],
    },
    {
        "topic_id": "p1-env-climate",
        "card_type": "mcq",
        "front": "Which pair of air pollutants react with atmospheric moisture to produce Acid Rain, and which fine particulate pollutant (≤ 2.5 µm) poses the highest respiratory risk in India's AQI?",
        "back": "Sulphur dioxide (SO₂) and Nitrogen oxides (NOₓ); PM2.5",
        "options": [
            "Carbon monoxide (CO) and Methane (CH₄); PM10",
            "Ozone (O₃) and Ammonia (NH₃); Lead",
            "Carbon dioxide (CO₂) and Argon; PM10",
            "Sulphur dioxide (SO₂) and Nitrogen oxides (NOₓ); PM2.5",
        ],
        "correct_option_index": 3,
        "explanation": "SO₂ and NOₓ form sulphuric and nitric acids (lowering rainwater pH below 5.6, damaging soil and monuments like the Taj Mahal); India's National AQI tracks 8 pollutants — PM10, PM2.5, NO₂, SO₂, CO, O₃, NH₃, and Pb.",
        "is_current_affairs": False,
        "tags": ["environment", "pollution", "aqi"],
    },
    # =========================================================================
    # 27. p1-env-disaster (4 static cards)
    # =========================================================================
    {
        "topic_id": "p1-env-disaster",
        "card_type": "cloze",
        "front": "Enacted after the 2004 Indian Ocean Tsunami, the {{c1::Disaster Management Act, 2005::Statute}} established the National Disaster Management Authority (NDMA) chaired ex-officio by the {{c2::Prime Minister::Chairperson}} and constituted the NDRF.",
        "back": "Disaster Management Act, 2005; Prime Minister",
        "explanation": "The Act sets up a three-tier institutional hierarchy: NDMA (chaired by PM), State DMAs (chaired by Chief Ministers), and District DMAs (chaired by District Collectors/Magistrates).",
        "is_current_affairs": False,
        "tags": ["environment", "disaster", "ndma"],
    },
    {
        "topic_id": "p1-env-disaster",
        "card_type": "mcq",
        "front": "Established on 28 December 1999 in the wake of the 1999 Super Cyclone, which agency became India's first specialised State Disaster Management Authority?",
        "back": "Odisha State Disaster Management Authority (OSDMA)",
        "options": [
            "Odisha State Disaster Management Authority (OSDMA)",
            "Gujarat State Disaster Management Authority (GSDMA)",
            "National Disaster Response Force (NDRF)",
            "Tamil Nadu Coastal Disaster Authority",
        ],
        "correct_option_index": 0,
        "explanation": "OSDMA pioneered community cyclone shelters, early-warning dissemination, and Odisha Disaster Rapid Action Force (ODRAF), helping Odisha achieve near-zero casualty evacuations during cyclones Phailin (2013), Fani (2019), and Dana (2024).",
        "is_current_affairs": False,
        "tags": ["environment", "disaster", "osdma", "odisha"],
    },
    {
        "topic_id": "p1-env-disaster",
        "card_type": "basic",
        "front": "Distinguish the Richter / Moment Magnitude Scale from the Modified Mercalli Scale in earthquake measurement.",
        "back": "Richter / Moment Magnitude Scale measures the quantitative seismic ENERGY (magnitude) released at an earthquake's focus on a logarithmic scale (each whole-number step ≈ 31.6× more energy); Modified Mercalli Scale (Roman numerals I–XII) measures observed surface INTENSITY and structural damage.",
        "explanation": "An earthquake has a single magnitude value recorded on a seismograph, whereas its Mercalli intensity varies with distance from the epicentre and local building quality.",
        "is_current_affairs": False,
        "tags": ["environment", "disaster", "earthquakes"],
    },
    {
        "topic_id": "p1-env-disaster",
        "card_type": "mcq",
        "front": "How are tropical cyclones in the North Indian Ocean (Bay of Bengal and Arabian Sea) officially named?",
        "back": "Sequentially from a rotating pre-approved list contributed by 13 WMO/ESCAP member nations, coordinated by IMD New Delhi",
        "options": [
            "Alphabetically using names proposed solely by the United Nations",
            "Sequentially from a rotating pre-approved list contributed by 13 WMO/ESCAP member nations, coordinated by IMD New Delhi",
            "After the first coastal district affected by landfall",
            "Using alternating Greek letters assigned by the Indian Navy",
        ],
        "correct_option_index": 1,
        "explanation": "IMD New Delhi acts as the Regional Specialised Meteorological Centre (RSMC) for the North Indian Ocean; the 13 member states (including India, Bangladesh, Oman, Qatar, Sri Lanka, Thailand, etc.) contribute neutral, non-repeating cyclone names.",
        "is_current_affairs": False,
        "tags": ["environment", "disaster", "cyclones"],
    },
]


PYQS: list[dict] = [
    # =========================================================================
    # 1. p1-ca-national (3 PYQs — 2024)
    # =========================================================================
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-national",
        "question_text": "Which set of five languages was granted Classical Language status by the Union Cabinet in October 2024, raising India's total number of Classical Languages to eleven?",
        "options": [
            "Marathi, Pali, Prakrit, Assamese, and Bengali",
            "Marathi, Gujarati, Punjabi, Assamese, and Bengali",
            "Pali, Prakrit, Bhojpuri, Maithili, and Bengali",
            "Marathi, Konkani, Manipuri, Assamese, and Pali",
        ],
        "correct_option_index": 0,
        "explanation": "On 3 October 2024, the Union Cabinet approved Classical Language status for Marathi, Pali, Prakrit, Assamese, and Bengali, joining Tamil, Sanskrit, Telugu, Kannada, Malayalam, and Odia.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-national",
        "question_text": "Who succeeded Shaktikanta Das as the 26th Governor of the Reserve Bank of India (RBI) in December 2024?",
        "options": [
            "T.V. Somanathan",
            "Sanjay Malhotra",
            "Ajay Bhushan Pandey",
            "Subhash Chandra Garg",
        ],
        "correct_option_index": 1,
        "explanation": "Former Union Revenue Secretary Sanjay Malhotra assumed charge as the 26th Governor of the Reserve Bank of India on 11 December 2024.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-national",
        "question_text": "Which agricultural scientist, widely hailed as the 'Father of India's Green Revolution', was posthumously honoured with the Bharat Ratna in 2024?",
        "options": [
            "Dr. Verghese Kurien",
            "Dr. Norman Borlaug",
            "Dr. M.S. Swaminathan",
            "Dr. Homi J. Bhabha",
        ],
        "correct_option_index": 2,
        "explanation": "Dr. M.S. Swaminathan received the Bharat Ratna in 2024 alongside Karpoori Thakur, L.K. Advani, P.V. Narasimha Rao, and Chaudhary Charan Singh.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 2. p1-ca-intl (2 PYQs — 2024)
    # =========================================================================
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-intl",
        "question_text": "Which city hosted the 29th United Nations Climate Change Conference (COP29) in November 2024?",
        "options": [
            "Dubai",
            "Belém",
            "Rio de Janeiro",
            "Baku",
        ],
        "correct_option_index": 3,
        "explanation": "COP29 took place in Baku, Azerbaijan in November 2024 and adopted the New Collective Quantified Goal (NCQG) of $300 billion annually by 2035 for developing nations.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-intl",
        "question_text": "The 2024 Nobel Peace Prize was awarded to Nihon Hidankyo, an organisation representing survivors from which country?",
        "options": [
            "Japan",
            "South Korea",
            "Vietnam",
            "Ukraine",
        ],
        "correct_option_index": 0,
        "explanation": "Nihon Hidankyo is the Japan Confederation of A- and H-Bomb Sufferers Organizations (Hibakusha), honoured in October 2024 for its tireless witness testimony against nuclear weapons.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 3. p1-ca-odisha (3 PYQs — 2024)
    # =========================================================================
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-odisha",
        "question_text": "Who was elected as the Speaker of the 17th Odisha Legislative Assembly in June 2024?",
        "options": [
            "Pravati Parida",
            "Surama Padhy",
            "Pramila Mallik",
            "Bikram Keshari Arukha",
        ],
        "correct_option_index": 1,
        "explanation": "Surama Padhy, MLA from Ranpur constituency, was elected unopposed as Speaker of the 17th Odisha Legislative Assembly on 20 June 2024.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-odisha",
        "question_text": "Which indigenous aromatic black rice variety of Odisha, affectionately known as the 'Prince of Rice', received a Geographical Indication (GI) tag in January 2024?",
        "options": [
            "Kandhamal Black Rice",
            "Mayurbhanj Gobindobhog",
            "Koraput Kala Jeera Rice",
            "Bargarh Basmati",
        ],
        "correct_option_index": 2,
        "explanation": "Cultivated for centuries by tribal farmers of Koraput district, Koraput Kala Jeera Rice received its GI tag in January 2024 alongside Similipal Kai Chutney, Kapdaganda Shawl, and Lanjia Saora Painting.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-odisha",
        "question_text": "Who were sworn in as the two Deputy Chief Ministers of Odisha alongside Chief Minister Mohan Charan Majhi on 12 June 2024?",
        "options": [
            "Suresh Pujari and Rabi Narayan Naik",
            "Dharmendra Pradhan and Aparajita Sarangi",
            "Prithiviraj Harichandan and Mukesh Mahaling",
            "Kanak Vardhan Singh Deo and Pravati Parida",
        ],
        "correct_option_index": 3,
        "explanation": "Kanak Vardhan Singh Deo and Pravati Parida took oath as Deputy Chief Ministers of Odisha on 12 June 2024 in Bhubaneswar under 15th Chief Minister Mohan Charan Majhi.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 4. p1-ca-sports (2 PYQs — 2024)
    # =========================================================================
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-sports",
        "question_text": "At the Paris 2024 Summer Olympics, which Indian athlete won India's sole silver medal?",
        "options": [
            "Neeraj Chopra",
            "Manu Bhaker",
            "Aman Sehrawat",
            "Swapnil Kusale",
        ],
        "correct_option_index": 0,
        "explanation": "Neeraj Chopra clinched silver in Men's Javelin Throw at the Paris 2024 Olympics; India's other five medals were bronzes (Manu Bhaker individual & mixed team, Swapnil Kusale, Aman Sehrawat, and Men's Hockey).",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-sports",
        "question_text": "By winning the FIDE World Chess Championship in Singapore in December 2024, D. Gukesh became the second Indian World Chess Champion after which legend?",
        "options": [
            "Pentala Harikrishna",
            "Viswanathan Anand",
            "Koneru Humpy",
            "Krishnan Sasikiran",
        ],
        "correct_option_index": 1,
        "explanation": "At 18 years old, D. Gukesh defeated China's Ding Liren in December 2024 to become the youngest undisputed World Chess Champion in history and the second Indian champion after five-time winner Viswanathan Anand.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 5. p1-ca-schemes (2 PYQs — 2024)
    # =========================================================================
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-schemes",
        "question_text": "What is the primary household benefit targeted under the PM Surya Ghar: Muft Bijli Yojana launched in February 2024?",
        "options": [
            "Free LPG cylinders for BPL families",
            "Subsidised electric two-wheelers for students",
            "Up to 300 units of free electricity per month via rooftop solar for 1 crore households",
            "Free agricultural solar pumps for small farmers",
        ],
        "correct_option_index": 2,
        "explanation": "PM Surya Ghar: Muft Bijli Yojana incentivises residential rooftop solar adoption with central subsidies and affordable loans to provide up to 300 units of free electricity per month to 1 crore households.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2024,
        "paper_code": "paper_1",
        "subject": "Current National & International Events",
        "topic_id": "p1-ca-schemes",
        "question_text": "According to the India State of Forest Report (ISFR) 2023 released in December 2024, which Indian state has the largest forest cover area-wise?",
        "options": [
            "Arunachal Pradesh",
            "Chhattisgarh",
            "Odisha",
            "Madhya Pradesh",
        ],
        "correct_option_index": 3,
        "explanation": "ISFR 2023 ranks Madhya Pradesh first in total forest cover by area, followed by Arunachal Pradesh and Chhattisgarh, while combined national forest and tree cover reached 25.17%.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 6. p1-odisha-ancient (2 PYQs — 2019, 2022)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-ancient",
        "question_text": "The famous Hathigumpha inscription at Udayagiri hills near Bhubaneswar provides a detailed record of the reign of which Kalinga king?",
        "options": [
            "Emperor Kharavela",
            "King Ashoka",
            "Narasimhadeva I",
            "Kapilendra Deva",
        ],
        "correct_option_index": 0,
        "explanation": "Inscribed in Prakrit using Brahmi script during the 1st century BCE, the Hathigumpha inscription records the military exploits, Jain patronage, and welfare works of Mahameghavahana Emperor Kharavela.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-ancient",
        "question_text": "Who was the last independent Hindu ruler of Odisha before the kingdom fell to the Afghan Sultanate of Bengal in 1568 CE?",
        "options": [
            "Prataparudra Deva",
            "Mukunda Deva",
            "Govinda Vidyadhara",
            "Purushottama Deva",
        ],
        "correct_option_index": 1,
        "explanation": "Chalukya ruler Mukunda Deva (r. 1559–1568 CE) was defeated and slain in 1568 CE during the invasion by Bengal Sultan Sulaiman Karrani's forces, ending medieval Odisha's independent Hindu monarchy.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 7. p1-odisha-culture (2 PYQs — 2021, 2023)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-culture",
        "question_text": "Dhanu Jatra, acclaimed as the world's largest open-air theatrical festival depicting episodes from the life of Lord Krishna and King Kansa, is celebrated annually in which Odisha district?",
        "options": [
            "Puri",
            "Cuttack",
            "Bargarh",
            "Sambalpur",
        ],
        "correct_option_index": 2,
        "explanation": "Held for 11 days in Bargarh town (western Odisha), Dhanu Jatra transforms the entire town into Mathura and nearby Ambapali across the Jeera River into Gopapura.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-culture",
        "question_text": "In Kalinga temple architecture, which temple order is characterised by a rectangular barrel-vaulted roof typically associated with Shakti shrines such as Vaital Deula in Bhubaneswar?",
        "options": [
            "Rekha Deula",
            "Pidha Deula",
            "Dravida Vimana",
            "Khakhara Deula",
        ],
        "correct_option_index": 3,
        "explanation": "Kalinga temples feature three main orders: Rekha Deula (curvilinear tall sanctum), Pidha Deula (pyramidal stepped roof hall), and Khakhara Deula (oblong barrel-vaulted Shakti shrine like Vaital Deula).",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 8. p1-odisha-lit (2 PYQs — 2019, 2023)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-lit",
        "question_text": "Who authored the classic Odia social-realist novel 'Chha Mana Atha Guntha' (Six Acres and a Third)?",
        "options": [
            "Fakir Mohan Senapati",
            "Radhanath Ray",
            "Gangadhar Meher",
            "Gopinath Mohanty",
        ],
        "correct_option_index": 0,
        "explanation": "Fakir Mohan Senapati ('Vyasakabi'), pioneer of modern Odia prose and short stories, wrote 'Chha Mana Atha Guntha' exposing feudal land grabbing and colonial hypocrisy in 19th-century Odisha.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-lit",
        "question_text": "Who was the first Odia writer to be honoured with the Jnanpith Award in 1973?",
        "options": [
            "Sitakant Mahapatra",
            "Gopinath Mohanty",
            "Sachidananda Routray",
            "Pratibha Ray",
        ],
        "correct_option_index": 1,
        "explanation": "Gopinath Mohanty won the 1973 Jnanpith Award for his epic novel 'Mati Matala'; he was later followed by Sachidananda Routray (1986), Sitakant Mahapatra (1993), and Pratibha Ray (2011).",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 9. p1-odisha-tribes (2 PYQs — 2021, 2022)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-tribes",
        "question_text": "How many Particularly Vulnerable Tribal Groups (PVTGs) are officially recognised in Odisha — the highest among all Indian states?",
        "options": [
            "7",
            "9",
            "13",
            "18",
        ],
        "correct_option_index": 2,
        "explanation": "Out of India's 75 recognised PVTGs, Odisha has the highest share with 13 PVTGs (including Bonda, Dongria Kondh, Juang, Lanjia Saora, and Mankidia) alongside 62 Scheduled Tribes.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-tribes",
        "question_text": "The GI-tagged organic Kotpad handloom fabric, traditionally dyed with Indian madder (Aal) root, originates from which district of Odisha?",
        "options": [
            "Sambalpur",
            "Mayurbhanj",
            "Bargarh",
            "Koraput",
        ],
        "correct_option_index": 3,
        "explanation": "Kotpad handloom of Koraput district, woven by the Mirgan community for local tribal wear, was Odisha's first product to receive a Geographical Indication (GI) tag in 2005.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 10. p1-odisha-econ (2 PYQs — 2019, 2022)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-econ",
        "question_text": "Rourkela Steel Plant in Odisha was established in the late 1950s with technical collaboration from which country?",
        "options": [
            "West Germany",
            "United Kingdom",
            "Soviet Union",
            "France",
        ],
        "correct_option_index": 0,
        "explanation": "Commissioned in 1959 under the Second Five-Year Plan, Rourkela Steel Plant (Sundargarh district) was built in partnership with West German firms Krupp and Demag.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-econ",
        "question_text": "Sukinda Valley in Odisha's Jajpur district is famous across India for holding the largest reserves of which mineral?",
        "options": [
            "Bauxite",
            "Chromite",
            "Coal",
            "Limestone",
        ],
        "correct_option_index": 1,
        "explanation": "Sukinda Valley contains over 95% of India's chromite reserves, making Odisha the country's dominant producer of chromite essential for stainless steel and ferro-chrome industries.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 11. p1-odisha-schemes (2 PYQs — 2021, 2023)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-schemes",
        "question_text": "In which year did the Government of Odisha launch the flagship Odisha Millet Mission (Special Programme for Promotion of Millets in Tribal Areas)?",
        "options": [
            "2014",
            "2015",
            "2017",
            "2020",
        ],
        "correct_option_index": 2,
        "explanation": "Launched in 2017 (later expanded as Shree Anna Abhiyan), the Odisha Millet Mission revived ragi cultivation, MSP procurement, and millet-based nutrition through Women SHGs.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Odisha History, Culture, Economy & Schemes",
        "topic_id": "p1-odisha-schemes",
        "question_text": "Under Odisha's state-backed universal health assurance architecture (Gopabandhu Jan Arogya Yojana / BSKY framework), what enhanced annual cashless hospital coverage is provided specifically for women members of eligible families?",
        "options": [
            "₹2 lakh per year",
            "₹3 lakh per year",
            "₹5 lakh per year",
            "Up to ₹10 lakh per year (₹5 lakh base + ₹5 lakh additional for women)",
        ],
        "correct_option_index": 3,
        "explanation": "Eligible families receive ₹5 lakh annual cashless hospital cover with an exclusive additional ₹5 lakh top-up for female family members, raising women's protection to ₹10 lakh per year.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 12. p1-econ-basics (2 PYQs — 2019, 2022)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Indian Economy",
        "topic_id": "p1-econ-basics",
        "question_text": "Which measure is classically defined as National Income in standard Indian macroeconomic accounting?",
        "options": [
            "Net National Product (NNP) at Factor Cost",
            "Gross Domestic Product (GDP) at Market Price",
            "Gross National Product (GNP) at Market Price",
            "Net Domestic Product (NDP) at Market Price",
        ],
        "correct_option_index": 0,
        "explanation": "National Income equals NNP at Factor Cost, obtained by deducting depreciation from GNP and removing net indirect taxes (Indirect Taxes − Subsidies).",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Indian Economy",
        "topic_id": "p1-econ-basics",
        "question_text": "The Lorenz Curve and Gini Coefficient are economic tools primarily used to measure which indicator?",
        "options": [
            "Consumer price inflation",
            "Income or wealth inequality",
            "Balance of payments deficit",
            "Marginal propensity to consume",
        ],
        "correct_option_index": 1,
        "explanation": "The Lorenz Curve plots cumulative income distribution against cumulative population; the Gini Coefficient ranges from 0 (absolute equality) to 1 (complete inequality).",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 13. p1-econ-banking (2 PYQs — 2021, 2023)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Indian Economy",
        "topic_id": "p1-econ-banking",
        "question_text": "On which date was the Reserve Bank of India (RBI) nationalised by the Government of India?",
        "options": [
            "1 April 1935",
            "15 August 1947",
            "1 January 1949",
            "19 July 1969",
        ],
        "correct_option_index": 2,
        "explanation": "Established as a shareholders' bank on 1 April 1935, the RBI was nationalised on 1 January 1949 under the Reserve Bank (Transfer to Public Ownership) Act, 1948; 19 July 1969 was the nationalisation of 14 major commercial banks.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Indian Economy",
        "topic_id": "p1-econ-banking",
        "question_text": "Which monetary instrument represents the mandatory percentage of Net Demand and Time Liabilities (NDTL) that scheduled commercial banks must maintain purely in CASH with the RBI?",
        "options": [
            "Statutory Liquidity Ratio (SLR)",
            "Repo Rate",
            "Marginal Standing Facility (MSF)",
            "Cash Reserve Ratio (CRR)",
        ],
        "correct_option_index": 3,
        "explanation": "Banks must deposit CRR in cash with the RBI (earning no interest), whereas SLR is held by banks themselves in cash, gold, or approved government securities.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 14. p1-econ-fiscal (2 PYQs — 2019, 2022)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Indian Economy",
        "topic_id": "p1-econ-fiscal",
        "question_text": "In the Union Budget, Primary Deficit is calculated by subtracting which item from the Fiscal Deficit?",
        "options": [
            "Interest payments",
            "Capital expenditure",
            "Subsidies",
            "Direct tax receipts",
        ],
        "correct_option_index": 0,
        "explanation": "Primary Deficit = Fiscal Deficit − Interest Payments, indicating how much the government needs to borrow solely for current-year operations excluding past debt interest.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Indian Economy",
        "topic_id": "p1-econ-fiscal",
        "question_text": "Which Constitutional Article provides for the establishment of the Goods and Services Tax (GST) Council chaired by the Union Finance Minister?",
        "options": [
            "Article 265",
            "Article 279A",
            "Article 280",
            "Article 301",
        ],
        "correct_option_index": 1,
        "explanation": "Inserted by the 101st Constitutional Amendment Act (2016), Article 279A established the federal GST Council comprising the Union Finance Minister and State Finance Ministers.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 15. p1-econ-planning (2 PYQs — 2021, 2023)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Indian Economy",
        "topic_id": "p1-econ-planning",
        "question_text": "India's Second Five-Year Plan (1956–1961), which emphasised rapid heavy industrialisation and public-sector steel plants, was based on which economic model?",
        "options": [
            "Harrod–Domar model",
            "Gadgil Formula",
            "P.C. Mahalanobis model",
            "Lewis Dual-Sector model",
        ],
        "correct_option_index": 2,
        "explanation": "Statistician Prof. Prasanta Chandra Mahalanobis designed the four-sector capital-goods growth model for the Second Five-Year Plan, whereas the First Plan followed the Harrod–Domar model.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Indian Economy",
        "topic_id": "p1-econ-planning",
        "question_text": "Under the Pradhan Mantri Kisan Samman Nidhi (PM-KISAN) scheme, what annual direct financial assistance is transferred to eligible landholding farmer families?",
        "options": [
            "₹3,000 in two instalments",
            "₹5,000 in two instalments",
            "₹12,000 in four instalments",
            "₹6,000 in three equal instalments of ₹2,000",
        ],
        "correct_option_index": 3,
        "explanation": "Launched in February 2019 as a 100% centrally funded scheme, PM-KISAN credits ₹6,000 per year directly into farmers' Aadhaar-seeded bank accounts in three four-monthly instalments of ₹2,000.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 16. p1-def-ranks (2 PYQs — 2019, 2022)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Defence & Armed Forces",
        "topic_id": "p1-def-ranks",
        "question_text": "Which rank in the Indian Air Force is equivalent to the rank of 'Colonel' in the Indian Army and 'Captain' in the Indian Navy?",
        "options": [
            "Group Captain",
            "Wing Commander",
            "Air Commodore",
            "Squadron Leader",
        ],
        "correct_option_index": 0,
        "explanation": "In Indian Armed Forces rank equivalence, Army Colonel = Navy Captain = Air Force Group Captain; Wing Commander corresponds to Lieutenant Colonel and Commander.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Defence & Armed Forces",
        "topic_id": "p1-def-ranks",
        "question_text": "Which was established in 2001 as India's first integrated tri-service theatre command comprising Army, Navy, and Air Force assets?",
        "options": [
            "Eastern Command",
            "Andaman and Nicobar Command",
            "Western Naval Command",
            "South Western Air Command",
        ],
        "correct_option_index": 1,
        "explanation": "Headquartered at Sri Vijaya Puram (Port Blair), the Andaman and Nicobar Command safeguards India's strategic maritime interests near the Malacca Strait.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 17. p1-def-tech (2 PYQs — 2021, 2023)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Defence & Armed Forces",
        "topic_id": "p1-def-tech",
        "question_text": "The BrahMos supersonic cruise missile has been jointly developed by India's DRDO in partnership with which country?",
        "options": [
            "France",
            "Israel",
            "Russia",
            "United States",
        ],
        "correct_option_index": 2,
        "explanation": "Developed jointly by India's DRDO and Russia's NPO Mashinostroyenia, BrahMos combines the names of the Brahmaputra and Moskva rivers and flies at ~Mach 2.8–3.0.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Defence & Armed Forces",
        "topic_id": "p1-def-tech",
        "question_text": "Which coastal missile testing range in Odisha's Balasore district is used by DRDO to test surface-to-air missiles, cruise missiles, and rocket systems?",
        "options": [
            "Thumba Equatorial Launching Station",
            "Pokhran Test Range",
            "Satish Dhawan Space Centre",
            "Integrated Test Range (ITR), Chandipur",
        ],
        "correct_option_index": 3,
        "explanation": "ITR Chandipur (Balasore district) and the nearby Dr. A.P.J. Abdul Kalam Island (Bhadrak district) together form India's premier defence missile testing corridor on the Odisha coast.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 18. p1-def-paramil (2 PYQs — 2019, 2023)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Defence & Armed Forces",
        "topic_id": "p1-def-paramil",
        "question_text": "Which Central Armed Police Force (CAPF) is primarily entrusted with guarding India's international borders with Nepal and Bhutan?",
        "options": [
            "Sashastra Seema Bal (SSB)",
            "Border Security Force (BSF)",
            "Indo-Tibetan Border Police (ITBP)",
            "Central Industrial Security Force (CISF)",
        ],
        "correct_option_index": 0,
        "explanation": "Under MHA's 'One Border, One Force' principle, SSB guards the Indo-Nepal and Indo-Bhutan borders, BSF guards Indo-Pakistan and Indo-Bangladesh borders, and ITBP guards the India-China LAC.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Defence & Armed Forces",
        "topic_id": "p1-def-paramil",
        "question_text": "Which Indian paramilitary force is famously known as 'Sentinels of the North East' and works under the administrative control of MHA and operational control of the Indian Army?",
        "options": [
            "Central Reserve Police Force (CRPF)",
            "Assam Rifles",
            "National Security Guard (NSG)",
            "Indian Coast Guard",
        ],
        "correct_option_index": 1,
        "explanation": "Raised in 1835 as the Cachar Levy, Assam Rifles is India's oldest paramilitary force and protects the Indo-Myanmar border while maintaining peace in the northeastern states.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 19. p1-sci-physics (2 PYQs — 2019, 2022)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-physics",
        "question_text": "Which type of mirror is fitted as a side rear-view mirror in motor vehicles to give drivers an erect and wide field of view?",
        "options": [
            "Plane mirror",
            "Concave mirror",
            "Convex mirror",
            "Parabolic mirror",
        ],
        "correct_option_index": 2,
        "explanation": "A convex mirror always forms a virtual, erect, and diminished image regardless of object distance, providing a wider field of view than plane or concave mirrors.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-physics",
        "question_text": "Optical fibres used in high-speed broadband networks transmit light signals over long distances based on which optical phenomenon?",
        "options": [
            "Dispersion",
            "Interference",
            "Diffraction",
            "Total Internal Reflection",
        ],
        "correct_option_index": 3,
        "explanation": "Light rays entering an optical fibre strike the core-cladding boundary above the critical angle and undergo repeated Total Internal Reflection with minimal signal loss.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 20. p1-sci-chem (2 PYQs — 2021, 2022)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-chem",
        "question_text": "What is the chemical name and formula of common Baking Soda used in cooking and antacids?",
        "options": [
            "Sodium bicarbonate (NaHCO₃)",
            "Sodium carbonate (Na₂CO₃)",
            "Calcium oxychloride (CaOCl₂)",
            "Sodium hydroxide (NaOH)",
        ],
        "correct_option_index": 0,
        "explanation": "Baking soda is Sodium hydrogen carbonate / Sodium bicarbonate (NaHCO₃), whereas Na₂CO₃·10H₂O is washing soda and CaOCl₂ is bleaching powder.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-chem",
        "question_text": "Bronze, widely used for statues, medals, and bearings, is primarily an alloy of which two metals?",
        "options": [
            "Copper and Zinc",
            "Copper and Tin",
            "Lead and Tin",
            "Iron and Chromium",
        ],
        "correct_option_index": 1,
        "explanation": "Bronze is an alloy of Copper (Cu) and Tin (Sn), whereas Brass is Copper and Zinc (Zn), Solder is Lead and Tin, and Stainless Steel alloys Iron with Chromium and Nickel.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 21. p1-sci-bio (2 PYQs — 2019, 2023)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-bio",
        "question_text": "Which hormone secreted by the pancreas regulates blood sugar levels, and whose deficiency leads to Diabetes Mellitus?",
        "options": [
            "Thyroxine",
            "Adrenaline",
            "Insulin",
            "Estrogen",
        ],
        "correct_option_index": 2,
        "explanation": "Beta cells in the islets of Langerhans of the pancreas secrete insulin, enabling body cells to absorb glucose from the bloodstream and maintain glycaemic balance.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-bio",
        "question_text": "Dengue fever is transmitted to humans primarily by the bite of which infected mosquito species?",
        "options": [
            "Female Anopheles",
            "Male Anopheles",
            "Culex quinquefasciatus",
            "Female Aedes aegypti",
        ],
        "correct_option_index": 3,
        "explanation": "Female Aedes aegypti mosquitoes transmit Dengue, Chikungunya, and Zika viruses (typically biting during daytime), whereas female Anopheles mosquitoes transmit Malaria.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 22. p1-sci-space (2 PYQs — 2021, 2023)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-space",
        "question_text": "Where is ISRO's primary spaceport, the Satish Dhawan Space Centre (SDSC), located?",
        "options": [
            "Sriharikota, Andhra Pradesh",
            "Thumba, Kerala",
            "Chandipur, Odisha",
            "Mahendragiri, Tamil Nadu",
        ],
        "correct_option_index": 0,
        "explanation": "Satish Dhawan Space Centre sits on the barrier island of Sriharikota in Tirupati district, Andhra Pradesh; its near-equatorial east-coast location aids eastward orbital launches.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-space",
        "question_text": "What name was officially given to the lunar south-polar landing site of India's Chandrayaan-3 Vikram lander on 23 August 2023?",
        "options": [
            "Tiranga Point",
            "Shiv Shakti Point",
            "Jawahar Point",
            "Vikram Sarabhai Point",
        ],
        "correct_option_index": 1,
        "explanation": "Chandrayaan-3's touchdown point was named 'Shiv Shakti Point', Chandrayaan-2's 2019 imprint site was named 'Tiranga Point', and 23 August was declared National Space Day.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 23. p1-sci-inv (2 PYQs — 2019, 2021)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-inv",
        "question_text": "Who discovered Penicillin, the world's first widely effective antibiotic, in 1928?",
        "options": [
            "Edward Jenner",
            "Louis Pasteur",
            "Alexander Fleming",
            "Robert Koch",
        ],
        "correct_option_index": 2,
        "explanation": "Scottish bacteriologist Sir Alexander Fleming discovered penicillin in 1928 from the mould Penicillium notatum, sharing the 1945 Nobel Prize in Medicine with Florey and Chain.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Science & Inventions",
        "topic_id": "p1-sci-inv",
        "question_text": "Which physicist discovered X-rays in 1895 and became the recipient of the very first Nobel Prize in Physics in 1901?",
        "options": [
            "Henri Becquerel",
            "J.J. Thomson",
            "Marie Curie",
            "Wilhelm Conrad Röntgen",
        ],
        "correct_option_index": 3,
        "explanation": "German physicist Wilhelm Conrad Röntgen discovered X-rays in November 1895, revolutionising diagnostic medicine and earning the inaugural 1901 Nobel Prize in Physics.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 24. p1-env-eco (2 PYQs — 2019, 2022)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Environment, Ecology, Biodiversity & Climate Change",
        "topic_id": "p1-env-eco",
        "question_text": "Which ecological pyramid is ALWAYS upright in every natural terrestrial and aquatic ecosystem?",
        "options": [
            "Pyramid of Energy",
            "Pyramid of Biomass",
            "Pyramid of Numbers",
            "Pyramid of Detritus",
        ],
        "correct_option_index": 0,
        "explanation": "Because roughly 90% of energy dissipates as heat at each trophic transfer (Lindeman's 10% law), the Pyramid of Energy can never be inverted, unlike pyramids of numbers or marine biomass.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Environment, Ecology, Biodiversity & Climate Change",
        "topic_id": "p1-env-eco",
        "question_text": "Excessive enrichment of a lake or pond with agricultural nutrients (nitrates and phosphates), causing algal blooms and severe dissolved oxygen depletion, is known as:",
        "options": [
            "Biomagnification",
            "Eutrophication",
            "Ecological succession",
            "Nitrification",
        ],
        "correct_option_index": 1,
        "explanation": "Eutrophication stimulates explosive algal growth; as algae die and decompose aerobically, Biochemical Oxygen Demand spikes and dissolved oxygen crashes, killing aquatic fauna.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 25. p1-env-bio (2 PYQs — 2021, 2023)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Environment, Ecology, Biodiversity & Climate Change",
        "topic_id": "p1-env-bio",
        "question_text": "Keibul Lamjao, the world's only floating national park and natural habitat of the endangered Sangai deer, is located on which Indian lake?",
        "options": [
            "Chilika Lake",
            "Wular Lake",
            "Loktak Lake",
            "Pulicat Lake",
        ],
        "correct_option_index": 2,
        "explanation": "Keibul Lamjao National Park floats on biomass islands ('phumdis') in Loktak Lake, Manipur, protecting the endemic Sangai (Manipur brow-antlered deer).",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Environment, Ecology, Biodiversity & Climate Change",
        "topic_id": "p1-env-bio",
        "question_text": "Which of the following is NOT one of the six Ramsar Wetlands of International Importance located in Odisha?",
        "options": [
            "Ansupa Lake",
            "Tampara Lake",
            "Satkosia Gorge",
            "Kolleru Lake",
        ],
        "correct_option_index": 3,
        "explanation": "Kolleru Lake is a Ramsar wetland in Andhra Pradesh; Odisha's six Ramsar sites are Chilika Lake, Bhitarkanika Mangroves, Satkosia Gorge, Hirakud Reservoir, Ansupa Lake, and Tampara Lake.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 26. p1-env-climate (2 PYQs — 2021, 2022)
    # =========================================================================
    {
        "year": 2021,
        "paper_code": "paper_1",
        "subject": "Environment, Ecology, Biodiversity & Climate Change",
        "topic_id": "p1-env-climate",
        "question_text": "The Montreal Protocol (1987) is a landmark global treaty specifically adopted to protect which part of Earth's atmosphere?",
        "options": [
            "The stratospheric ozone layer",
            "The thermosphere",
            "The ionosphere",
            "The magnetosphere",
        ],
        "correct_option_index": 0,
        "explanation": "Adopted on 16 September 1987, the Montreal Protocol phased out ozone-depleting chlorofluorocarbons (CFCs) and halons, helping restore the stratospheric ozone layer that blocks harmful UV-B radiation.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2022,
        "paper_code": "paper_1",
        "subject": "Environment, Ecology, Biodiversity & Climate Change",
        "topic_id": "p1-env-climate",
        "question_text": "Which two air pollutants are the primary chemical precursors of Acid Rain?",
        "options": [
            "Carbon monoxide and Methane",
            "Sulphur dioxide (SO₂) and Nitrogen oxides (NOₓ)",
            "Hydrogen and Helium",
            "Ammonia and Argon",
        ],
        "correct_option_index": 1,
        "explanation": "Sulphur dioxide and nitrogen oxides released from coal burning and vehicle exhaust react with atmospheric water vapour to produce sulphuric and nitric acids that precipitate as acid rain.",
        "source_note": SOURCE_NOTE,
    },
    # =========================================================================
    # 27. p1-env-disaster (2 PYQs — 2019, 2023)
    # =========================================================================
    {
        "year": 2019,
        "paper_code": "paper_1",
        "subject": "Environment, Ecology, Biodiversity & Climate Change",
        "topic_id": "p1-env-disaster",
        "question_text": "Under the Disaster Management Act, 2005, who serves as the ex-officio Chairperson of the National Disaster Management Authority (NDMA)?",
        "options": [
            "The Union Home Minister",
            "The President of India",
            "The Prime Minister of India",
            "The Cabinet Secretary",
        ],
        "correct_option_index": 2,
        "explanation": "The Disaster Management Act, 2005 designates the Prime Minister as ex-officio Chairperson of NDMA and each State's Chief Minister as ex-officio Chairperson of its State DMA.",
        "source_note": SOURCE_NOTE,
    },
    {
        "year": 2023,
        "paper_code": "paper_1",
        "subject": "Environment, Ecology, Biodiversity & Climate Change",
        "topic_id": "p1-env-disaster",
        "question_text": "Established in December 1999 following the devastating 1999 Super Cyclone, which institution became India's first dedicated State Disaster Management Authority?",
        "options": [
            "Gujarat State Disaster Management Authority",
            "National Disaster Response Force",
            "West Bengal Coastal Resilience Authority",
            "Odisha State Disaster Management Authority (OSDMA)",
        ],
        "correct_option_index": 3,
        "explanation": "Created on 28 December 1999 — six years before the central Disaster Management Act, 2005 — OSDMA set national benchmarks for cyclone preparedness, early warning, and zero-casualty evacuations.",
        "source_note": SOURCE_NOTE,
    },
]


def _validate() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))

    from backend.services.ingestion import IngestCard
    from backend.services.pyq_import import PyqIn
    from backend.utils import content_hash, has_cloze

    expected_topics = set(TOPIC_TO_SUBJECT.keys())
    assert len(expected_topics) == 27, f"Expected 27 topics, got {len(expected_topics)}"

    ym_re = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
    allowed_years = {2019, 2021, 2022, 2023, 2024}

    # Load starter seeds to verify zero duplication against existing data
    starter_cards_path = repo_root / "seeds" / "opsc_aso_cards.json"
    starter_pyqs_path = repo_root / "seeds" / "opsc_aso_pyqs.json"
    starter_card_hashes: set[str] = set()
    starter_pyq_hashes: set[str] = set()
    if starter_cards_path.exists():
        for sc in json.loads(starter_cards_path.read_text(encoding="utf-8")):
            starter_card_hashes.add(content_hash(sc["card_type"], sc["front"], sc.get("back", "")))
    if starter_pyqs_path.exists():
        for sp in json.loads(starter_pyqs_path.read_text(encoding="utf-8")):
            starter_pyq_hashes.add(content_hash(sp["question_text"], sp["options"]))

    # Validate CARDS
    card_topic_counts: Counter[str] = Counter()
    card_hashes: set[str] = set()
    ca_cards = 0
    card_type_counts: Counter[str] = Counter()

    for idx, raw in enumerate(CARDS):
        model = IngestCard.model_validate(raw)
        tid = raw.get("topic_id")
        assert tid in expected_topics, f"Card #{idx} has unexpected topic_id: {tid}"
        assert len(model.explanation.strip()) >= 35, (
            f"Card #{idx} ({tid}) explanation too short ({len(model.explanation.strip())} chars)"
        )
        if model.card_type == "mcq":
            assert model.options is not None and len(model.options) == 4
            assert len({o.strip() for o in model.options}) == 4, (
                f"Card #{idx} ({tid}) MCQ options are not distinct"
            )
            assert model.correct_option_index in (0, 1, 2, 3)
            assert model.back == model.options[model.correct_option_index], (
                f"Card #{idx} ({tid}) MCQ back != options[correct_option_index]"
            )
        elif model.card_type == "cloze":
            assert "{{c1::" in model.front and has_cloze(model.front), (
                f"Card #{idx} ({tid}) cloze card missing {{{{c1::...}}}} syntax"
            )
        elif model.card_type == "basic":
            assert model.back.strip(), f"Card #{idx} ({tid}) basic card has empty back"

        if model.is_current_affairs:
            assert model.event_month and ym_re.match(model.event_month), (
                f"Card #{idx} ({tid}) CA card missing valid YYYY-MM event_month: {model.event_month}"
            )
            ca_cards += 1

        ch = content_hash(model.card_type, model.front, model.back)
        assert ch not in card_hashes, f"Duplicate card detected internally at index {idx}: {model.front[:60]}"
        assert ch not in starter_card_hashes, (
            f"Card #{idx} duplicates starter seed card: {model.front[:60]}"
        )
        card_hashes.add(ch)
        card_topic_counts[tid] += 1
        card_type_counts[model.card_type] += 1

    for tid in sorted(expected_topics):
        cnt = card_topic_counts[tid]
        assert cnt >= 4, f"Topic {tid} has only {cnt} cards (need >= 4)"

    assert card_topic_counts["p1-ca-national"] >= 10
    assert card_topic_counts["p1-ca-intl"] >= 8
    assert card_topic_counts["p1-ca-odisha"] >= 10
    assert card_topic_counts["p1-ca-sports"] >= 8
    assert card_topic_counts["p1-ca-schemes"] >= 8
    assert ca_cards >= 45, f"Expected >= 45 CA cards, got {ca_cards}"

    # Validate PYQS
    pyq_topic_counts: Counter[str] = Counter()
    pyq_year_counts: Counter[int] = Counter()
    pyq_opt_counts: Counter[int] = Counter()
    pyq_hashes: set[str] = set()

    for idx, raw in enumerate(PYQS):
        model = PyqIn.model_validate(raw)
        tid = raw.get("topic_id")
        assert tid in expected_topics, f"PYQ #{idx} has unexpected topic_id: {tid}"
        assert model.paper_code == "paper_1", f"PYQ #{idx} wrong paper_code: {model.paper_code}"
        assert model.subject == TOPIC_TO_SUBJECT[tid], (
            f"PYQ #{idx} subject mismatch: {model.subject!r} != {TOPIC_TO_SUBJECT[tid]!r}"
        )
        assert model.year in allowed_years, f"PYQ #{idx} invalid year: {model.year}"
        assert len({o.strip() for o in model.options}) == 4, (
            f"PYQ #{idx} ({tid}) options are not distinct"
        )
        assert len(model.explanation.strip()) >= 35, (
            f"PYQ #{idx} ({tid}) explanation too short ({len(model.explanation.strip())} chars)"
        )
        assert model.source_note == SOURCE_NOTE, f"PYQ #{idx} wrong source_note: {model.source_note!r}"

        ch = content_hash(model.question_text, model.options)
        assert ch not in pyq_hashes, f"Duplicate PYQ detected internally at index {idx}: {model.question_text[:60]}"
        assert ch not in starter_pyq_hashes, (
            f"PYQ #{idx} duplicates starter seed PYQ: {model.question_text[:60]}"
        )
        pyq_hashes.add(ch)
        pyq_topic_counts[tid] += 1
        pyq_year_counts[model.year] += 1
        pyq_opt_counts[model.correct_option_index] += 1

    for tid in sorted(expected_topics):
        cnt = pyq_topic_counts[tid]
        assert cnt >= 2, f"Topic {tid} has only {cnt} PYQs (need >= 2)"
    assert pyq_topic_counts["p1-ca-odisha"] >= 3
    assert set(pyq_year_counts.keys()) == allowed_years, (
        f"Expected all years {sorted(allowed_years)}, got {sorted(pyq_year_counts.keys())}"
    )

    print(
        f"OK shard_p1_b validated: {len(CARDS)} cards "
        f"(types={dict(card_type_counts)}, CA={ca_cards}) and "
        f"{len(PYQS)} PYQs across {len(expected_topics)} topics."
    )
    print(f"PYQ years: {dict(sorted(pyq_year_counts.items()))}")
    print(f"PYQ answer index balance: {dict(sorted(pyq_opt_counts.items()))}")


if __name__ == "__main__":
    _validate()
